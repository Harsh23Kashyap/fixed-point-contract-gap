"""Per-configuration measurements, the development slice and evaluation cohort rules, and the analysis."""
import random
import time
from fractions import Fraction

import numpy as np

from fxp_contracts import PAPER_FILTER, FilterConfig, Fmt, compose_filter, quantize_coef
from fxp_sim import closed_form_bound, decompose, exhaustive_max, per_operation_maxima

DEV_SEED = 7
EVAL_SEED = 20261201
BOOT_SEED = 20261202
N_DEV_TRIPLES = 6
N_EVAL_TRIPLES = 40
N_BOOT = 10000
TIE_LOW, TIE_HIGH = 0.40, 0.60
GAP_FLOOR = 1e-12


def word_length_settings():
    """Fixed grid: inputs 5 or 6 bits, coefficients 6 or 8, products keep 2 more bits than inputs,
    adders keep 2 fewer or 1 fewer bits than products (primary family) or all of them (exact-adder family)."""
    primary, exact = [], []
    for xn in (5, 6):
        for cn in (6, 8):
            pn = xn + 2
            for an in (pn - 2, pn - 1):
                primary.append((Fmt(xn, 0), Fmt(cn, 0), Fmt(pn, 0), Fmt(an, 0)))
            exact.append((Fmt(xn, 0), Fmt(cn, 0), Fmt(pn, 0), Fmt(pn, 0)))
    return primary, exact


def draw_triples(seed: int, count: int, exclude=frozenset()):
    """Coefficient triples 0.07 to 0.90 in steps of 0.01 with sum at most 0.99, drawn uniformly by rejection."""
    rng = random.Random(seed)
    out = []
    while len(out) < count:
        ks = tuple(rng.randint(7, 90) for _ in range(3))
        if sum(ks) > 99 or ks in exclude or ks in out:
            continue
        out.append(ks)
    return out


def triple_to_coefs(ks):
    return tuple(f"0.{k:02d}" for k in ks)


def configs_for(triples):
    primary, exact = word_length_settings()
    rows = []
    for ks in triples:
        for family, settings in (("primary", primary), ("exact_adders", exact)):
            for x, c, p, a in settings:
                rows.append((ks, family, FilterConfig(coefs=triple_to_coefs(ks), x=x, c=c, prod=p, acc=a)))
    return rows


def dev_slice():
    """Paper filter plus six development triples; these are the only configurations examined before the seal."""
    triples = draw_triples(DEV_SEED, N_DEV_TRIPLES, exclude=frozenset({(20, 60, 20)}))
    return [((20, 60, 20), "paper", PAPER_FILTER)] + configs_for(triples), triples


def evaluation_cohort():
    """Forty triples from the evaluation seed, disjoint from the development triples and the paper's."""
    dev = set(draw_triples(DEV_SEED, N_DEV_TRIPLES, exclude=frozenset({(20, 60, 20)})))
    triples = draw_triples(EVAL_SEED, N_EVAL_TRIPLES, exclude=frozenset(dev | {(20, 60, 20)}))
    return configs_for(triples), triples


def _q(x):
    return {"exact": str(x), "float": float(x)} if isinstance(x, Fraction) else x


def evaluate_config(cfg: FilterConfig) -> dict:
    """Every quantity for one configuration. Pacti failures are recorded, not raised."""
    rec = {"key": cfg.key(), "coefs": list(cfg.coefs)}
    rec["coef_numerators"] = [quantize_coef(d, cfg.c)[0] for d in cfg.coefs]
    t0 = time.perf_counter()
    for name, lattice in (("b_pacti", False), ("b_lattice", True)):
        try:
            err_bound, val_bound, _ = compose_filter(cfg, lattice=lattice)
            rec[name], rec[name + "_value_bound"], rec[name + "_failure"] = err_bound, val_bound, None
        except ValueError as exc:
            rec[name], rec[name + "_value_bound"] = None, None
            rec[name + "_failure"] = str(exc).splitlines()[0][:300]
    t1 = time.perf_counter()
    ex = exhaustive_max(cfg)
    ops = per_operation_maxima(cfg)
    t2 = time.perf_counter()
    closed, closed_lat = closed_form_bound(cfg), closed_form_bound(cfg, lattice=True)
    rec.update({
        "closed_form": _q(closed), "closed_form_lattice": _q(closed_lat),
        "e_max": _q(ex["max_error"]), "e_min": _q(ex["min_error"]), "argmax_inputs": ex["argmax_inputs"],
        "triples_visited": ex["triples_visited"],
        "b_tap": _q(ops["total"]), "op_maxima_mult": [_q(m) for m in ops["mult"]], "op_maxima_add": [_q(a) for a in ops["add"]],
        "seconds_pacti": round(t1 - t0, 4), "seconds_enumeration": round(t2 - t1, 4),
    })
    rec["sound_b_tap"] = ops["total"] >= ex["max_error"]
    if rec["b_pacti"] is not None and rec["b_lattice"] is not None:
        rec.update(decompose(rec["b_pacti"], rec["b_lattice"], ops["total"], ex["max_error"]))
        rec["sound_b_pacti"] = rec["b_pacti"] >= float(ex["max_error"]) - 1e-9
        rec["sound_b_lattice"] = rec["b_lattice"] >= float(ex["max_error"]) - 1e-9
        rec["tool_slack_pacti"] = rec["b_pacti"] - float(closed)
        rec["tool_slack_lattice"] = rec["b_lattice"] - float(closed_lat)
    return rec


