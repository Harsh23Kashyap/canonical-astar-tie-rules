"""Discriminating-power check on the development slice: delta-method standard error of the CA*/A* ratio of mean
expansions, the cohort size that gives a 95% half-width at or below 0.01, and the cluster design effect by map."""
import json
import math
import sys
from collections import defaultdict

import numpy as np

rows = [json.loads(ln) for ln in open(sys.argv[1])]
out = {}
for tie in ("high_g", "low_g"):
    e = defaultdict(dict)
    for r in rows:
        if r["tie"] == tie and r["algo"] in ("astar", "castar"):
            e[r["id"]][r["algo"]] = r["expansions"]
            e[r["id"]]["map"] = r["map"]
    a = np.array([v["astar"] for v in e.values()], float)
    c = np.array([v["castar"] for v in e.values()], float)
    n = len(a)
    R = c.sum() / a.sum()
    resid = c - R * a
    se = math.sqrt(resid.var(ddof=1) / n) / a.mean()
    by_map = defaultdict(float)
    for v, rr in zip(e.values(), resid):
        by_map[v["map"]] += rr
    se_cl = math.sqrt(sum(s * s for s in by_map.values()) * len(by_map) / (len(by_map) - 1)) / a.sum()
    deff = (se_cl / se) ** 2
    n_needed = math.ceil(n * (1.96 * max(se, se_cl) / 0.01) ** 2)
    out[tie] = {"n": n, "ratio": R, "se": se, "se_cluster_map": se_cl, "design_effect": deff,
                "half_width_95": 1.96 * max(se, se_cl), "n_for_half_width_0.01": n_needed}
print(json.dumps(out, indent=1))
