# Amendment 1: machine paths replaced by package-relative paths

Date: 2026-12-02, after the sealed extension run (08:19 local time), the validation and the clean rerun.

## Why

Four sealed code files (src/cohort.py, scripts/run.py, scripts/launch.py, scripts/analyze.py) and the validator (validate/validate_extension.py, not sealed) held absolute paths to the shared data cache and the toolkit on this laptop. On any other machine the tests, the validator and the runner would fail to find the data or the toolkit.

## What changed

- src/cohort.py and validate/validate_extension.py: the Dragon Age: Origins data folder is `../../cache/datasets/movingai-dao` relative to the package folder; the environment variable MOVINGAI_DAO_DIR overrides it.
- scripts/run.py, scripts/launch.py, scripts/analyze.py: the toolkit folder is `../../toolkit` relative to the package folder; the environment variable PRT_TOOLKIT overrides it.
- scripts/launch.py: it still replaces the environment with PATH=/usr/bin:/bin and PYTHONHASHSEED=0, and now passes MOVINGAI_DAO_DIR and PRT_TOOLKIT through when they are set.
- Not changed: PROTOCOL.md, the question, hypothesis, data, cohort rule, seeds, methods, control, primary endpoint, analysis plan, margins, tolerances, src/gridsearch.py, tests, and every result file. The extension and the rerun are not run again; their rows were produced by the code as first sealed.

## Checks

- The first seal is kept byte for byte in results/freeze-superseded-1.json; the new seal is results/freeze.json and also covers this file.
- The copies of the five files as they were before this amendment are kept in the private folder; a line diff shows only the path lines changed (plus the two lines in launch.py that pass the variables through).
- After the change: the 88 tests ran, and the validator ran again into results/amendment-1-validation.json with its own corruption tests (results in HANDOFF.md). The first validation record, results/extension-validation.json, is unchanged.
