import heapq
import json
import math
import os
import random
import subprocess
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import cohort  # noqa: E402
import gridsearch as gs  # noqa: E402
from analyze import decide, ratio_with_cluster_ci  # noqa: E402

HAVE_DATA = os.path.isdir(os.path.join(cohort.DATA, "scen"))


def dijkstra(grid, sx, sy, gx, gy):
    start, goal = grid.idx(sx, sy), grid.idx(gx, gy)
    dist = {start: 0.0}
    heap = [(0.0, start)]
    while heap:
        d, i = heapq.heappop(heap)
        if i == goal:
            return d
        if d > dist[i]:
            continue
        for dx, dy in gs.DIRS:
            if grid.legal(i, dx, dy):
                j = i + dy * grid.W + dx
                nd = d + (gs.SQRT2 if dx and dy else 1.0)
                if nd < dist.get(j, math.inf) - 1e-12:
                    dist[j] = nd
                    heapq.heappush(heap, (nd, j))
    return math.inf


def random_grid(rng, w, h, density):
    return gs.Grid(["".join("@" if rng.random() < density else "." for _ in range(w)) for _ in range(h)])


@pytest.mark.parametrize("seed", range(40))
@pytest.mark.parametrize("tie", ["high_g", "low_g"])
def test_all_algorithms_optimal_on_random_grids(seed, tie):
    rng = random.Random(seed)
    grid = random_grid(rng, 24, 18, rng.choice([0.1, 0.25, 0.35]))
    free = [(x, y) for y in range(grid.h) for x in range(grid.w) if grid.free[grid.idx(x, y)]]
    for _ in range(5):
        (sx, sy), (gx, gy) = rng.sample(free, 2)
        ref = dijkstra(grid, sx, sy, gx, gy)
        p = {"sx": sx, "sy": sy, "gx": gx, "gy": gy}
        for algo in ("astar", "castar", "jps"):
            got = gs.solve(grid, p, algo, tie)["cost"]
            assert (got == ref == math.inf) or abs(got - ref) < 1e-9, (algo, got, ref)


def test_no_corner_cutting():
    grid = gs.Grid([".@", ".."])
    i = grid.idx(0, 0)
    assert not grid.legal(i, 1, 1)
    assert gs.solve(grid, {"sx": 0, "sy": 0, "gx": 1, "gy": 1}, "castar")["cost"] == 2.0


def test_canonical_rules():
    grid = gs.Grid(["...", "...", "..."])
    i = grid.idx(1, 1)
    assert gs.canonical_dirs(grid, i, (1, 1)) == [(1, 1), (1, 0), (0, 1)]
    assert gs.canonical_dirs(grid, i, (1, 0)) == [(1, 0)]
    walled = gs.Grid(["@..", "...", "..."])
    assert set(gs.canonical_dirs(walled, walled.idx(1, 1), (1, 0))) == {(1, 0), (0, -1), (1, -1)}


@pytest.mark.skipif(not HAVE_DATA, reason="Dragon Age: Origins data not in cache")
def test_real_scenarios_match_published_optimal():
    grid = gs.load_map(os.path.join(cohort.DATA, "maps", "arena2.map"))
    probs = gs.load_scen(os.path.join(cohort.DATA, "scen", "arena2.map.scen"))
    for p in random.Random(3).sample(probs, 15):
        for algo in ("astar", "castar", "jps"):
            assert abs(gs.solve(grid, p, algo)["cost"] - p["optimal"]) <= 1e-4


@pytest.mark.skipif(not HAVE_DATA, reason="Dragon Age: Origins data not in cache")
def test_dev_and_eval_disjoint():
    probs = cohort.all_problems()
    assert len(probs) == 155620
    dev = {p["id"] for p in cohort.dev_slice(probs)}
    ev = {p["id"] for p in cohort.eval_cohort(probs, 300)}
    assert len(dev) == 300 and len(ev) == 300 and not dev & ev


def test_runner_refuses_eval_without_seal(tmp_path):
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts/run.py"), "--cohort", "eval", "--size", "1",
                        "--out", "results/x", "--pkg", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode != 0 and "no seal" in r.stderr


def test_runner_refuses_broken_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("a")
    (tmp_path / "results/freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts/run.py"), "--cohort", "eval", "--size", "1",
                        "--out", "results/x", "--pkg", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode != 0 and "seal broken" in r.stderr


@pytest.mark.skipif(not HAVE_DATA, reason="Dragon Age: Origins data not in cache")
def test_runner_refuses_overwrite(tmp_path):
    out = tmp_path / "results/x"
    out.mkdir(parents=True)
    (out / "rows.jsonl").write_text("existing\n")
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts/run.py"), "--cohort", "dev",
                        "--out", "results/x", "--pkg", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode != 0 and "FileExistsError" in r.stderr
    assert (out / "rows.jsonl").read_text() == "existing\n"


def test_equivalence_decision():
    assert decide([0.99, 1.01]) == "equivalent"
    assert decide([1.04, 1.06]) == "not equivalent"
    assert decide([1.0, 1.05]) == "inconclusive"
    res = ratio_with_cluster_ci([("m1", 100, 101), ("m2", 200, 199), ("m3", 50, 50)])
    assert abs(res["ratio"] - 350 / 350) < 1e-12 and res["n_maps"] == 3
