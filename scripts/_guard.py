"""Shared runner plumbing: package paths, the toolkit's integrity helpers, a credential-free worker environment."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(PKG, "src")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
TOOLKIT = os.environ.get("PRT_TOOLKIT") or os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")

sys.path.insert(0, TOOLKIT)
sys.path.insert(0, SRC)
from prt import integrity  # noqa: E402  (fails closed when the toolkit is missing)


def worker_env() -> dict:
    """Only what Python needs; no tokens, keys or cloud profiles reach the worker."""
    return {
        "PATH": "/usr/bin:/bin",
        "PYTHONPATH": SRC,
        "PYTHONHASHSEED": "0",
        "LC_ALL": "C",
        "MPLCONFIGDIR": os.path.join(PKG, "environment", ".mplconfig"),
        "OMP_NUM_THREADS": "1",
    }


def refuse_existing(*paths) -> None:
    taken = [p for p in paths if os.path.exists(p)]
    if taken:
        sys.exit(f"refusing to overwrite existing results: {taken}")


def write_json_new(path: str, obj) -> None:
    with integrity.open_new(path) as f:
        json.dump(obj, f, indent=1, default=str)
        f.write("\n")


def call_worker(script: str, args: list, receipt: str, timeout: int = 3600) -> dict:
    """One expensive call, kept whole in a gzip receipt; the worker prints one JSON object on stdout."""
    cmd = [PY, script, "--worker", *args]
    rec = integrity.run_with_receipt(cmd, receipt, cwd=PKG, timeout=timeout, env=worker_env())
    if rec["returncode"] != 0 or rec["timed_out"]:
        return {"ok": False, "returncode": rec["returncode"], "timed_out": rec["timed_out"], "stderr_tail": rec["stderr"][-2000:]}
    return {"ok": True, "seconds": rec["seconds"], "result": json.loads(rec["stdout"])}


def progress(path: str, **fields) -> None:
    integrity.append_progress(path, {"time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **fields})
