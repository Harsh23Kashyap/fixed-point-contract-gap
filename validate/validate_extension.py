"""Separately implemented validation of the sealed extension run.

Reads only the raw run outputs (group files, receipts, progress log, analysis.json, run records),
results/freeze.json and the definitions in PROTOCOL.md (the paper's per-operation contract constants
as the protocol states them, E, B_T and the decision rules). Recomputes E, B_T, both closed-form contract sums,
the gap decomposition, the median, the cluster-bootstrap interval, the sign test and the verdict.
Imports nothing from src/ or scripts/.

  python3 validate/validate_extension.py --run run-1 --out results/extension-validation.json
"""
import argparse
import copy
import gzip
import hashlib
import json
import os
import random
import re
import time
from datetime import datetime
from fractions import Fraction
from math import comb, gcd

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

COHORT_SEED, BOOT_SEED, N_TRIPLES, N_BOOT = 20261201, 20261202, 40, 10000
DEV_TRIPLES = [(13, 35, 12), (15, 14, 46), (17, 29, 26), (34, 11, 18), (36, 36, 8), (40, 43, 7)]
PAPER_TRIPLE = (20, 60, 20)
PRIMARY = [(xn, cn, xn + 2, an) for xn in (5, 6) for cn in (6, 8) for an in (xn, xn + 1)]
EXACT = [(xn, cn, xn + 2, xn + 2) for xn in (5, 6) for cn in (6, 8)]
SETTINGS = [("primary", s) for s in PRIMARY] + [("exact_adders", s) for s in EXACT]
GAP_FLOOR, SOUND_TOL, ROW_TOL, TOOL_TOL = 1e-12, 1e-9, 1e-12, 1e-9
PAPER_PDF = "private/scout/pdfs/2303.17751v1.pdf"
PAPER_PDF_SHA = "cfe70e95b6220067f1a25cbbaa00b19aaaa24c78f71d68723d18173c09a9d84f"
PACTI_COMMIT = "8892ecb72ee70215571be350850f15cfe3674fa0"
RUNNER_RECORD = "results/extension/console/run-1-runner-record.json"
RUNNER_RECORD_SHA = "cdf3c1e0b666879d93217ba35f8c17fe8a6f127a31239813b2885dc009bf58d2"
VERDICTS = {"supported": "H1 supported", "rejected": "H1 rejected", "tie": "tie",
            "inconclusive": "inconclusive", "failure": "failure"}

