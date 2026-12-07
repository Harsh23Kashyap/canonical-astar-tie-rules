"""Summarise a rows.jsonl: means, ratios of means, the baseline tolerance checks and per-problem tie-rule ratios."""
import json
import math
import sys
from collections import defaultdict

import numpy as np

TOL = {"castar_astar_exp": (0.97, 1.03), "castar_astar_gen": (0.100, 0.167),
       "jps_astar_exp": (0.0086, 0.0342), "jps_astar_gen": (0.358, 0.835)}


def load(path):
    with open(path) as fh:
        return [json.loads(ln) for ln in fh]


def summarize(rows, tie="high_g"):
    by = defaultdict(list)
    for r in rows:
        if r["tie"] == tie:
            by[r["algo"]].append(r)
    mean = {a: {k: float(np.mean([r[k] for r in rs])) for k in ("expansions", "generations", "open_at_end")} for a, rs in by.items()}
    ratios = {
        "castar_astar_exp": mean["castar"]["expansions"] / mean["astar"]["expansions"],
        "castar_astar_gen": mean["castar"]["generations"] / mean["astar"]["generations"],
        "jps_astar_exp": mean["jps"]["expansions"] / mean["astar"]["expansions"],
        "jps_astar_gen": mean["jps"]["generations"] / mean["astar"]["generations"],
    }
    cost_ok = all(abs(r["cost"] - r["optimal"]) <= 1e-4 for r in rows if r["tie"] == tie)
    order = (mean["jps"]["expansions"] < mean["astar"]["expansions"] and mean["jps"]["expansions"] < mean["castar"]["expansions"]
             and mean["castar"]["generations"] < mean["jps"]["generations"] < mean["astar"]["generations"])
    checks = {"costs_optimal": cost_ok, "ordering": order, **{k: TOL[k][0] <= v <= TOL[k][1] for k, v in ratios.items()}}
    return {"n_problems": len(by["astar"]), "means": mean, "ratios": ratios, "checks": checks, "pass": all(checks.values())}


def tie_log_ratios(rows, algo):
    """Per problem: log(expansions under low_g / expansions under high_g)."""
    e = defaultdict(dict)
    for r in rows:
        if r["algo"] == algo:
            e[r["id"]][r["tie"]] = r["expansions"]
    return np.array([math.log(v["low_g"] / v["high_g"]) for v in e.values() if "low_g" in v and "high_g" in v])


def paired_castar_astar(rows, tie):
    """Per problem: log(CA* expansions / A* expansions) under one tie rule."""
    e = defaultdict(dict)
    for r in rows:
        if r["tie"] == tie and r["algo"] in ("astar", "castar"):
            e[r["id"]][r["algo"]] = (r["expansions"], r["expansions_below_cstar"])
    lr = np.array([math.log(v["castar"][0] / v["astar"][0]) for v in e.values()])
    below_equal = sum(1 for v in e.values() if v["castar"][1] == v["astar"][1])
    return lr, below_equal, len(e)


if __name__ == "__main__":
    rows = load(sys.argv[1])
    out = {"baseline_high_g": summarize(rows, "high_g")}
    if any(r["tie"] == "low_g" for r in rows):
        out["low_g"] = summarize(rows, "low_g")
        for tie in ("high_g", "low_g"):
            lr, eq, n = paired_castar_astar(rows, tie)
            out[f"castar_vs_astar_{tie}"] = {"n": n, "mean_log_ratio": float(lr.mean()), "sd_log_ratio": float(lr.std(ddof=1)),
                                             "below_cstar_equal": eq}
        for algo in ("astar", "castar"):
            lr = tie_log_ratios(rows, algo)
            out[f"tie_effect_{algo}"] = {"mean_log_ratio": float(lr.mean()), "sd": float(lr.std(ddof=1))}
    print(json.dumps(out, indent=1))
