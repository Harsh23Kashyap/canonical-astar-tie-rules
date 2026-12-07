# Canonical A* and A* under two tie rules

A small study of one result in "Canonical Orderings on Grids" (N. R. Sturtevant and S. Rabin, IJCAI 2016, https://ijcai.org/proceedings/2016/0103.pdf). Table 1 of the paper reports that Canonical A* (CA*) expands about as many states as A* on Dragon Age: Origins maps, with ties broken toward larger g. This package asks whether that parity holds with ties broken toward smaller g, and whether it comes from both searches expanding the same states below the optimal cost C*.

## Finding

- With ties toward smaller g, CA* expanded 1.0025 times as many states as A* on 300 evaluation problems from 99 of 156 maps (map-clustered 95% CI 1.0008 to 1.0043). The CI is inside the pre-registered margin of 0.97 to 1.03, so the sealed decision is equivalent.
- Control: A* on the same problem, heuristic, tie rule and counters; the ratio is CA* over A*. Under the paper's rule (ties toward larger g) the ratio was 1.0038 (CI 1.0017 to 1.0059) on the same 300 problems. Table 1 gives 1.0005.
- On 300 of 300 problems under each rule, A* and CA* expanded the same number of states with f below C*. Every solved cost matched the benchmark optimal: 900 of 900 rows per rule (3 algorithms x 300 problems).
- Main limit: our Jump Point Search (JPS) does not match the paper (JPS/A* expansions 0.0331 against 0.0171 on a 300-problem development slice), so JPS is left out of every claim. Both CIs exclude 1, so CA* expands slightly more than A* here (0.25% and 0.38%), which the study reads as parity because it is inside the margin.

More detail is in FINDINGS.md, CLAIMS.md and PROTOCOL.md.

## What was done

- Reproduced: a fresh Python implementation of A*, CA* and JPS (not HOG2), weight 1, octile heuristic, no corner cutting. On a 300-problem development slice, CA*/A* expansions were 1.0027 (paper 1.0005) and generations 0.1374 (paper 0.1337), inside the pre-stated tolerances (BASELINE_FIDELITY.md).
- Extended and measured: the smaller-g tie rule and the below-C* expansion count, run once on a sealed 300-problem evaluation cohort (seed 174002).
- Application: the website lets a reader pick one of the 300 evaluation problems and see A* and CA* expansions and below-C* counts under both tie rules, set against the cohort ratio, and export that case as JSON with provenance.

## Install and run

Data: Moving AI Dragon Age: Origins maps and scenarios (dao-map.zip, dao-scen.zip, sha256 in FEASIBILITY.md). The code reads them from `../../cache/datasets/movingai-dao` relative to the package folder, or from `MOVINGAI_DAO_DIR` when set; see `environment/README.md`.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests                      # 88 tests
environment/.venv/bin/python -B validate/validate_extension.py results/extension-eval check   # independent validator
environment/.venv/bin/python -B scripts/run.py --cohort eval --size 300 --ties high_g,low_g --out results/rerun-check   # rerun; compare rows.jsonl sha256 with results/extension-eval
```

The validator's second argument names its output file (`results/<name>-validation.json`); use a new name so the recorded result stays as it is. The runner refuses to overwrite an existing output.

Site:

```
cd website
npm ci
npm run build        # writes website/dist/
npm run check        # compares dist/data.json with claims.json and results/
npm run preview      # serves on 127.0.0.1
```

## Evidence labels

- actual local execution: baseline, sealed extension run (results/extension-eval).
- locally frozen: PROTOCOL.md and 10 code and lock files, sealed before the evaluation run (results/freeze-superseded-1.json); resealed in results/freeze.json after Amendment 1, which changed only the data and toolkit paths.
- separately implemented local validation: validate/validate_extension.py, 28 of 28 checks, 6 of 6 planted corruptions rejected.
- clean rerun: results/rerun-eval, rows byte-identical to the first run.
- locally QA checked: the website (qa/qa-report.json).
- unrun: generation ratios and open-list sizes under both rules, a full 155,620-problem run, a read of HOG2's JPS counters, and a novelty search.
- awaiting deployment: the website.

## Limits

300 of 155,620 problems on 99 of 156 maps, one map set, weight 1, no corner cutting, our own counters. The paper does not state its corner-cutting rule or its generation definition. Absolute means are not compared with Table 1.

## Licenses and credits

Our code: MIT (LICENSE). Data: Moving AI benchmark, Open Data Commons Attribution 1.0. The paper is cited, not redistributed. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written by Harsh Kashyap with AI assistance. Not affiliated with or endorsed by the paper's authors, DigiPen Institute of Technology or Moving AI.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
