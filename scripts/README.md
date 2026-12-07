# scripts

- `run.py --cohort dev|eval --size N --ties high_g[,low_g] --out results/<dir>`: runs the three searches and writes rows.jsonl. It refuses to overwrite output, and the eval cohort needs an intact seal.
- `launch.py`: runs run.py once under a gzip receipt kept next to its output.
- `analyze.py results/<dir>`: primary ratio, map-clustered CI, decision and mechanism check, written once to analysis.json.
- `summarize.py`: means, ratios and baseline tolerance checks for a rows.jsonl.
- `power.py`: standard error and cohort size from the development slice.

All five are sealed in results/freeze.json.
