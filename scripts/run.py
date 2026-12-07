"""Run A*, CA* and JPS on a problem set and write one JSONL row per problem and algorithm.

Usage: run.py --cohort dev|eval --size N --ties high_g[,low_g] --out results/<dir>
The eval cohort needs an intact seal; no output file is ever overwritten.
"""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
# The toolkit sits two levels above the package; PRT_TOOLKIT overrides it on another machine.
sys.path.insert(0, os.environ.get("PRT_TOOLKIT") or os.path.normpath(os.path.join(PKG, "..", "..", "toolkit")))

import cohort  # noqa: E402
import gridsearch as gs  # noqa: E402
from prt import integrity  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cohort", choices=["dev", "eval"], required=True)
    ap.add_argument("--size", type=int, default=cohort.DEV_SIZE)
    ap.add_argument("--ties", default="high_g")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pkg", default=PKG)
    a = ap.parse_args(argv)
    if a.cohort == "eval":
        if not os.path.exists(os.path.join(a.pkg, "results/freeze.json")):
            sys.exit("refusing: no seal at results/freeze.json")
        changed = integrity.check_seal(a.pkg)
        if changed:
            sys.exit(f"refusing: seal broken: {changed}")
    out_dir = os.path.join(a.pkg, a.out)
    problems = cohort.all_problems()
    chosen = cohort.dev_slice(problems) if a.cohort == "dev" else cohort.eval_cohort(problems, a.size)
    ties = a.ties.split(",")
    rows = integrity.open_new(os.path.join(out_dir, "rows.jsonl"))
    progress = os.path.join(out_dir, "progress.jsonl")
    grids = {}
    started = time.time()
    for n, p in enumerate(chosen):
        if p["map"] not in grids:
            grids[p["map"]] = gs.load_map(os.path.join(cohort.DATA, "maps", p["map"]))
        for tie in ties:
            for algo in ("astar", "castar", "jps"):
                s = gs.solve(grids[p["map"]], p, algo, tie)
                rows.write(json.dumps({"id": p["id"], "map": p["map"], "bucket": p["bucket"], "optimal": p["optimal"],
                                       "algo": algo, "tie": tie, **s}) + "\n")
        if n % 25 == 0:
            rows.flush()
            integrity.append_progress(progress, {"done": n + 1, "of": len(chosen), "seconds": round(time.time() - started, 1)})
    rows.close()
    integrity.append_progress(progress, {"done": len(chosen), "of": len(chosen), "seconds": round(time.time() - started, 1)})
    return 0


if __name__ == "__main__":
    sys.exit(main())
