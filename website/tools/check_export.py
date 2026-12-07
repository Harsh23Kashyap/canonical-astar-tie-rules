"""Check a case export from the site against the raw result rows and claims.json. Usage: check_export.py <export.json>

Run from the package folder or anywhere: paths resolve from this file. Exit 0 only if every count, ratio and
provenance field matches."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROWS = os.path.join(PKG, "results", "extension-eval", "rows.jsonl")
ANALYSIS = os.path.join(PKG, "results", "extension-eval", "analysis.json")
FIELDS = ("expansions", "expansions_below_cstar", "cost")


def main(path):
    exp = json.load(open(path))
    problems = []
    if exp.get("kind") != "canonical-astar-case" or exp.get("schema") != 1:
        problems.append("not a canonical-astar-case export, schema 1")
    rows_digest = hashlib.sha256(open(ROWS, "rb").read()).hexdigest()
    if exp.get("rows_sha256") != rows_digest:
        problems.append("rows_sha256 does not match results/extension-eval/rows.jsonl")
    for site_data in (os.path.join(PKG, "website", "dist", "data.json"), os.path.join(PKG, "website", "public", "data.json")):
        if os.path.exists(site_data):
            if json.load(open(site_data)).get("data_sha256") != exp.get("data_sha256"):
                problems.append(f"data_sha256 differs from {os.path.relpath(site_data, PKG)}")
            break
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in claims.json")
    case = exp.get("case", {})
    rows = [json.loads(line) for line in open(ROWS)]
    mine = [r for r in rows if r["id"] == case.get("id") and r["algo"] in ("astar", "castar")]
    if len(mine) != 4:
        problems.append(f"case {case.get('id')!r} has {len(mine)} A*/Canonical A* rows, expected 4")
    for r in mine:
        got = case.get("runs", {}).get(r["tie"], {}).get(r["algo"], {})
        for k in FIELDS:
            if got.get(k) != r[k]:
                problems.append(f"{r['tie']} {r['algo']} {k}: export {got.get(k)} vs rows {r[k]}")
        for k in ("map", "bucket", "optimal"):
            if case.get(k) != r[k]:
                problems.append(f"{k}: export {case.get(k)} vs rows {r[k]}")
    if len(mine) == 4:
        for tie in ("low_g", "high_g"):
            a = next(r for r in mine if r["tie"] == tie and r["algo"] == "astar")["expansions"]
            c = next(r for r in mine if r["tie"] == tie and r["algo"] == "castar")["expansions"]
            if abs(exp.get("ratios", {}).get(tie, -1) - c / a) > 1e-12:
                problems.append(f"{tie} ratio does not equal Canonical A* over A* expansions")
    analysis = json.load(open(ANALYSIS))
    for tie in ("low_g", "high_g"):
        if exp.get("cohort", {}).get(tie) != analysis[tie]["ratio"]:
            problems.append(f"{tie} cohort ratio differs from analysis.json")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", case.get("id"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
