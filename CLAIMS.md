# Claims

Every sentence and number meant for the site or the email, with its evidence. The ids match claims.json.

- C1 (actual local execution, separately implemented local validation, clean rerun): With ties broken toward smaller g, Canonical A* expanded 1.0025 times as many states as A* on 300 Dragon Age: Origins problems from 99 maps (map-clustered 95% CI 1.0008 to 1.0043), inside the pre-registered equivalence margin of 0.97 to 1.03. Evidence: results/extension-eval/analysis.json#/low_g; results/extension-validation.json#/recomputed.
- C2 (actual local execution, separately implemented local validation, clean rerun): With ties broken toward larger g, the rule used in the paper, the ratio was 1.0038 (95% CI 1.0017 to 1.0059) on the same 300 problems, also equivalent; the paper's Table 1 gives 1.0005. Evidence: results/extension-eval/analysis.json#/high_g; BASELINE_FIDELITY.md.
- C3 (actual local execution, separately implemented local validation): On 300 of 300 problems under each tie rule, A* and Canonical A* expanded the same number of states with f below the optimal cost. Evidence: results/extension-eval/analysis.json#/low_g/mechanism_below_cstar_equal; results/extension-eval/analysis.json#/high_g/mechanism_below_cstar_equal.
- C4 (actual local execution): Every solved path cost matched the benchmark's optimal length, 900 of 900 per tie rule across 3 algorithms. Evidence: results/extension-eval/analysis.json#/low_g/costs_optimal.
- C5 (separately implemented local validation): An independent validator passed 28 of 28 checks and rejected 6 of 6 planted corruptions. Evidence: results/extension-validation.json#/checks; results/extension-validation.json#/corruption_tests.
- C6 (clean rerun): A clean rerun reproduced the raw rows byte for byte, with 0 differences. Evidence: results/rerun.json#/rows_byte_identical.
- C7 (actual local execution): Our Jump Point Search did not match the paper: JPS/A* expansions were 0.0331 against the paper's 0.0171 on a 300-problem development slice, so JPS is left out of every claim. Evidence: BASELINE_FIDELITY.md; results/baseline-dev/summary.json.
- C8 (unrun): Generation ratios, open-list sizes and a full 155,620-problem run were not done. Evidence: PROTOCOL.md.
