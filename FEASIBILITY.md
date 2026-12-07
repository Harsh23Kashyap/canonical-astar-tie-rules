# Feasibility

Checked 2026-12-02 on this laptop (macOS, Apple silicon).

## Tools
- uv 0.11.31 (Homebrew), Python 3.11.15 managed by uv.
- numpy 2.2.6, scipy 1.15.3, pytest 8.4.2, pinned in `environment/pyproject.toml` and locked in `environment/uv.lock`.
- No compiler, no GPU, no Docker. HOG2 is not built or run.

## Install commands used
```
cd environment
uv lock
uv sync
```

## Inputs, pinned
| File | Source | Bytes | sha256 |
|---|---|---|---|
| dao-map.zip | https://movingai.com/benchmarks/dao/dao-map.zip | 807,804 | 229393af31caaec732e5f4fd923940845ab056e94dadfb96b8afc24da472d3af |
| dao-scen.zip | https://movingai.com/benchmarks/dao/dao-scen.zip | 1,955,464 | 7a0072450ff4c04fd4cf2c5e4651b11bfa4078582ecdcee95784e5196abf69ef |

Both live in the shared cache at `cache/datasets/movingai-dao/` and are unzipped there into `maps/` (156 maps) and `scen/` (156 files, 155,620 problems). License: Open Data Commons Attribution 1.0.

## Preflight
- `environment/.venv/bin/python -m pytest -q tests`: 88 passed in 1.28 s. Covers optimal cost against a reference Dijkstra on 200 random-grid problems (40 grids x 5) per tie rule for all three algorithms, 15 real arena2 problems against published optimal lengths, dev and eval disjointness, and the runner's seal and overwrite refusals.
- Development-slice baseline: 300 problems x 3 algorithms x 2 tie rules in 47.4 s.

## Fit
The sealed extension is 300 problems x 2 algorithms needed (the runner also runs JPS) x 2 tie rules, about 1 minute of CPU. Disk use is under 10 MB in the package plus about 30 MB of unzipped data in the cache.
