# tests

`environment/.venv/bin/python -m pytest -q tests` from the package folder: 88 tests. They check optimal costs against a reference Dijkstra on 200 random-grid problems per tie rule, 15 real arena2 problems against published optimal lengths, development and evaluation disjointness, and the runner's seal and overwrite refusals. The arena2 tests need the benchmark data at the path in src/cohort.py.