def _median(values):
    return float(np.median(np.asarray(values, dtype=float)))


def cluster_bootstrap_median(rows, field, n_boot=N_BOOT, seed=BOOT_SEED):
    """Median of field over rows, with a 95 percent percentile interval from resampling clusters (triples)."""
    clusters = {}
    for r in rows:
        if r.get(field) is not None:
            clusters.setdefault(tuple(r["coefs"]), []).append(r[field])
    keys = sorted(clusters)
    if not keys:
        return {"median": None, "ci95": None, "clusters": 0, "rows": 0}
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(keys), len(keys))
        boots.append(_median([v for i in pick for v in clusters[keys[i]]]))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    allv = [v for k in keys for v in clusters[k]]
    return {"median": _median(allv), "ci95": [float(lo), float(hi)], "clusters": len(keys), "rows": len(allv)}


def sign_test_clusters(rows, field="cross_op_share", centre=0.5):
    """Exact two-sided binomial test on cluster medians above versus below centre; ties within 1e-9 dropped."""
    from scipy.stats import binomtest
    clusters = {}
    for r in rows:
        if r.get(field) is not None:
            clusters.setdefault(tuple(r["coefs"]), []).append(r[field])
    meds = [_median(v) for v in clusters.values()]
    below = sum(m < centre - 1e-9 for m in meds)
    above = sum(m > centre + 1e-9 for m in meds)
    n = below + above
    p = binomtest(below, n, 0.5).pvalue if n else None
    return {"below": below, "above": above, "non_tied": n, "p_value": p}


def verdict(boot: dict, sign: dict, excluded_frac: float, failure_frac: float, unsound: int, control_misses: int = 0) -> str:
    """Decision rule fixed in PROTOCOL.md."""
    if unsound > 0:
        return "failure: a bound fell below the exhaustive maximum"
    if control_misses > 0:
        return "failure: the exact-adder negative control did not give a zero cross-operation share"
    if failure_frac > 0.10:
        return "failure: Pacti composition failed on more than 10 percent of primary configurations"
    if boot["ci95"] is None or excluded_frac > 0.25 or sign["non_tied"] < 10:
        return "inconclusive: below the precision floor"
    lo, hi = boot["ci95"]
    if TIE_LOW <= lo and hi <= TIE_HIGH:
        return "tie: both sources of slack matter about equally"
    if hi < 0.5:
        return "H1 supported: most of the gap comes from inside single operations"
    if lo > 0.5:
        return "H1 rejected: most of the gap comes from cross-operation non-coincidence, as the paper says"
    return "inconclusive: interval contains 0.5 and is not inside the tie band"


def analyse(rows) -> dict:
    primary = [r for r in rows if r["family"] == "primary"]
    exact = [r for r in rows if r["family"] == "exact_adders"]
    composed = [r for r in primary if r.get("b_pacti") is not None and r.get("b_lattice") is not None]
    with_gap = [r for r in composed if r["gap"] > GAP_FLOOR]
    unsound = sum(1 for r in rows if r.get("sound_b_pacti") is False or r.get("sound_b_lattice") is False or r.get("sound_b_tap") is False)
    failure_frac = 1 - len(composed) / len(primary) if primary else 1.0
    excluded_frac = 1 - len(with_gap) / len(composed) if composed else 1.0
    boot = cluster_bootstrap_median(with_gap, "cross_op_share")
    sign = sign_test_clusters(with_gap)
    control_zero = sum(1 for r in exact if r.get("b_tap", {}).get("exact") == r.get("e_max", {}).get("exact"))
    per_setting = {}
    for r in with_gap:
        per_setting.setdefault(r["key"].split("|", 1)[1], []).append(r["cross_op_share"])
    out = {
        "primary_rows": len(primary), "primary_composed": len(composed), "primary_with_gap": len(with_gap),
        "unsound_rows": unsound, "pacti_failure_fraction": failure_frac, "excluded_fraction": excluded_frac,
        "cross_op_share": boot, "sign_test": sign,
        "verdict": verdict(boot, sign, excluded_frac, failure_frac, unsound, len(exact) - control_zero),
        "secondary": {k: cluster_bootstrap_median(with_gap, k) for k in ("lattice_share", "within_op_share")},
        "exact_adders_rows": len(exact),
        "exact_adders_cross_share_zero": control_zero,
        "per_setting_median_cross_share": {k: _median(v) for k, v in sorted(per_setting.items())},
        "max_abs_tool_slack_pacti": max((abs(r["tool_slack_pacti"]) for r in rows if "tool_slack_pacti" in r), default=None),
        "max_abs_tool_slack_lattice": max((abs(r["tool_slack_lattice"]) for r in rows if "tool_slack_lattice" in r), default=None),
    }
    return out
