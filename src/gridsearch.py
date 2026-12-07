"""A*, Canonical A* (CA*) and Jump Point Search on 8-connected grids with no corner cutting.

Reimplemented from the rules in Sturtevant and Rabin, "Canonical Orderings on Grids", IJCAI 2016.
Counting rules (our reading, the paper does not define them exactly):
  expansion  = a state popped from open and closed
  generation = A*: every legal neighbour of an expanded state; CA*: every legal canonical successor;
               JPS: every cell stepped onto while jumping
"""
import heapq
import math

SQRT2 = math.sqrt(2.0)
PASSABLE = set(".GS")
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
EPS = 1e-9


class Grid:
    """Map padded by one blocked cell on every side; cells are flat indices y * W + x."""

    def __init__(self, rows):
        self.h, self.w = len(rows), len(rows[0])
        self.W = self.w + 2
        self.free = bytearray(self.W * (self.h + 2))
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in PASSABLE:
                    self.free[(y + 1) * self.W + x + 1] = 1

    def idx(self, x, y):
        return (y + 1) * self.W + x + 1

    def xy(self, i):
        return i % self.W - 1, i // self.W - 1

    def legal(self, i, dx, dy):
        W, f = self.W, self.free
        if not f[i + dy * W + dx]:
            return False
        if dx and dy:
            return bool(f[i + dx] and f[i + dy * W])
        return True


def load_map(path):
    with open(path) as fh:
        lines = fh.read().splitlines()
    k = lines.index("map")
    h = int(lines[1].split()[1])
    w = int(lines[2].split()[1])
    rows = [ln[:w] for ln in lines[k + 1:k + 1 + h]]
    return Grid(rows)


def load_scen(path):
    out = []
    with open(path) as fh:
        for ln in fh.read().splitlines()[1:]:
            p = ln.split("\t")
            if len(p) < 9:
                continue
            out.append({"bucket": int(p[0]), "map": p[1], "sx": int(p[4]), "sy": int(p[5]),
                        "gx": int(p[6]), "gy": int(p[7]), "optimal": float(p[8])})
    return out


def octile(ax, ay, bx, by):
    dx, dy = abs(ax - bx), abs(ay - by)
    return max(dx, dy) + (SQRT2 - 1.0) * min(dx, dy)


def canonical_dirs(grid, i, d):
    """Directions allowed after arriving at cell i by direction d (None for the start)."""
    if d is None:
        return DIRS
    dx, dy = d
    if dx and dy:
        return [(dx, dy), (dx, 0), (0, dy)]
    W, f = grid.W, grid.free
    out = [d]
    if dx:
        for p in (1, -1):
            if not f[i - dx + p * W] and f[i + p * W]:
                out += [(0, p), (dx, p)]
    else:
        for p in (1, -1):
            if not f[i + p - dy * W] and f[i + p]:
                out += [(p, 0), (p, dy)]
    return out


def _search(grid, sx, sy, gx, gy, successors, tie):
    start, goal = grid.idx(sx, sy), grid.idx(gx, gy)
    W = grid.W
    g = {start: 0.0}
    parent_dir = {start: None}
    closed = set()
    sign = -1.0 if tie == "high_g" else 1.0
    counter = 0
    heap = [(octile(sx, sy, gx, gy), 0.0, counter, start)]
    stats = {"expansions": 0, "generations": 0, "expanded_f": []}
    while heap:
        f, _, _, i = heapq.heappop(heap)
        if i in closed:
            continue
        closed.add(i)
        stats["expansions"] += 1
        stats["expanded_f"].append(f)
        if i == goal:
            stats["cost"] = g[i]
            stats["open_at_end"] = len({e[3] for e in heap if e[3] not in closed})
            return stats
        gi = g[i]
        for j, step_cost, d in successors(grid, i, parent_dir[i], goal, stats):
            if j in closed:
                continue
            ng = gi + step_cost
            if ng < g.get(j, math.inf) - EPS:
                g[j] = ng
                parent_dir[j] = d
                jx, jy = j % W - 1, j // W - 1
                counter += 1
                heapq.heappush(heap, (ng + octile(jx, jy, gx, gy), sign * ng, counter, j))
    stats["cost"] = math.inf
    stats["open_at_end"] = 0
    return stats


def _astar_succ(grid, i, d, goal, stats):
    W = grid.W
    for dx, dy in DIRS:
        if grid.legal(i, dx, dy):
            stats["generations"] += 1
            yield i + dy * W + dx, (SQRT2 if dx and dy else 1.0), (dx, dy)


def _castar_succ(grid, i, d, goal, stats):
    W = grid.W
    for dx, dy in canonical_dirs(grid, i, d):
        if grid.legal(i, dx, dy):
            stats["generations"] += 1
            yield i + dy * W + dx, (SQRT2 if dx and dy else 1.0), (dx, dy)


def _jump_cardinal(grid, i, dx, dy, goal, stats):
    """Step from i in a cardinal direction; return (cell, steps) of the jump point or None."""
    W, f = grid.W, grid.free
    off = dy * W + dx
    steps = 0
    while True:
        if not f[i + off]:
            return None
        i += off
        steps += 1
        stats["generations"] += 1
        if i == goal:
            return i, steps
        if dx:
            for p in (1, -1):
                if not f[i - dx + p * W] and f[i + p * W]:
                    return i, steps
        else:
            for p in (1, -1):
                if not f[i + p - dy * W] and f[i + p]:
                    return i, steps


def _jps_succ(grid, i, d, goal, stats):
    W = grid.W
    for dx, dy in canonical_dirs(grid, i, d):
        if not (dx and dy):
            hit = _jump_cardinal(grid, i, dx, dy, goal, stats)
            if hit:
                yield hit[0], float(hit[1]), (dx, dy)
            continue
        j, steps = i, 0
        while grid.legal(j, dx, dy):
            j += dy * W + dx
            steps += 1
            stats["generations"] += 1
            if j == goal or _jump_cardinal(grid, j, dx, 0, goal, stats) or _jump_cardinal(grid, j, 0, dy, goal, stats):
                yield j, steps * SQRT2, (dx, dy)
                break


ALGORITHMS = {"astar": _astar_succ, "castar": _castar_succ, "jps": _jps_succ}


def solve(grid, problem, algo, tie="high_g"):
    stats = _search(grid, problem["sx"], problem["sy"], problem["gx"], problem["gy"], ALGORITHMS[algo], tie)
    cstar = stats["cost"]
    fs = stats.pop("expanded_f")
    stats["expansions_below_cstar"] = sum(1 for v in fs if v < cstar - 1e-6)
    return stats
