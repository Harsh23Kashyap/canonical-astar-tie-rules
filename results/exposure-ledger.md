# Exposure ledger

Every look at problem data before and after the seal.

| Date | Set | Problems | What was seen | Purpose |
|---|---|---|---|---|
| 2026-12-02 | ad hoc smoke test (seed 1, 4 problems on each of arena2, brc202d, den520d, lak303d, orz100d) | 20 | costs, expansions, generations of A*, CA*, JPS | implementation check; not part of any reported result |
| 2026-12-02 | tests: 15 arena2 problems (seed 3) | 15 | costs only | unit test |
| 2026-12-02 | development slice (seed 174001) | 300 | all counts, both tie rules, counts below C*, ratio standard errors | baseline fidelity and discriminating-power check |
| not yet | evaluation cohort (seed 174002, excludes the development slice) | 300 | nothing | sealed extension, unrun |

The 35 smoke and test problems were not excluded from the evaluation cohort by rule; any overlap with it is at most 35 of 155,620 problems and only costs and counts of the default algorithms were seen.
