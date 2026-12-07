# src

- `gridsearch.py`: A*, Canonical A* and Jump Point Search on 8-connected grids, no corner cutting, with expansion, generation and below-C* counters. The counting rules are stated in its docstring.
- `cohort.py`: loads every Dragon Age: Origins scenario and draws the development slice (seed 174001) and the evaluation cohort (seed 174002), which are disjoint. `DATA` is `../../cache/datasets/movingai-dao` relative to the package, or `MOVINGAI_DAO_DIR` when set.

Both files are sealed in results/freeze.json; editing them breaks the seal.
