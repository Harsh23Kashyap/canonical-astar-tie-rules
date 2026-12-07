"""Problem sets drawn from all Dragon Age: Origins scenarios. The development slice and the evaluation cohort are disjoint."""
import os
import random

import gridsearch as gs

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The shared cache sits two levels above the package; MOVINGAI_DAO_DIR overrides it on another machine.
DATA = os.environ.get("MOVINGAI_DAO_DIR") or os.path.normpath(os.path.join(PKG, "..", "..", "cache", "datasets", "movingai-dao"))
DEV_SEED, DEV_SIZE = 174001, 300
EVAL_SEED = 174002


def all_problems(data=DATA):
    out = []
    for name in sorted(os.listdir(os.path.join(data, "scen"))):
        if name.endswith(".scen"):
            for k, p in enumerate(gs.load_scen(os.path.join(data, "scen", name))):
                p["id"] = f"{p['map']}#{k}"
                out.append(p)
    return out


def dev_slice(problems):
    return random.Random(DEV_SEED).sample(problems, DEV_SIZE)


def eval_cohort(problems, size):
    dev = {p["id"] for p in dev_slice(problems)}
    rest = [p for p in problems if p["id"] not in dev]
    return random.Random(EVAL_SEED).sample(rest, size)
