import json
import os
import shutil
import subprocess
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import _guard  # noqa: E402
import study  # noqa: E402


def test_triple_draw_is_deterministic_and_respects_exclusions():
    a = study.draw_triples(99, 8)
    assert a == study.draw_triples(99, 8)
    assert all(7 <= k <= 90 for t in a for k in t) and all(sum(t) <= 99 for t in a)
    assert len(set(a)) == 8
    b = study.draw_triples(99, 8, exclude=frozenset(a[:4]))
    assert not set(a[:4]) & set(b)


def test_evaluation_rule_excludes_development_triples(monkeypatch):
    monkeypatch.setattr(study, "EVAL_SEED", study.DEV_SEED)
    monkeypatch.setattr(study, "N_EVAL_TRIPLES", 5)
    _, dev = study.dev_slice()
    _, ev = study.evaluation_cohort()
    assert len(ev) == 5 and not set(dev) & set(ev) and (20, 60, 20) not in ev


def test_grid_sizes():
    primary, exact = study.word_length_settings()
    assert len(primary) == 8 and len(exact) == 4
    assert all(a.f < p.f for _, _, p, a in primary) and all(a == p for _, _, p, a in exact)


def _rows(shares, per_cluster=2, family="primary"):
    rows = []
    for i, s in enumerate(shares):
        for _ in range(per_cluster):
            rows.append({"coefs": [f"0.{10 + i}"], "family": family, "key": f"c=0.{10 + i}|x=6.0", "b_pacti": 1.0, "b_lattice": 1.0, "gap": 0.1,
                         "cross_op_share": s, "lattice_share": 0.1, "within_op_share": 0.9 - s,
                         "sound_b_pacti": True, "sound_b_lattice": True, "sound_b_tap": True})
    return rows


@pytest.mark.parametrize("shares,start", [
    ([0.1, 0.15, 0.2, 0.12, 0.18, 0.05, 0.22, 0.3, 0.11, 0.14, 0.09, 0.2], "H1 supported"),
    ([0.9, 0.85, 0.8, 0.88, 0.95, 0.7, 0.75, 0.92, 0.81, 0.86, 0.77, 0.9], "H1 rejected"),
    ([0.48, 0.52, 0.47, 0.53, 0.49, 0.51, 0.46, 0.54, 0.5, 0.45, 0.55, 0.52], "tie"),
    ([0.1, 0.2, 0.15], "inconclusive"),
    ([0.1, 0.9, 0.2, 0.8, 0.3, 0.7, 0.05, 0.95, 0.4, 0.6, 0.35, 0.65], "inconclusive"),
])
def test_verdict_rules(shares, start):
    assert study.analyse(_rows(shares))["verdict"].startswith(start)


def test_negative_control_miss_is_a_failure():
    rows = _rows([0.1] * 12) + [{"coefs": ["0.5"], "family": "exact_adders", "b_tap": {"exact": "1/10"}, "e_max": {"exact": "1/20"}}]
    assert study.analyse(rows)["verdict"].startswith("failure: the exact-adder")
    rows[-1]["e_max"] = {"exact": "1/10"}
    assert study.analyse(rows)["verdict"].startswith("H1 supported")


def test_unsound_row_is_a_failure():
    rows = _rows([0.1] * 12)
    rows[0]["sound_b_lattice"] = False
    assert study.analyse(rows)["verdict"].startswith("failure")


def test_refuses_to_overwrite(tmp_path):
    p = tmp_path / "x.json"
    _guard.write_json_new(str(p), {"a": 1})
    with pytest.raises(FileExistsError):
        _guard.write_json_new(str(p), {"a": 2})
    with pytest.raises(SystemExit):
        _guard.refuse_existing(str(p))


def _copy_package(tmp_path):
    pkg = tmp_path / "pkg"
    for d in ("src", "scripts"):
        shutil.copytree(os.path.join(PKG, d), pkg / d, ignore=shutil.ignore_patterns("__pycache__"))
    (pkg / "results").mkdir()
    (pkg / "PROTOCOL.md").write_text("protocol\n")
    return pkg


def _run_eval(pkg):
    env = {"PATH": "/usr/bin:/bin", "PRT_TOOLKIT": _guard.TOOLKIT}
    return subprocess.run([sys.executable, str(pkg / "scripts" / "run_study.py"), "--slice", "eval"],
                          capture_output=True, text=True, env=env, timeout=120)


def test_eval_runner_refuses_a_broken_seal(tmp_path):
    pkg = _copy_package(tmp_path)
    _guard.integrity.seal(str(pkg), ["PROTOCOL.md", "scripts/run_study.py"])
    (pkg / "PROTOCOL.md").write_text("edited after the seal\n")
    proc = _run_eval(pkg)
    assert proc.returncode != 0 and "seal mismatch" in proc.stderr
    assert not (pkg / "results" / "extension").exists()


def test_eval_runner_refuses_an_existing_run(tmp_path):
    pkg = _copy_package(tmp_path)
    _guard.integrity.seal(str(pkg), ["PROTOCOL.md", "scripts/run_study.py"])
    (pkg / "results" / "extension" / "run-1").mkdir(parents=True)
    proc = _run_eval(pkg)
    assert proc.returncode != 0 and "refusing to overwrite" in proc.stderr
    assert json.load(open(pkg / "results" / "freeze.json"))["files"]


def test_eval_runner_refuses_an_existing_run_record(tmp_path):
    pkg = _copy_package(tmp_path)
    _guard.integrity.seal(str(pkg), ["PROTOCOL.md", "scripts/run_study.py"])
    (pkg / "results" / "extension-run.json").write_text("{}\n")
    proc = _run_eval(pkg)
    assert proc.returncode != 0 and "refusing to overwrite" in proc.stderr
    assert not (pkg / "results" / "extension").exists()
