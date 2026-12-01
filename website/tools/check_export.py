"""Check a case-bench export against the saved results. Usage: python3 website/tools/check_export.py <export.json>

Run from the package folder. Exit 0 only if the provenance matches the shipped data.json, every claim id exists,
both configurations match their rows in results/extension/run-1 field by field, and the shares and their
difference recompute from the bounds.
"""
import glob
import hashlib
import json
import os
import sys
from fractions import Fraction

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def load_data():
    for rel in ("website/dist/data.json", "website/public/data.json"):
        path = os.path.join(PKG, rel)
        if os.path.exists(path):
            return json.load(open(path)), rel
    raise SystemExit("FAIL no data.json found; run npm run build in website/")


def result_rows(run_dir):
    rows = {}
    for path in sorted(glob.glob(os.path.join(PKG, run_dir, "group-*.json"))):
        for row in json.load(open(path)):
            rows[row["key"]] = row
    return rows


def expected_fields(row):
    return {
        "key": row["key"], "triple": row["triple"], "coefs": row["coefs"], "family": row["family"],
        "b_pacti": row["b_pacti"], "b_pacti_closed": row["closed_form"]["exact"],
        "b_lattice": row["b_lattice"], "b_lattice_closed": row["closed_form_lattice"]["exact"],
        "b_tap": row["b_tap"]["exact"], "b_tap_float": row["b_tap"]["float"],
        "e_max": row["e_max"]["exact"], "e_max_float": row["e_max"]["float"], "argmax_inputs": row["argmax_inputs"],
        "op_maxima_mult": [m["exact"] for m in row["op_maxima_mult"]], "op_maxima_add": [m["exact"] for m in row["op_maxima_add"]],
        "lattice_share": row["lattice_share"], "within_op_share": row["within_op_share"], "cross_op_share": row["cross_op_share"],
    }


def main(path):
    problems = []
    exp = json.load(open(path))
    data, data_rel = load_data()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append(f"{data_rel} does not match its own data_sha256")
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs from data.json")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from data.json")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append(f"claim_ids not all in claims.json: {exp.get('claim_ids')}")
    if exp.get("source_run") != data.get("source_run"):
        problems.append("source_run differs from data.json")
    rows = result_rows(exp.get("source_run", ""))
    cases = exp.get("cases", [])
    if len(cases) != 2:
        problems.append(f"expected 2 cases, found {len(cases)}")
    for case in cases:
        row = rows.get(case.get("key"))
        if row is None:
            problems.append(f"case {case.get('key')} not found in {exp.get('source_run')}")
            continue
        for k, v in expected_fields(row).items():
            if case.get(k) != v:
                problems.append(f"case {case['key']}: {k} is {case.get(k)!r}, results have {v!r}")
        gap = case["b_pacti"] - float(Fraction(case["e_max"]))
        if gap > 0 and case["cross_op_share"] is not None:
            s = float(Fraction(case["b_tap"]) - Fraction(case["e_max"])) / gap
            if abs(s - case["cross_op_share"]) > 1e-9:
                problems.append(f"case {case['key']}: cross_op_share does not recompute ({s} vs {case['cross_op_share']})")
    if len(cases) == 2:
        if cases[0].get("triple") != cases[1].get("triple"):
            problems.append("the two cases are from different triples")
        sel = exp.get("selection", {})
        keys = [c.get("key", "").split("|", 1)[-1] for c in cases]
        if [sel.get("setting_key"), sel.get("compare_setting_key")] != keys or sel.get("triple") != cases[0].get("triple"):
            problems.append("selection does not name the exported cases")
        a, b = cases[0].get("cross_op_share"), cases[1].get("cross_op_share")
        want = None if a is None or b is None else b - a
        got = exp.get("comparison", {}).get("cross_op_share_difference")
        if (want is None) != (got is None) or (want is not None and abs(want - got) > 1e-12):
            problems.append(f"comparison difference {got} does not equal {want}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(cases)} cases, claims {exp.get('claim_ids')})")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