# Numbers as written in the stage 9 result block of CONTINUATION.md (rounded there to 3 decimals).
REPORTED = {
    "median": 0.229, "ci": (0.169, 0.287), "ci_width": 0.118, "below": 38, "above": 2,
    "above_triples": {(27, 36, 11): 0.511, (10, 43, 43): 0.594}, "p_value": 1.5e-9,
    "unsound": 0, "control": 160, "pacti_failures": 0, "max_tool_slack": 2.9e-16,
    "lattice": (0.172, 0.132, 0.254), "within": (0.505, 0.435, 0.575),
    "setting_min": (0.108, (6, 8, 7)), "setting_max": (0.410, (6, 6, 6)),
    "drop2_above_drop1": 4, "single_S_range": (0.0, 0.939),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cohort():
    rng = random.Random(COHORT_SEED)
    out = []
    while len(out) < N_TRIPLES:
        ks = tuple(rng.randint(7, 90) for _ in range(3))
        if sum(ks) > 99 or ks in out or ks == PAPER_TRIPLE or ks in DEV_TRIPLES:
            continue
        out.append(ks)
    return out


def setting_key(s):
    xn, cn, pn, an = s
    return f"x={xn}.0|c={cn}.0|prod={pn}.0|acc={an}.0"


def config_key(ks, s):
    return "c=" + "/".join(f"0.{k:02d}" for k in ks) + "|" + setting_key(s)


_FP = {}


def first_principles(ks, s):
    """Exact per-configuration quantities for y = trunc(trunc(p1 + p2) + p3), p_i = trunc(c~_i * x_i).

    All arithmetic is unsigned truncation toward zero; c~_i is 0.k_i truncated to cn fractional bits.
    """
    if (ks, s) in _FP:
        return _FP[(ks, s)]
    xn, cn, pn, an = s
    X, d, sh = 1 << xn, pn - an, xn + cn - pn
    i = np.arange(X, dtype=np.int64)
    m = [k * (1 << cn) // 100 for k in ks]
    P = [(mj * i) >> sh for mj in m]
    mult_max = [Fraction(int((k * i * (1 << (pn - xn)) - 100 * Pj).max()), 100 << pn) for k, Pj in zip(ks, P)]
    hi = [int(Pj.max()) for Pj in P]
    # Adder residuals: adder 1 sees sums on the 2^-pn grid up to hi1 + hi2; adder 2's residual is p3 mod 2^-an.
    res = [min((1 << d) - 1, hi[0] + hi[1]), min((1 << d) - 1, hi[2])]
    add_max = [Fraction(r, 1 << pn) for r in res]
    a1 = (P[0][:, None] + P[1][None, :]) >> d
    a2 = ((a1 << d)[:, :, None] + P[2][None, None, :]) >> d
    K = max(xn, an)
    ideal = (ks[0] * i)[:, None, None] + (ks[1] * i)[None, :, None] + (ks[2] * i)[None, None, :]
    err = ideal * (1 << (K - xn)) - 100 * a2 * (1 << (K - an))
    xmax = Fraction(X - 1, X)
    coef_err = sum((Fraction(k, 100) - Fraction(mj, 1 << cn)) * xmax for k, mj in zip(ks, m))
    adders = 2 * (Fraction(1, 1 << an) - Fraction(1, 1 << pn))
    paper_trunc = 3 * (Fraction(1, 1 << pn) - Fraction(1, 1 << (xn + cn)))
    lattice_trunc = sum(Fraction(1, 1 << pn) - Fraction(gcd(mj, 1 << sh), 1 << (xn + cn)) for mj in m)
    out = {
        "m": m, "E": Fraction(int(err.max()), 100 << K), "E_min": Fraction(int(err.min()), 100 << K),
        "visited": int(err.size), "mult": mult_max, "add": add_max, "B_T": sum(mult_max) + sum(add_max),
        "closed_p": coef_err + paper_trunc + adders, "closed_l": coef_err + lattice_trunc + adders,
        "bound_binding": any(r < (1 << d) - 1 for r in res),
    }
    _FP[(ks, s)] = out
    return out


def error_at(ks, s, xs):
    """Exact ideal minus actual output at one input triple, by scalar integer arithmetic."""
    xn, cn, pn, an = s
    d, sh = pn - an, xn + cn - pn
    words = [int(x * (1 << xn)) for x in xs]
    p = [((k * (1 << cn) // 100) * w) >> sh for k, w in zip(ks, words)]
    a2 = ((((p[0] + p[1]) >> d) << d) + p[2]) >> d
    return sum(Fraction(k * w, 100 << xn) for k, w in zip(ks, words)) - Fraction(a2, 1 << an)


def fs(x):
    return str(Fraction(x))


def load(run):
    rd = os.path.join(PKG, "results", "extension", run)
    rec_name = "extension-run.json" if run == "run-1" else f"extension-run-{run}.json"
    data = {"run": run, "run_dir": os.path.relpath(rd, PKG), "record_path": f"results/{rec_name}", "inputs": {}}

    def read_json(rel):
        data["inputs"][rel] = sha256(os.path.join(PKG, rel))
        with open(os.path.join(PKG, rel)) as f:
            return json.load(f)

    listing = sorted(os.listdir(rd))
    data["listing"] = [os.path.join(data["run_dir"], f) for f in listing]
    group_files = [f for f in listing if re.fullmatch(r"group-\d{3}\.json", f)]
    data["groups"] = [read_json(os.path.join(data["run_dir"], f)) for f in group_files]
    data["group_names"] = group_files
    data["analysis"] = read_json(os.path.join(data["run_dir"], "analysis.json"))
    receipts = []
    for f in sorted(f for f in listing if re.fullmatch(r"receipt-\d{3}\.json\.gz", f)):
        rel = os.path.join(data["run_dir"], f)
        data["inputs"][rel] = sha256(os.path.join(PKG, rel))
        with gzip.open(os.path.join(PKG, rel)) as g:
            r = json.load(g)
        receipts.append({"name": f, "cmd": r["cmd"], "returncode": r["returncode"], "timed_out": r["timed_out"],
                         "stdout": json.loads(r["stdout"]) if r["returncode"] == 0 else None})
    data["receipts"] = receipts
    prel = os.path.join(data["run_dir"], "progress.jsonl")
    data["inputs"][prel] = sha256(os.path.join(PKG, prel))
    with open(os.path.join(PKG, prel)) as f:
        data["progress"] = [json.loads(line) for line in f if line.strip()]
    data["record"] = read_json(data["record_path"])
    data["runner_record"] = read_json(RUNNER_RECORD) if run == "run-1" else None
    data["seal"] = read_json("results/freeze.json")
    data["seal_actual"] = {rel: sha256(os.path.join(PKG, rel)) for rel in data["seal"]["files"]}
    data["inputs"].update({rel: h for rel, h in data["seal_actual"].items()})
    with open(os.path.join(PKG, "environment", "uv.lock")) as f:
        data["lock_has_pacti"] = PACTI_COMMIT in f.read()
    pdf = os.path.join(PKG, PAPER_PDF)
    data["paper_sha"] = sha256(pdf) if os.path.exists(pdf) else None
    if data["paper_sha"]:
        data["inputs"][PAPER_PDF] = data["paper_sha"]
    return data


_BOOT = {}


def boot_ci(clusters, style):
    key = (style, tuple(tuple(c) for c in clusters))
    if key in _BOOT:
        return _BOOT[key]
    rng = np.random.default_rng(BOOT_SEED)
    n = len(clusters)
    if style == "one draw per resample":
        picks = np.stack([rng.integers(0, n, n) for _ in range(N_BOOT)])
    else:
        picks = rng.integers(0, n, (N_BOOT, n))
    if len({len(c) for c in clusters}) == 1:
        meds = np.median(np.array(clusters, dtype=float)[picks].reshape(N_BOOT, -1), axis=1)
    else:
        meds = np.array([np.median(np.concatenate([clusters[j] for j in p])) for p in picks])
    lo, hi = np.percentile(meds, [2.5, 97.5])
    _BOOT[key] = [float(lo), float(hi)]
    return _BOOT[key]


def binom_two_sided(k, n):
    """Exact two-sided binomial test at p = 0.5, summing outcomes no more likely than k (scipy's rule)."""
    if n == 0:
        return 1.0
    pk = comb(n, k)
    return min(1.0, sum(comb(n, j) for j in range(n + 1) if comb(n, j) <= pk * (1 + 1e-7)) / 2 ** n)


def near(x, y, tol=5e-4 + 1e-12):
    return x is not None and abs(x - y) <= tol


def bits(skey):
    """(input bits, coefficient bits, adder bits) from a setting key."""
    return tuple(int(float(p.split("=")[1])) for p in skey.split("|") if not p.startswith("prod")) if skey else None


def decide(unsound, control_misses, pacti_fail_frac, ci, no_gap_frac, non_tied):
    if unsound:
        return "failure"
    if control_misses:
        return "failure"
    if pacti_fail_frac > 0.10:
        return "failure"
    if ci is None or no_gap_frac > 0.25 or non_tied < 10:
        return "inconclusive"
    lo, hi = ci
    if lo >= 0.40 and hi <= 0.60:
        return "tie"
    if hi < 0.5:
        return "supported"
    if lo > 0.5:
        return "rejected"
    return "inconclusive"


def validate(data):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    seal_bad = [rel for rel, h in data["seal"]["files"].items() if data["seal_actual"].get(rel) != h]
    check("hash: sealed files match results/freeze.json", not seal_bad,
          f"{len(data['seal']['files']) - len(seal_bad)} of {len(data['seal']['files'])} match; changed {seal_bad}")
    if data["paper_sha"] is None:
        check("identity: paper PDF sha256 equals PROTOCOL.md", True, f"skipped: {PAPER_PDF} is private and absent from this copy")
    else:
        check("identity: paper PDF sha256 equals PROTOCOL.md", data["paper_sha"] == PAPER_PDF_SHA, f"{PAPER_PDF}: {data['paper_sha']}")
    check("identity: uv.lock pins Pacti 8892ecb", data["lock_has_pacti"], PACTI_COMMIT)

    prog = data["progress"]
    start = prog[0] if prog else {}
    group_events = [p for p in prog if p.get("event") == "group"]
    sealed_at = datetime.strptime(data["seal"]["sealed_at"], "%Y-%m-%dT%H:%M:%S%z")
    started = datetime.strptime(start.get("time", "1970-01-01T00:00:00+0000"), "%Y-%m-%dT%H:%M:%S%z")
    check("identity: run started after the seal", started > sealed_at,
          f"seal {data['seal']['sealed_at']}, run start {start.get('time')}")
    prog_ok = (start.get("event") == "start" and start.get("slice") == "eval" and start.get("groups") == N_TRIPLES
               and [p.get("index") for p in group_events] == list(range(N_TRIPLES))
               and all(p.get("ok") is True for p in group_events)
               and prog[-1].get("event") == "end" and prog[-1].get("failures") == 0)
    check("run log: start, 40 successful group events in order, end with 0 failures", prog_ok,
          f"{len(group_events)} group events, {sum(1 for p in group_events if p.get('ok'))} ok")

    rec = data["record"]
    rec_ok = (rec.get("ran") is True and rec.get("exit_code") == 0 and rec.get("failure_kept") is False
              and rec.get("run_dir") == data["run_dir"] and rec.get("outputs") == data["listing"]
              and rec.get("verdict") == data["analysis"].get("verdict"))
    check("run record: ran, exit 0, outputs equal the run directory listing, same verdict", rec_ok,
          f"{data['record_path']}: {len(rec.get('outputs') or [])} listed, {len(data['listing'])} on disk")
    if data["runner_record"] is not None:
        rr = data["runner_record"]
        same = all(rec.get(k) == rr.get(k) for k in rr)
        check("hash: runner's original record", data["inputs"][RUNNER_RECORD] == RUNNER_RECORD_SHA and same,
              f"sha256 {data['inputs'][RUNNER_RECORD]}; {len(rr)} runner fields equal in {data['record_path']}: {same}")

    rc = data["receipts"]
    rc_bad = []
    for idx, r in enumerate(rc):
        cmd = " ".join(r["cmd"])
        if (r["returncode"] != 0 or r["timed_out"] or "--slice eval" not in cmd or f"--index {idx}" not in cmd
                or idx >= len(data["groups"]) or r["stdout"] != data["groups"][idx]):
            rc_bad.append(r["name"])
    check("hash: every receipt exited 0 and its stdout equals the group file", len(rc) == N_TRIPLES == len(data["groups"]) and not rc_bad,
          f"{len(rc)} receipts, {len(data['groups'])} group files, mismatched {rc_bad[:5]}")

    expected = cohort()
    seen = [tuple(g[0]["triple"]) if g else None for g in data["groups"]]
    check("split: groups hold the 40 cohort triples regenerated from the protocol rule, in order", seen == expected,
          f"{sum(a == b for a, b in zip(seen, expected))} of {len(expected)} positions match")
    check("split: cohort disjoint from the development triples and the paper filter",
          not (set(seen) & (set(DEV_TRIPLES) | {PAPER_TRIPLE})), f"{len(set(seen))} distinct triples")

    grid_bad = []
    rows = []
    for gi, g in enumerate(data["groups"]):
        ks = expected[gi] if gi < len(expected) else None
        if len(g) != len(SETTINGS):
            grid_bad.append(f"group {gi}: {len(g)} rows")
        for ri, r in enumerate(g):
            fam, s = SETTINGS[ri] if ri < len(SETTINGS) else (None, None)
            rks = tuple(r.get("triple", ()))
            ok = (ks is not None and s is not None and rks == ks and r.get("family") == fam
                  and r.get("key") == config_key(ks, s)
                  and [Fraction(c) for c in r.get("coefs", [])] == [Fraction(k, 100) for k in ks])
            if not ok:
                grid_bad.append(f"group {gi} row {ri}: {r.get('key')} {r.get('family')}")
            rows.append((rks, s if ok else None, r))
    n_all = len(rows)
    n_primary = sum(1 for _, _, r in rows if r.get("family") == "primary")
    n_exact = sum(1 for _, _, r in rows if r.get("family") == "exact_adders")
    check("split: each group holds the 12 settings in fixed order with matching key, family and coefficients",
          not grid_bad, f"{len(grid_bad)} problems {grid_bad[:5]}")
    check("count: 480 configurations, 320 primary, 160 exact-adder", (n_all, n_primary, n_exact) == (480, 320, 160),
          f"{n_all} configurations, {n_primary} primary, {n_exact} exact-adder")

    bad = {k: [] for k in ("E", "argmax", "Emin_visited", "B_T", "closed", "tool", "flags", "decomp", "numerators")}
    recomputed_rows = []
    binding = 0
    max_tool = [0.0, 0.0]
    for ks, s, r in rows:
        if s is None:
            continue
        fp = first_principles(ks, s)
        binding += fp["bound_binding"]
        key = r["key"]
        if r.get("coef_numerators") != fp["m"]:
            bad["numerators"].append(key)
        if r["e_max"]["exact"] != fs(fp["E"]) or r["e_max"]["float"] != float(fp["E"]):
            bad["E"].append(key)
        if error_at(ks, s, [Fraction(x) for x in r["argmax_inputs"]]) != fp["E"]:
            bad["argmax"].append(key)
        if r["e_min"]["exact"] != fs(fp["E_min"]) or r["triples_visited"] != fp["visited"] or fp["visited"] != 1 << (3 * s[0]):
            bad["Emin_visited"].append(key)
        if (r["b_tap"]["exact"] != fs(fp["B_T"]) or [o["exact"] for o in r["op_maxima_mult"]] != [fs(v) for v in fp["mult"]]
                or [o["exact"] for o in r["op_maxima_add"]] != [fs(v) for v in fp["add"]]):
            bad["B_T"].append(key)
        if r["closed_form"]["exact"] != fs(fp["closed_p"]) or r["closed_form_lattice"]["exact"] != fs(fp["closed_l"]):
            bad["closed"].append(key)
        bp, bl = r.get("b_pacti"), r.get("b_lattice")
        composed = bp is not None and r.get("b_pacti_failure") is None
        if composed:
            slack_p, slack_l = bp - float(fp["closed_p"]), bl - float(fp["closed_l"])
            max_tool = [max(max_tool[0], abs(slack_p)), max(max_tool[1], abs(slack_l))]
            if abs(slack_p) > TOOL_TOL or abs(slack_l) > TOOL_TOL:
                bad["tool"].append(key)
        e, bt = float(fp["E"]), float(fp["B_T"])
        sound_p = (not composed) or bp >= e - SOUND_TOL
        sound_l = (not composed) or bl >= e - SOUND_TOL
        sound_t = fp["B_T"] >= fp["E"]
        if (r.get("sound_b_pacti"), r.get("sound_b_lattice"), r.get("sound_b_tap")) != (sound_p, sound_l, sound_t):
            bad["flags"].append(key)
        S = lat = wit = None
        if composed:
            gap = bp - e
            parts = (bp - bl, bl - bt, bt - e)
            mine = {"gap": gap, "lattice_slack": parts[0], "within_op_slack": parts[1], "cross_op_slack": parts[2]}
            if gap > GAP_FLOOR:
                lat, wit, S = (p / gap for p in parts)
                mine.update({"lattice_share": lat, "within_op_share": wit, "cross_op_share": S})
                if abs(lat + wit + S - 1) > 1e-9:
                    bad["decomp"].append(key)
            if any(r.get(f) is None or abs(r[f] - v) > ROW_TOL for f, v in mine.items()):
                bad["decomp"].append(key)
        recomputed_rows.append({"ks": ks, "s": s, "family": r["family"], "composed": composed, "S": S, "lat": lat,
                                "wit": wit, "unsound": not (sound_p and sound_l and sound_t),
                                "control_hit": fp["B_T"] == fp["E"], "failed": not composed})
    n_ok = len(recomputed_rows)
    names = {
        "numerators": "identity: stored coefficient numerators equal 0.k truncated to cn bits",
        "E": "recompute: exhaustive maximum E over all 2^(3 xn) input triples, exact",
        "argmax": "recompute: the recorded argmax inputs reach E",
        "Emin_visited": "recompute: minimum error and number of input triples visited",
        "B_T": "recompute: B_T and the five per-operation maxima, exact",
        "closed": "recompute: closed-form sums of the paper's and the lattice contract constants, exact",
        "tool": "identity: Pacti's B_P and B_L equal the closed forms within 1e-9",
        "flags": "identity: soundness flags B_P, B_L >= E - 1e-9 and B_T >= E",
        "decomp": "recompute: gap, three slacks and three shares within 1e-12; shares sum to 1",
    }
    for k, name in names.items():
        check(name, n_ok == n_all and not bad[k], f"{n_ok - len(bad[k])} of {n_all} configurations agree; first mismatches {bad[k][:3]}")

    a = data["analysis"]
    prim = [x for x in recomputed_rows if x["family"] == "primary"]
    exact = [x for x in recomputed_rows if x["family"] == "exact_adders"]
    composed = [x for x in prim if x["composed"]]
    with_gap = [x for x in composed if x["S"] is not None]
    unsound = sum(x["unsound"] for x in recomputed_rows)
    control = sum(x["control_hit"] and x["S"] == 0 for x in exact)
    pacti_fail_frac = (len(prim) - len(composed)) / len(prim) if prim else 1.0
    no_gap_frac = (len(composed) - len(with_gap)) / len(composed) if composed else 1.0
    counts = {"primary_rows": len(prim), "primary_composed": len(composed), "primary_with_gap": len(with_gap),
              "unsound_rows": unsound, "pacti_failure_fraction": pacti_fail_frac, "excluded_fraction": no_gap_frac,
              "exact_adders_rows": len(exact), "exact_adders_cross_share_zero": control}
    diff = {k: (v, a.get(k)) for k, v in counts.items() if a.get(k) != v}
    check("count: summary counts equal analysis.json", not diff, json.dumps(counts) + (f"; differ {diff}" if diff else ""))
    check("control: exact-adder B_T equals E exactly and S = 0", control == len(exact) == 160, f"{control} of {len(exact)}")
    check("identity: no unsound configuration", unsound == 0, f"{unsound} of {n_ok}")
    tool_ok = (abs(max_tool[0] - a.get("max_abs_tool_slack_pacti", -1)) <= 1e-15
               and abs(max_tool[1] - a.get("max_abs_tool_slack_lattice", -1)) <= 1e-15)
    check("recompute: largest |Pacti bound minus closed form| equals analysis.json", tool_ok,
          f"B_P {max_tool[0]:.3e}, B_L {max_tool[1]:.3e}")
    check("recompute: no adder residual limited by its input bounds", binding == 0, f"{binding} of {n_ok} configurations")

    clusters, order = {}, []
    for x in with_gap:
        if x["ks"] not in clusters:
            order.append(x["ks"])
        clusters.setdefault(x["ks"], []).append(x)
    S_all = [x["S"] for x in with_gap]
    median = float(np.median(S_all)) if S_all else None
    ap = a.get("cross_op_share", {})
    check("recompute: primary endpoint, median S over primary configurations with a gap",
          median is not None and abs(median - ap.get("median", -1)) <= 1e-12 and ap.get("rows") == len(S_all)
          and ap.get("clusters") == len(clusters), f"median {median} over {len(S_all)} rows, {len(clusters)} clusters")

    variants = {}
    for oname, keys in (("cohort order", order), ("sorted triples", sorted(order))):
        for style in ("one draw per resample", "one matrix draw"):
            variants[f"{oname}, {style}"] = {
                f: boot_ci([[c[f] for c in clusters[k]] for k in keys], style) for f in ("S", "lat", "wit")} if keys else None
    rep_ci = {"S": ap.get("ci95"), "lat": a.get("secondary", {}).get("lattice_share", {}).get("ci95"),
              "wit": a.get("secondary", {}).get("within_op_share", {}).get("ci95")}
    exact_variants = [v for v, c in variants.items() if c and all(rep_ci[f] and max(abs(p - q) for p, q in zip(c[f], rep_ci[f])) <= 1e-12 for f in c)]
    close = bool(variants) and all(c and all(rep_ci[f] and max(abs(p - q) for p, q in zip(c[f], rep_ci[f])) <= 0.01 for f in c)
                                   for c in variants.values())
    check("recompute: 95 percent cluster-bootstrap intervals (10,000 resamples, seed 20261202)",
          bool(exact_variants) or close,
          f"matches analysis.json within 1e-12 under: {exact_variants or 'none'}; all {len(variants)} cluster-order and draw variants within 0.01: {close}")

    sec = a.get("secondary", {})
    sec_ok = True
    for f, name in (("lat", "lattice_share"), ("wit", "within_op_share")):
        vals = [x[f] for x in with_gap]
        sec_ok &= bool(vals) and abs(float(np.median(vals)) - sec.get(name, {}).get("median", -1)) <= 1e-12
    check("recompute: secondary medians (lattice share, within-operation share)", sec_ok,
          f"lattice {np.median([x['lat'] for x in with_gap]) if with_gap else None}, within {np.median([x['wit'] for x in with_gap]) if with_gap else None}")

    per_setting = {}
    for s in PRIMARY:
        vals = [x["S"] for x in with_gap if x["s"] == s]
        per_setting[setting_key(s)] = float(np.median(vals)) if vals else None
    rep_ps = a.get("per_setting_median_cross_share", {})
    check("recompute: per-setting median S for the 8 primary settings",
          set(rep_ps) == set(per_setting) and all(v is not None and abs(v - rep_ps[k]) <= 1e-12 for k, v in per_setting.items()),
          json.dumps({k: round(v, 4) for k, v in per_setting.items() if v is not None}))

    tmeds = {k: float(np.median([c["S"] for c in clusters[k]])) for k in order}
    non_tied = [v for v in tmeds.values() if abs(v - 0.5) > 1e-9]
    below, above = sum(v < 0.5 for v in non_tied), sum(v > 0.5 for v in non_tied)
    p = binom_two_sided(below, len(non_tied))
    st = a.get("sign_test", {})
    check("recompute: sign test of triple medians against 0.5 (exact binomial)",
          (st.get("below"), st.get("above"), st.get("non_tied")) == (below, above, len(non_tied))
          and abs(p - st.get("p_value", -1)) <= 1e-12 * max(p, 1e-300) + 1e-300,
          f"{below} below, {above} above of {len(non_tied)} non-tied; p = {p:.6e}")

    decisions = {v: decide(unsound, len(exact) - control, pacti_fail_frac, c["S"] if c else None, no_gap_frac, len(non_tied))
                 for v, c in variants.items()}
    rep_verdict = a.get("verdict", "")
    check("recompute: verdict by decision rules 1 to 8",
          bool(decisions) and all(rep_verdict.startswith(VERDICTS[d]) for d in decisions.values()),
          f"recomputed {sorted(set(decisions.values()))}; reported '{rep_verdict}'")

    R = REPORTED
    best = variants.get(exact_variants[0]) if exact_variants else next(iter(variants.values()), None)
    ci0, lat_ci, wit_ci = (best["S"], best["lat"], best["wit"]) if best else ([None, None],) * 3
    complete = all(v is not None for v in per_setting.values())
    ps_min = min(per_setting.items(), key=lambda kv: kv[1]) if complete else (None, None)
    ps_max = max(per_setting.items(), key=lambda kv: kv[1]) if complete else (None, None)
    pairs = [(xn, cn) for xn in (5, 6) for cn in (6, 8)]
    drop2 = sum(per_setting.get(setting_key((xn, cn, xn + 2, xn)), 0) > per_setting.get(setting_key((xn, cn, xn + 2, xn + 1)), 1)
                for xn, cn in pairs)
    claims = {
        "median S 0.229": near(median, R["median"]),
        "interval 0.169 to 0.287": near(ci0[0], R["ci"][0]) and near(ci0[1], R["ci"][1]),
        "interval width 0.118": ci0[0] is not None and near(ci0[1] - ci0[0], R["ci_width"]),
        "38 of 40 triple medians below 0.5, 2 above": (below, above, len(non_tied)) == (R["below"], R["above"], 40),
        "triples above 0.5: (27, 36, 11) 0.511, (10, 43, 43) 0.594": {k for k, v in tmeds.items() if v > 0.5} == set(R["above_triples"])
            and all(near(tmeds.get(k), v) for k, v in R["above_triples"].items()),
        "p = 1.5e-9": near(p, R["p_value"], 0.05e-9),
        "unsound rows 0 of 480": unsound == R["unsound"] and n_ok == 480,
        "control 160 of 160": control == R["control"],
        "Pacti failures 0 of 320": len(prim) - len(composed) == R["pacti_failures"] and len(prim) == 320,
        "largest bound minus closed form 2.9e-16": near(max(max_tool), R["max_tool_slack"], 0.05e-16),
        "lattice share 0.172 (0.132 to 0.254)": bool(with_gap) and near(float(np.median([x["lat"] for x in with_gap])), R["lattice"][0])
            and near(lat_ci[0], R["lattice"][1]) and near(lat_ci[1], R["lattice"][2]),
        "within-operation share 0.505 (0.435 to 0.575)": bool(with_gap) and near(float(np.median([x["wit"] for x in with_gap])), R["within"][0])
            and near(wit_ci[0], R["within"][1]) and near(wit_ci[1], R["within"][2]),
        "per-setting median S from 0.108 (6, 8, 7) to 0.410 (6, 6, 6)": near(ps_min[1], R["setting_min"][0]) and bits(ps_min[0]) == R["setting_min"][1]
            and near(ps_max[1], R["setting_max"][0]) and bits(ps_max[0]) == R["setting_max"][1],
        "dropping 2 adder bits gives a higher median S than dropping 1 in 4 of 4 pairs": drop2 == R["drop2_above_drop1"],
        "single-configuration S from 0 to 0.939": bool(S_all) and near(min(S_all), R["single_S_range"][0]) and near(max(S_all), R["single_S_range"][1]),
    }

    recomputed = {
        "primary_endpoint": median, "primary_endpoint_ci95": variants, "ci_variants_matching_within_1e-12": exact_variants,
        "sign_test": {"below": below, "above": above, "non_tied": len(non_tied), "p_value": p},
        "verdict": sorted(set(decisions.values())), "counts": counts, "per_setting_median_S": per_setting,
        "ci95_width": (ci0[1] - ci0[0]) if ci0[0] is not None else None,
        "max_abs_bound_minus_closed_form": {"b_pacti": max_tool[0], "b_lattice": max_tool[1]},
        "configurations_recomputed_from_first_principles": n_ok,
    }
    review = [{"claim": k, "holds": v} for k, v in claims.items()]
    return checks, recomputed, review


def corruptions():
    def swap_rows(d):
        g = d["groups"][0]
        g[0], g[1] = g[1], g[0]

    def swap_groups(d):
        d["groups"][3], d["groups"][4] = d["groups"][4], d["groups"][3]

    def bump_share(d):
        d["groups"][7][2]["cross_op_share"] += 0.01

    def bump_e(d):
        r = d["groups"][12][5]
        v = Fraction(r["e_max"]["exact"]) + Fraction(1, 3200)
        r["e_max"] = {"exact": str(v), "float": float(v)}

    def bump_bp(d):
        d["groups"][20][0]["b_pacti"] += 1e-6

    def bump_median(d):
        d["analysis"]["cross_op_share"]["median"] += 0.001

    def drop_row(d):
        del d["groups"][9][3]

    def dup_row(d):
        d["groups"][9].append(copy.deepcopy(d["groups"][9][0]))

    def drop_group(d):
        del d["groups"][39]
        del d["receipts"][39]

    def foreign_triple(d):
        for r in d["groups"][5]:
            r["triple"] = [11, 22, 33]

    def flip_primary(d):
        d["groups"][15][1]["family"] = "exact_adders"

    def flip_exact(d):
        d["groups"][15][9]["family"] = "primary"

    def flip_verdict(d):
        d["analysis"]["verdict"] = "H1 rejected: the paper's explanation holds for this family"

    def bump_sign(d):
        d["analysis"]["sign_test"]["below"] -= 1

    def seal_tamper(d):
        d["seal_actual"]["src/study.py"] = "0" * 64

    return [
        ("reorder: swap two configurations inside group 000", swap_rows),
        ("reorder: swap group files 003 and 004", swap_groups),
        ("score change: one cross-operation share +0.01", bump_share),
        ("score change: one exhaustive maximum E +1/3200", bump_e),
        ("score change: one Pacti bound B_P +1e-6", bump_bp),
        ("score change: reported median S +0.001 in analysis.json", bump_median),
        ("score change: reported sign-test count below 38 to 37", bump_sign),
        ("membership change: drop one primary configuration", drop_row),
        ("membership change: duplicate one configuration", dup_row),
        ("membership change: drop the last group and its receipt", drop_group),
        ("membership change: relabel group 005 with a triple outside the cohort", foreign_triple),
        ("label flip: one primary configuration marked exact_adders", flip_primary),
        ("label flip: one exact_adders configuration marked primary", flip_exact),
        ("label flip: verdict string changed to H1 rejected", flip_verdict),
        ("hash: a sealed file's content no longer matches its seal", seal_tamper),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="run-1")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = a.out or ("results/extension-validation.json" if a.run == "run-1" else f"results/extension-{a.run}-validation.json")
    t0 = time.time()
    data = load(a.run)
    checks, recomputed, review = validate(data)
    passed = all(c["ok"] for c in checks)
    tests = []
    for name, fn in corruptions():
        bad = copy.deepcopy(data)
        fn(bad)
        failed = [c["name"] for c in validate(bad)[0] if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    result = {
        "validator": "validate/validate_extension.py", "label": "separately implemented local validation",
        "run": a.run, "inputs": data["inputs"], "passed": passed, "checks": checks, "corruption_tests": tests,
        "recomputed": recomputed,
        "reported_number_review": {
            "source": "stage 9 result block of CONTINUATION.md, numbers rounded to 3 decimals there",
            "gating": False,
            "claims": review,
            "not_holding": [r["claim"] for r in review if not r["holds"]],
        },
        "not_recomputed": [
            "B_P and B_L by a Pacti composition: checked instead against closed-form sums of the contract constants "
            "as PROTOCOL.md describes them (multiplier: coefficient error at the largest input plus 2^-pf minus "
            "2^-(xf+cf), or the gcd lattice term for B_L; adder: 2^-af minus 2^-pf), within 1e-9",
            "the paper PDF itself was not read for this validator; its hash is checked against PROTOCOL.md",
            "run times and timestamps",
        ],
        "seconds": round(time.time() - t0, 1),
    }
    path = os.path.join(PKG, out)
    with open(path, "x") as f:
        json.dump(result, f, indent=1, default=str)
        f.write("\n")
    print(f"passed={passed} checks={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions rejected={sum(t['rejected'] for t in tests)}/{len(tests)} -> {out}")
    for c in checks:
        if not c["ok"]:
            print("FAILED:", c["name"], "|", c["detail"])


if __name__ == "__main__":
    main()
