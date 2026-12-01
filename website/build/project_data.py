"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os
import statistics

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run-1")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def parse_setting(key):
    parts = dict(p.split("=") for p in key.split("|"))
    return {"x": int(float(parts["x"])), "c": int(float(parts["c"])), "prod": int(float(parts["prod"])), "acc": int(float(parts["acc"]))}


def project_case(row, setting_index):
    """The fields the bench shows, copied unchanged from one row of a validated group file."""
    return {
        "key": row["key"],
        "triple": row["triple"],
        "coefs": row["coefs"],
        "setting": setting_index,
        "family": row["family"],
        "b_pacti": row["b_pacti"],
        "b_pacti_closed": row["closed_form"]["exact"],
        "b_lattice": row["b_lattice"],
        "b_lattice_closed": row["closed_form_lattice"]["exact"],
        "b_tap": row["b_tap"]["exact"],
        "b_tap_float": row["b_tap"]["float"],
        "e_max": row["e_max"]["exact"],
        "e_max_float": row["e_max"]["float"],
        "argmax_inputs": row["argmax_inputs"],
        "op_maxima_mult": [m["exact"] for m in row["op_maxima_mult"]],
        "op_maxima_add": [m["exact"] for m in row["op_maxima_add"]],
        "lattice_share": row["lattice_share"],
        "within_op_share": row["within_op_share"],
        "cross_op_share": row["cross_op_share"],
    }


def build_results():
    analysis = json.load(open(os.path.join(RUN, "analysis.json")))
    groups = [json.load(open(os.path.join(RUN, f"group-{i:03d}.json"))) for i in range(40)]
    setting_keys = []
    for row in groups[0]:
        skey = row["key"].split("|", 1)[1]
        setting_keys.append((skey, row["family"]))
    settings = []
    for skey, family in setting_keys:
        s = {"key": skey, "family": family, **parse_setting(skey)}
        s["dropped_bits"] = s["prod"] - s["acc"]
        s["median_cross_op_share"] = analysis["per_setting_median_cross_share"].get(skey)
        settings.append(s)
    index = {skey: i for i, (skey, _) in enumerate(setting_keys)}
    cases, triples = [], []
    for g in groups:
        primary = []
        for row in g:
            skey = row["key"].split("|", 1)[1]
            cases.append(project_case(row, index[skey]))
            if row["family"] == "primary":
                primary.append(row["cross_op_share"])
        triples.append({"triple": g[0]["triple"], "coefs": g[0]["coefs"], "median_cross_op_share": statistics.median(primary)})
    below = sum(1 for t in triples if t["median_cross_op_share"] < 0.5)
    above = sum(1 for t in triples if t["median_cross_op_share"] > 0.5)
    sign = analysis["sign_test"]
    assert (below, above) == (sign["below"], sign["above"]), "triple medians disagree with the recorded sign test"
    summary = {
        "median": analysis["cross_op_share"]["median"],
        "ci95": analysis["cross_op_share"]["ci95"],
        "rows": analysis["cross_op_share"]["rows"],
        "clusters": analysis["cross_op_share"]["clusters"],
        "target": 0.5,
    }
    return {"source_run": "results/extension/run-1", "settings": settings, "cases": cases, "triples": triples, "summary": summary}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(build_results())
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
