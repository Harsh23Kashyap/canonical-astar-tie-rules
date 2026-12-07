"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


ROWS = "results/extension-eval/rows.jsonl"
ANALYSIS = "results/extension-eval/analysis.json"
TIES = ("low_g", "high_g")


def project_results():
    """Per-problem A* and Canonical A* counts under both tie rules. JPS rows are left out: JPS did not match the paper."""
    analysis = json.load(open(os.path.join(PKG, ANALYSIS)))
    problems = {}
    for line in open(os.path.join(PKG, ROWS)):
        r = json.loads(line)
        if r["algo"] == "jps":
            continue
        p = problems.setdefault(r["id"], {"id": r["id"], "map": r["map"], "bucket": r["bucket"], "optimal": r["optimal"], "runs": {}})
        p["runs"].setdefault(r["tie"], {})[r["algo"]] = {k: r[k] for k in ("expansions", "expansions_below_cstar", "cost")}
    assert len(problems) == 300 and all(set(p["runs"]) == set(TIES) for p in problems.values())
    summary = {t: {k: analysis[t][k] for k in ("ratio", "ci95", "n_problems", "n_maps", "decision", "mechanism_below_cstar_equal", "costs_optimal")} for t in TIES}
    return {"rows_sha256": sha256(os.path.join(PKG, ROWS)), "summary": summary, "problems": list(problems.values())}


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
    data.update(project_results())
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
