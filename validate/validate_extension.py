"""Independent validator for results/extension-eval.

Built from PROTOCOL.md and the raw rows only; it imports nothing from src/ or scripts/.
It redraws the evaluation cohort from the scenario files, recomputes the primary endpoint
(CA*/A* ratio of mean expansions, map-clustered delta-method 95% CI) and every reported count,
and runs planted corruptions that a correct validator must reject.

Usage: python3 validate/validate_extension.py [run_dir] [record_name]
"""
import copy
import hashlib
import json
import math
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The shared cache sits two levels above the package; MOVINGAI_DAO_DIR overrides it on another machine.
DATA = os.environ.get("MOVINGAI_DAO_DIR") or os.path.normpath(os.path.join(PKG, "..", "..", "cache", "datasets", "movingai-dao"))
DEV_SEED, DEV_SIZE, EVAL_SEED, EVAL_SIZE = 174001, 300, 174002, 300
ALGOS, TIES = ("astar", "castar", "jps"), ("high_g", "low_g")
MARGIN = (0.97, 1.03)
COST_TOL = 1e-5  # scenario optimal is printed to 7 decimals
NUM_TOL = 1e-12  # PROTOCOL.md, Rerun tolerance


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def scenario_problems():
    """Every scenario line, in sorted file order, id = map#index within its .scen file."""
    out = []
    sdir = os.path.join(DATA, "scen")
    for name in sorted(os.listdir(sdir)):
        if not name.endswith(".scen"):
            continue
        with open(os.path.join(sdir, name)) as fh:
            lines = fh.read().splitlines()[1:]
        k = 0
        for ln in lines:
            p = ln.split("\t")
            if len(p) < 9:
                continue
            out.append({"id": f"{p[1]}#{k}", "map": p[1], "bucket": int(p[0]), "optimal": float(p[8])})
            k += 1
    return out


def expected_cohort(problems):
    dev = {p["id"] for p in random.Random(DEV_SEED).sample(problems, DEV_SIZE)}
    rest = [p for p in problems if p["id"] not in dev]
    return random.Random(EVAL_SEED).sample(rest, EVAL_SIZE), dev


def ratio_ci(pairs):
    """pairs: list of (map, a_i, c_i). Ratio of means with map-clustered delta-method SE, k/(k-1)."""
    sa = sum(a for _, a, _ in pairs)
    sc = sum(c for _, _, c in pairs)
    r = sc / sa
    by_map = {}
    for m, a, c in pairs:
        by_map[m] = by_map.get(m, 0.0) + (c - r * a)
    k = len(by_map)
    se = math.sqrt(k / (k - 1) * sum(v * v for v in by_map.values())) / sa
    # PROTOCOL.md names a 95% CI without the quantile; 1.96 is the conventional rounding, and the
    # exact normal quantile is kept beside it so a reader can see the two differ only after 7 decimals.
    lo, hi = r - 1.96 * se, r + 1.96 * se
    exact = [r - 1.959963984540054 * se, r + 1.959963984540054 * se]
    if MARGIN[0] <= lo and hi <= MARGIN[1]:
        decision = "equivalent"
    elif hi < MARGIN[0] or lo > MARGIN[1]:
        decision = "not equivalent"
    else:
        decision = "inconclusive"
    exact_dec = "equivalent" if MARGIN[0] <= exact[0] and exact[1] <= MARGIN[1] else "not equivalent or inconclusive"
    return {"ratio": r, "se": se, "ci95": [lo, hi], "ci95_exact_quantile": exact, "decision_exact_quantile": exact_dec,
            "n_maps": k, "decision": decision}


