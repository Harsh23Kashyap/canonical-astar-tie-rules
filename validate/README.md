# validate

`validate_extension.py [run_dir] [name]` checks a run without importing src/ or scripts/. It re-parses the 156 scenario files, redraws the evaluation cohort, recomputes both ratios and CIs from rows.jsonl, checks the seal, and runs 6 planted corruptions that must be rejected. It writes results/<name>-validation.json (default name `extension`, the recorded result); pass a new name for a fresh check. Its data path is `../../cache/datasets/movingai-dao` relative to the package, or `MOVINGAI_DAO_DIR` when set.
