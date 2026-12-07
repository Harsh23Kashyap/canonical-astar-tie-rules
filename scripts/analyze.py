"""Primary endpoint and mechanism check for the sealed extension. Writes results/<dir>/analysis.json once.

Usage: analyze.py results/<dir>
"""
import json
import math
import os
import sys
from collections import defaultdict

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The toolkit sits two levels above the package; PRT_TOOLKIT overrides it on another machine.
sys.path.insert(0, os.environ.get("PRT_TOOLKIT") or os.path.normpath(os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

MARGIN = (0.97, 1.03)


def ratio_with_cluster_ci(pairs):
    """pairs: list of (map, astar_expansions, castar_expansions). Ratio of means with a map-clustered delta-method 95% CI."""
    sa = sum(p[1] for p in pairs)
    sc = sum(p[2] for p in pairs)
    R = sc / sa
    by_map = defaultdict(float)
    for m, a, c in pairs:
        by_map[m] += c - R * a
    k = len(by_map)
    se = math.sqrt(sum(v * v for v in by_map.values()) * k / (k - 1)) / sa
    return {"ratio": R, "se_cluster_map": se, "ci95": [R - 1.96 * se, R + 1.96 * se], "n_problems": len(pairs), "n_maps": k}


def decide(ci):
    if MARGIN[0] <= ci[0] and ci[1] <= MARGIN[1]:
        return "equivalent"
    if ci[1] < MARGIN[0] or ci[0] > MARGIN[1]:
        return "not equivalent"
    return "inconclusive"


def analyze(rows):
    out = {}
    for tie in ("high_g", "low_g"):
        e = defaultdict(dict)
        for r in rows:
            if r["tie"] == tie and r["algo"] in ("astar", "castar"):
                e[r["id"]][r["algo"]] = r
        pairs = [(v["astar"]["map"], v["astar"]["expansions"], v["castar"]["expansions"]) for v in e.values()]
        res = ratio_with_cluster_ci(pairs)
        res["decision"] = decide(res["ci95"])
        res["mechanism_below_cstar_equal"] = sum(
            1 for v in e.values() if v["astar"]["expansions_below_cstar"] == v["castar"]["expansions_below_cstar"])
        res["costs_optimal"] = sum(1 for r in rows if r["tie"] == tie and abs(r["cost"] - r["optimal"]) <= 1e-4)
        out[tie] = res
    return out


if __name__ == "__main__":
    d = os.path.join(PKG, sys.argv[1])
    rows = [json.loads(ln) for ln in open(os.path.join(d, "rows.jsonl"))]
    res = analyze(rows)
    with integrity.open_new(os.path.join(d, "analysis.json")) as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))