def validate(rows, analysis, cohort):
    """Return a list of checks. Every check must be ok for the record to pass."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    want_ids = [p["id"] for p in cohort]
    meta = {p["id"]: p for p in cohort}
    add("row count = 300 problems x 2 ties x 3 algorithms", len(rows) == 1800, f"{len(rows)} rows")
    keys = [(r.get("id"), r.get("tie"), r.get("algo")) for r in rows]
    add("no duplicate (id, tie, algo)", len(set(keys)) == len(keys), f"{len(set(keys))} unique of {len(keys)}")
    expected_order = [(i, t, a) for i in want_ids for t in TIES for a in ALGOS]
    add("row order follows the cohort draw order", keys == expected_order,
        "first mismatch at " + str(next((n for n, (x, y) in enumerate(zip(keys, expected_order)) if x != y), None)))
    got_ids = list(dict.fromkeys(r.get("id") for r in rows))
    add("membership equals the redrawn seed-174002 cohort", set(got_ids) == set(want_ids) and len(got_ids) == 300,
        f"{len(set(got_ids) & set(want_ids))} of 300 match")
    meta_ok = all(r.get("id") in meta and r["map"] == meta[r["id"]]["map"] and r["bucket"] == meta[r["id"]]["bucket"]
                  and r["optimal"] == meta[r["id"]]["optimal"] for r in rows)
    add("map, bucket, optimal match the scenario file", meta_ok)
    ints_ok = all(isinstance(r.get(f), int) and r[f] >= 0 for r in rows
                  for f in ("expansions", "generations", "open_at_end", "expansions_below_cstar"))
    add("counters are non-negative integers", ints_ok)
    add("expansions_below_cstar <= expansions on every row",
        all(r["expansions_below_cstar"] <= r["expansions"] for r in rows))

    idx = {(r["id"], r["tie"], r["algo"]): r for r in rows}
    recomputed = {}
    for tie in TIES:
        pairs, mech_eq, cost_ok = [], 0, 0
        for i in want_ids:
            a, c = idx.get((i, tie, "astar")), idx.get((i, tie, "castar"))
            if a is None or c is None:
                continue
            pairs.append((meta[i]["map"], a["expansions"], c["expansions"]))
            mech_eq += a["expansions_below_cstar"] == c["expansions_below_cstar"]
            for algo in ALGOS:
                r = idx.get((i, tie, algo))
                if r is not None and abs(r["cost"] - meta[i]["optimal"]) <= COST_TOL * max(1.0, meta[i]["optimal"]):
                    cost_ok += 1
        if len(pairs) < 2:
            add(f"{tie}: enough pairs", False)
            continue
        rc = ratio_ci(pairs)
        rc.update({"n_problems": len(pairs), "mechanism_below_cstar_equal": mech_eq, "costs_optimal": cost_ok})
        recomputed[tie] = rc
        rep = analysis.get(tie, {})
        add(f"{tie}: ratio matches analysis.json to 1e-12", abs(rep.get("ratio", float("nan")) - rc["ratio"]) <= NUM_TOL,
            f"recomputed {rc['ratio']!r}, reported {rep.get('ratio')!r}")
        add(f"{tie}: clustered SE matches to 1e-12", abs(rep.get("se_cluster_map", float("nan")) - rc["se"]) <= NUM_TOL,
            f"recomputed {rc['se']!r}, reported {rep.get('se_cluster_map')!r}")
        ci = rep.get("ci95", [float("nan")] * 2)
        add(f"{tie}: CI (z = 1.96) matches to 1e-12", all(abs(x - y) <= NUM_TOL for x, y in zip(ci, rc["ci95"])),
            f"recomputed {rc['ci95']}, reported {ci}")
        add(f"{tie}: decision matches", rep.get("decision") == rc["decision"], f"{rc['decision']} vs {rep.get('decision')}")
        for f_rep, f_rc in (("n_problems", "n_problems"), ("n_maps", "n_maps"),
                            ("mechanism_below_cstar_equal", "mechanism_below_cstar_equal"), ("costs_optimal", "costs_optimal")):
            add(f"{tie}: {f_rep} matches", rep.get(f_rep) == rc[f_rc], f"{rc[f_rc]} vs {rep.get(f_rep)}")
        add(f"{tie}: every cost equals the scenario optimal (900 of 900)", cost_ok == 900, f"{cost_ok} of 900")
    return checks, recomputed


def load_rows(path):
    with open(path) as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def corruption_tests(rows, analysis, cohort, outside_id):
    tests = []

    def run(name, mutate):
        bad = copy.deepcopy(rows)
        mutate(bad)
        checks, _ = validate(bad, analysis, cohort)
        failed = [c["name"] for c in checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})

    def reorder(b):  # swap the 6-row blocks of the first two problems
        b[0:6], b[6:12] = b[6:12], b[0:6]

    def score_change(b):  # one CA* expansion count under smaller-g ties, +1
        next(r for r in b if r["algo"] == "castar" and r["tie"] == "low_g")["expansions"] += 1

    def membership(b):  # replace the last problem with a scenario problem outside the cohort
        for r in b[-6:]:
            r["id"] = outside_id

    def label_flip(b):  # swap the astar and castar labels on one problem with unequal expansions
        for k in range(0, len(b), 3):
            if b[k]["expansions"] != b[k + 1]["expansions"]:
                b[k]["algo"], b[k + 1]["algo"] = "castar", "astar"
                b[k], b[k + 1] = b[k + 1], b[k]
                return

    def tie_flip(b):  # relabel a high_g block as low_g
        for r in b[0:3]:
            r["tie"] = "low_g"

    def drop_row(b):
        del b[100]

    run("reorder: swap two problems", reorder)
    run("score change: one CA* expansion +1", score_change)
    run("membership change: one problem replaced", membership)
    run("label flip: astar and castar swapped on one problem", label_flip)
    run("label flip: tie rule relabelled on one problem", tie_flip)
    run("drop one row", drop_row)
    return tests


def main():
    run_dir = sys.argv[1] if len(sys.argv) > 1 else "results/extension-eval"
    name = sys.argv[2] if len(sys.argv) > 2 else "extension"
    rows_p, ana_p = os.path.join(PKG, run_dir, "rows.jsonl"), os.path.join(PKG, run_dir, "analysis.json")
    rows = load_rows(rows_p)
    with open(ana_p) as f:
        analysis = json.load(f)
    problems = scenario_problems()
    cohort, dev = expected_cohort(problems)
    checks, recomputed = validate(rows, analysis, cohort)

    add = lambda n, ok, d="": checks.append({"name": n, "ok": bool(ok), "detail": d})  # noqa: E731
    add("scenario set has 155,620 problems on 156 maps", len(problems) == 155620 and len({p["map"] for p in problems}) == 156,
        f"{len(problems)} problems, {len({p['map'] for p in problems})} maps")
    add("cohort disjoint from the development slice", not ({p["id"] for p in cohort} & dev))
    with open(os.path.join(PKG, "results/freeze.json")) as f:
        seal = json.load(f)["files"]
    broken = [p for p, h in seal.items() if sha256(os.path.join(PKG, p)) != h]
    add("sealed files unchanged (results/freeze.json)", not broken, ", ".join(broken) or f"{len(seal)} files match")

    cohort_ids = {p["id"] for p in cohort}
    outside = next(p["id"] for p in problems if p["id"] not in cohort_ids and p["id"] not in dev)
    tests = corruption_tests(rows, analysis, cohort, outside)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    rec = {
        "validator": "validate/validate_extension.py",
        "inputs": {os.path.relpath(p, PKG): sha256(p) for p in (rows_p, ana_p)},
        "passed": passed,
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": recomputed.get("low_g", {}).get("ratio"),
                       "primary_ci95": recomputed.get("low_g", {}).get("ci95"),
                       "by_tie": recomputed},
    }
    out = os.path.join(PKG, "results", f"{name}-validation.json")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"passed={passed} checks_failed={sum(not c['ok'] for c in checks)} "
          f"corruptions_rejected={sum(t['rejected'] for t in tests)}/{len(tests)} -> {os.path.relpath(out, PKG)}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
