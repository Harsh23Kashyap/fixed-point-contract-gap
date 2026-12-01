"""Gap decomposition runner for the development slice (before the seal) and the evaluation cohort (after it).

  environment/.venv/bin/python scripts/run_study.py --slice dev    results/dev/power/<run>/, no seal needed
  environment/.venv/bin/python scripts/run_study.py --slice eval   results/extension/<run>/, seal must match

One worker subprocess per coefficient triple, each kept in a gzip receipt. Existing outputs are never replaced.
"""
import argparse
import contextlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _guard  # noqa: E402

import study  # noqa: E402


def groups(slice_name: str):
    """Configurations grouped by triple, in a fixed order; regenerated from the rule in src/study.py."""
    rows = study.dev_slice()[0] if slice_name == "dev" else study.evaluation_cohort()[0]
    out = {}
    for ks, family, cfg in rows:
        out.setdefault(ks if family != "paper" else ("paper",), []).append((ks, family, cfg))
    return list(out.values())


def worker(slice_name: str, index: int) -> list:
    recs = []
    for ks, family, cfg in groups(slice_name)[index]:
        rec = study.evaluate_config(cfg)
        rec.update({"family": family, "triple": list(ks)})
        recs.append(rec)
    return recs


def projected_resolution(rows, n_clusters: int, seed: int = study.BOOT_SEED, n_boot: int = 2000) -> dict:
    """Interval width for the median cross-operation share if n_clusters triples looked like these ones."""
    import numpy as np
    primary = [r for r in rows if r["family"] == "primary" and r.get("cross_op_share") is not None]
    clusters = {}
    for r in primary:
        clusters.setdefault(tuple(r["coefs"]), []).append(r["cross_op_share"])
    keys = sorted(clusters)
    rng = np.random.default_rng(seed)
    meds = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(keys), n_clusters)
        meds.append(float(np.median([v for i in pick for v in clusters[keys[i]]])))
    lo, hi = np.percentile(meds, [2.5, 97.5])
    return {"n_clusters": n_clusters, "source_clusters": len(keys), "ci95_width": float(hi - lo), "ci95": [float(lo), float(hi)]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--slice", choices=["dev", "eval"], required=True)
    ap.add_argument("--run", default="run-1")
    a = ap.parse_args()
    if a.slice == "eval":
        changed = _guard.integrity.check_seal(_guard.PKG)
        if changed:
            sys.exit(f"seal mismatch, refusing to run: {changed}")
        out = os.path.join(_guard.PKG, "results", "extension", a.run)
        name = "extension-run.json" if a.run == "run-1" else f"extension-run-{a.run}.json"
        record = os.path.join(_guard.PKG, "results", name)
    else:
        out = os.path.join(_guard.PKG, "results", "dev", "power", a.run)
        record = None
    _guard.refuse_existing(*[p for p in (out, record) if p])
    os.makedirs(out)
    log = os.path.join(out, "progress.jsonl")
    started = time.time()
    rows, failures = [], []
    n = len(groups(a.slice))
    _guard.progress(log, event="start", slice=a.slice, groups=n)
    for i in range(n):
        res = _guard.call_worker(os.path.abspath(__file__), ["--slice", a.slice, "--index", str(i)],
                                 os.path.join(out, f"receipt-{i:03d}.json.gz"), timeout=3600)
        if res["ok"]:
            rows.extend(res["result"])
            _guard.write_json_new(os.path.join(out, f"group-{i:03d}.json"), res["result"])
        else:
            failures.append({"index": i, **res})
        _guard.progress(log, event="group", index=i, ok=res["ok"], seconds=res.get("seconds"))
    analysis = study.analyse(rows)
    analysis["worker_failures"] = failures
    if failures:
        analysis["verdict"] = f"failure: {len(failures)} of {n} worker calls crashed or timed out; not interpreted"
    analysis["wall_seconds"] = round(time.time() - started, 1)
    if a.slice == "dev":
        paper = [r for r in rows if r["family"] == "paper"]
        analysis["paper_filter"] = paper[0] if paper else None
        analysis["ordering_b_pacti_above_e"] = sum(1 for r in rows if r.get("gap") is not None and r["gap"] > 0)
        analysis["rows_with_gap_value"] = sum(1 for r in rows if r.get("gap") is not None)
        analysis["projected"] = [projected_resolution(rows, k) for k in (20, 40, 60)]
    _guard.write_json_new(os.path.join(out, "analysis.json"), analysis)
    if a.slice == "eval":
        outputs = sorted(os.path.relpath(os.path.join(out, f), _guard.PKG) for f in os.listdir(out))
        _guard.write_json_new(record, {
            "ran": True, "exit_code": 1 if failures else 0, "failure_kept": bool(failures),
            "run_dir": os.path.relpath(out, _guard.PKG), "outputs": outputs, "verdict": analysis["verdict"],
        })
    _guard.progress(log, event="end", failures=len(failures))
    print(json.dumps({k: analysis[k] for k in ("verdict", "cross_op_share", "sign_test", "unsound_rows", "pacti_failure_fraction")}, indent=1))
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        ap = argparse.ArgumentParser()
        ap.add_argument("--worker", action="store_true")
        ap.add_argument("--slice", required=True)
        ap.add_argument("--index", type=int, required=True)
        w = ap.parse_args()
        with contextlib.redirect_stdout(sys.stderr):
            recs = worker(w.slice, w.index)
        print(json.dumps(recs, default=str))
    else:
        main()
