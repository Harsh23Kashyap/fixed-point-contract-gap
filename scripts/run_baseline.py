"""Baseline on the development slice: the paper's two-adder example, word-length search and 3-tap filter.

Usage: environment/.venv/bin/python scripts/run_baseline.py
Writes results/dev/baseline/ once; refuses to run again over existing outputs.
"""
import contextlib
import json
import os
import platform
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _guard  # noqa: E402

OUT = os.path.join(_guard.PKG, "results", "dev", "baseline")


def worker() -> dict:
    from fractions import Fraction

    import numpy
    import scipy
    import sympy

    from fxp_contracts import PAPER_FILTER, TWO_ADDER, compose_filter, single_var_bound, two_adder_system, word_length_search
    from fxp_sim import closed_form_bound, exhaustive_max, per_operation_maxima

    res = {"versions": {"python": platform.python_version(), "numpy": numpy.__version__, "scipy": scipy.__version__, "sympy": sympy.__version__}}
    unbounded = {"p1": TWO_ADDER["x1"].max_value, "p2": TWO_ADDER["x2"].max_value, "p4": TWO_ADDER["x4"].max_value}
    try:
        two_adder_system(unbounded)
        res["two_adder_unbounded"] = {"composed": True}
    except ValueError as exc:
        res["two_adder_unbounded"] = {"composed": False, "message": " ".join(str(exc).split())[:400]}
    for label, p4 in (("p4_0.0625", Fraction(1, 16)), ("p4_0.03125", Fraction(1, 32))):
        bounds = {"p1": Fraction(2), "p2": Fraction(15, 4), "p4": p4}
        t = time.perf_counter()
        system = two_adder_system(bounds)
        n, tried, _ = word_length_search(bounds)
        res[f"two_adder_{label}"] = {
            "x5a_bound": single_var_bound(system, "p5_a"), "x5e_bound": single_var_bound(system, "p5_e"),
            "guarantees": [str(t_) for t_ in system.g.terms], "word_length_x3n": n, "tried": tried,
            "seconds": round(time.perf_counter() - t, 4),
        }
    t = time.perf_counter()
    b, v, system = compose_filter(PAPER_FILTER)
    bl, _, _ = compose_filter(PAPER_FILTER, lattice=True)
    t_pacti = time.perf_counter() - t
    t = time.perf_counter()
    full, replay = exhaustive_max(PAPER_FILTER), exhaustive_max(PAPER_FILTER, increasing_only=True)
    ops = per_operation_maxima(PAPER_FILTER)
    t_enum = time.perf_counter() - t
    res["filter"] = {
        "b_pacti": b, "b_pacti_value_bound": v, "b_lattice": bl, "guarantees": [str(t_) for t_ in system.g.terms],
        "closed_form": str(closed_form_bound(PAPER_FILTER)), "closed_form_lattice": str(closed_form_bound(PAPER_FILTER, lattice=True)),
        "exhaustive": {k: str(x) if isinstance(x, Fraction) else x for k, x in full.items()},
        "notebook_replay": {k: str(x) if isinstance(x, Fraction) else x for k, x in replay.items()},
        "exhaustive_float": float(full["max_error"]), "replay_float": float(replay["max_error"]),
        "per_op_mult": [str(m) for m in ops["mult"]], "per_op_add": [str(a) for a in ops["add"]], "b_tap": str(ops["total"]),
        "seconds_pacti": round(t_pacti, 4), "seconds_enumeration": round(t_enum, 4),
    }
    return res


def main() -> None:
    summary = os.path.join(OUT, "baseline.json")
    receipt = os.path.join(OUT, "receipt-baseline.json.gz")
    _guard.refuse_existing(summary, receipt)
    os.makedirs(OUT, exist_ok=True)
    log = os.path.join(OUT, "progress.jsonl")
    _guard.progress(log, event="start", stage="baseline")
    out = _guard.call_worker(os.path.abspath(__file__), [], receipt, timeout=1800)
    _guard.progress(log, event="end", stage="baseline", ok=out["ok"])
    _guard.write_json_new(summary, out)
    print(json.dumps(out, indent=1, default=str)[:4000])
    if not out["ok"]:
        sys.exit(1)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        with contextlib.redirect_stdout(sys.stderr):
            res = worker()
        print(json.dumps(res, default=str))
    else:
        main()
