"""Compare the clean rerun with the first run under the "Rerun tolerance" rules of PROTOCOL.md.

Exact fields (E, B_T, per-operation maxima, closed forms) must be identical strings; B_P and B_L
within 1e-9 absolute; shares within 1e-6; bootstrap intervals and sign-test numbers within 1e-9;
the verdict string identical. Timings and timestamps are excluded. Imports nothing from src/ or scripts/.

  python3 validate/compare_rerun.py --first run-1 --rerun run-2 --out <json>
"""
import argparse
import gzip
import hashlib
import json
import os
import re

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

EXCLUDED = ["seconds_pacti", "seconds_enumeration", "wall_seconds", "progress.jsonl time and seconds",
            "receipt seconds"]
TOL = {"exact strings": "identical", "b_pacti, b_lattice and their value bounds, gap, slacks, tool slacks": 1e-9,
       "shares and medians of shares": 1e-6, "bootstrap intervals, sign-test counts and p-value": 1e-9,
       "identities, counts, flags, failures, verdict": "identical"}
ROW_TOL = {"b_pacti": 1e-9, "b_lattice": 1e-9, "b_pacti_value_bound": 1e-9, "b_lattice_value_bound": 1e-9,
           "gap": 1e-9, "lattice_slack": 1e-9, "within_op_slack": 1e-9, "cross_op_slack": 1e-9,
           "tool_slack_pacti": 1e-9, "tool_slack_lattice": 1e-9,
           "lattice_share": 1e-6, "within_op_share": 1e-6, "cross_op_share": 1e-6}
ROW_EXCLUDED = {"seconds_pacti", "seconds_enumeration"}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def compare(a, b, path, tol, diffs, compared):
    """Walk two JSON values; numbers use tol (None means identical), everything else must be equal."""
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            diffs.append({"path": path, "first": sorted(a), "rerun": sorted(b), "rule": "same keys"})
        for k in sorted(set(a) & set(b)):
            compare(a[k], b[k], f"{path}.{k}", tol, diffs, compared)
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            diffs.append({"path": path, "first": len(a), "rerun": len(b), "rule": "same length"})
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{path}[{i}]", tol, diffs, compared)
        return
    compared.append(path)
    numeric = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (a, b))
    if numeric and tol is not None:
        if abs(a - b) > tol:
            diffs.append({"path": path, "first": a, "rerun": b, "rule": f"within {tol}"})
    elif a != b or type(a) is not type(b):
        diffs.append({"path": path, "first": a, "rerun": b, "rule": "identical"})


def analysis_tol(path):
    """Tolerance for one analysis.json leaf: None means identical."""
    if "ci95" in path or "sign_test" in path or "max_abs_tool_slack" in path:
        return 1e-9
    if "median" in path:
        return 1e-6
    return None


def compare_analysis(a, b, path, diffs, compared):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            diffs.append({"path": path, "first": sorted(a), "rerun": sorted(b), "rule": "same keys"})
        for k in sorted(set(a) & set(b)):
            compare_analysis(a[k], b[k], f"{path}.{k}", diffs, compared)
    else:
        compare(a, b, path, analysis_tol(path), diffs, compared)


def strip_run(outputs, run):
    return sorted(o.replace(f"results/extension/{run}/", "") for o in outputs or [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", default="run-1")
    ap.add_argument("--rerun", default="run-2")
    ap.add_argument("--out", required=True)
    ap.add_argument("--meta", help="JSON file with environment, commands and timing notes to merge in")
    args = ap.parse_args()
    d1 = os.path.join(PKG, "results", "extension", args.first)
    d2 = os.path.join(PKG, "results", "extension", args.rerun)
    diffs, compared = [], []
    inputs = {}

    def load(path):
        inputs[os.path.relpath(path, PKG)] = sha256(path)
        with open(path) as f:
            return json.load(f)

    names1 = sorted(f for f in os.listdir(d1) if re.fullmatch(r"group-\d{3}\.json", f))
    names2 = sorted(f for f in os.listdir(d2) if re.fullmatch(r"group-\d{3}\.json", f))
    if names1 != names2:
        diffs.append({"path": "group files", "first": len(names1), "rerun": len(names2), "rule": "same files"})
    rows = 0
    for name in sorted(set(names1) & set(names2)):
        g1, g2 = load(os.path.join(d1, name)), load(os.path.join(d2, name))
        if len(g1) != len(g2):
            diffs.append({"path": name, "first": len(g1), "rerun": len(g2), "rule": "same length"})
        for i, (r1, r2) in enumerate(zip(g1, g2)):
            rows += 1
            if set(r1) != set(r2):
                diffs.append({"path": f"{name}[{i}]", "first": sorted(r1), "rerun": sorted(r2), "rule": "same keys"})
            for k in sorted((set(r1) & set(r2)) - ROW_EXCLUDED):
                compare(r1[k], r2[k], f"{name}[{i}].{k}", ROW_TOL.get(k), diffs, compared)

    a1, a2 = load(os.path.join(d1, "analysis.json")), load(os.path.join(d2, "analysis.json"))
    for k in sorted(set(a1) | set(a2)):
        if k not in a1 or k not in a2:
            diffs.append({"path": f"analysis.{k}", "first": k in a1, "rerun": k in a2, "rule": "same keys"})
        elif k != "wall_seconds":
            compare_analysis(a1[k], a2[k], f"analysis.{k}", diffs, compared)

    r1 = load(os.path.join(PKG, "results", "extension", "console", f"{args.first}-runner-record.json")) \
        if args.first == "run-1" else load(os.path.join(PKG, "results", f"extension-run-{args.first}.json"))
    r2 = load(os.path.join(PKG, "results", f"extension-run-{args.rerun}.json"))
    for k in ("ran", "exit_code", "failure_kept", "verdict"):
        compare(r1.get(k), r2.get(k), f"run_record.{k}", None, diffs, compared)
    compare(strip_run(r1.get("outputs"), args.first), strip_run(r2.get("outputs"), args.rerun), "run_record.outputs",
            None, diffs, compared)

    receipts_ok = 0
    for i in range(len(names2)):
        rp = os.path.join(d2, f"receipt-{i:03d}.json.gz")
        inputs[os.path.relpath(rp, PKG)] = sha256(rp)
        with gzip.open(rp) as g:
            rec = json.load(g)
        receipts_ok += rec["returncode"] == 0 and not rec["timed_out"]
    compare(receipts_ok, len(names2), "rerun receipts exit 0 and no timeout", None, diffs, compared)

    out = {
        "label": "clean rerun",
        "first_run": os.path.relpath(d1, PKG), "rerun": os.path.relpath(d2, PKG),
        "compared": ["every field of every configuration row in group-*.json except timings",
                     "every field of analysis.json except wall_seconds",
                     "run record: ran, exit_code, failure_kept, verdict, output file names",
                     "rerun receipts: exit code and timeout flag"],
        "compared_counts": {"configuration_rows": rows, "leaf_values": len(compared)},
        "excluded_fields": EXCLUDED, "tolerances": TOL,
        "matched": not diffs, "differences": diffs[:200], "difference_count": len(diffs),
        "inputs": inputs,
    }
    if args.meta:
        with open(args.meta) as f:
            meta = json.load(f)
        out = {**{k: v for k, v in out.items() if k != "inputs"}, **meta, "inputs": inputs}
    with open(os.path.join(PKG, args.out), "x") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(f"matched={out['matched']} rows={rows} leaf values={len(compared)} differences={len(diffs)} -> {args.out}")


if __name__ == "__main__":
    main()
