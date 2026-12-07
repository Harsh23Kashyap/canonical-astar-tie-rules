# Baseline fidelity

Written 2026-12-02 before the baseline ran. The authors release no outputs, logs or per-problem counts, so this is the smallest run that can show the reported ordering, on the development slice only (300 problems drawn uniformly at random, seed 174001, from all 155,620 Dragon Age: Origins scenario problems on 156 maps; the count was first written as 155,775, a line count that included the 155 extra header lines, and corrected after the run without changing the sample). Evidence label once run: actual local execution.

## Reported

Sturtevant and Rabin, IJCAI 2016, Table 1 (page 6), weight 1, Dragon Age: Origins maps, averages per problem:

| Algorithm | Expansions | Generations |
|---|---|---|
| A* | 13,295 | 99,483 |
| CA* | 13,302 | 13,301 |
| JPS | 228 | 59,325 |

Ratios derived from those numbers: CA*/A* expansions 1.0005; CA*/A* generations 0.1337; JPS/A* expansions 0.0171; JPS/A* generations 0.5963. Path quality 1.00 for all three.

## Ours

- Fresh Python reimplementation (`src/gridsearch.py`), not HOG2. Octile heuristic, ties toward larger g, closed list on cells, no reopening.
- No corner cutting (a diagonal needs both cardinal neighbours free). The paper does not state the rule; the Moving AI optimal lengths assume it, so every solved cost is checked against the scenario's optimal length.
- Generation counts follow our reading (see the module docstring): A* counts every legal neighbour of an expanded state, including closed ones; CA* counts every legal canonical successor; JPS counts every cell stepped onto while jumping. HOG2's exact counters were not read.
- 300 of 155,620 problems, so absolute means carry sampling error; which problems Table 1 averaged is not stated (all assumed).

## Tolerance

Stated before running. The baseline passes if all of these hold on the 300-problem slice:

1. Every one of the 900 solved costs equals the scenario optimal length within 1e-4.
2. Ordering of mean expansions: JPS < A* and JPS < CA*; ordering of mean generations: CA* < JPS < A*.
3. Ratio of means CA*/A* expansions within [0.97, 1.03].
4. Ratio of means CA*/A* generations within 0.1337 x [0.75, 1.25], that is [0.100, 0.167].
5. Ratio of means JPS/A* expansions within 0.0171 x [0.5, 2.0], that is [0.0086, 0.0342].
6. Ratio of means JPS/A* generations within 0.5963 x [0.6, 1.4], that is [0.358, 0.835]. Wider than item 4 because the JPS generation counter is the least defined.

Absolute means are reported but not graded, because a 300-problem uniform sample of long-tailed costs can miss the full-set mean by tens of percent.

## Verdict

Run 2026-12-02, `results/baseline-dev/` (rows.jsonl, progress.jsonl, receipt.json.gz, summary.json), 47.4 s wall clock under `prt heavy`. Evidence label: actual local execution, development slice only.

Within tolerance: all six checks pass.

| Measure (300 problems, ties toward larger g) | Paper | Ours | Tolerance | Pass |
|---|---|---|---|---|
| Costs equal to scenario optimal | 1.00 quality | 900 of 900 | all | yes |
| Mean expansions A* / CA* / JPS | 13,295 / 13,302 / 228 | 13,919 / 13,957 / 460 | not graded | |
| Mean generations A* / CA* / JPS | 99,483 / 13,301 / 59,325 | 104,306 / 14,331 / 42,394 | not graded | |
| CA*/A* expansions | 1.0005 | 1.0027 | [0.97, 1.03] | yes |
| CA*/A* generations | 0.1337 | 0.1374 | [0.100, 0.167] | yes |
| JPS/A* expansions | 0.0171 | 0.0331 | [0.0086, 0.0342] | yes, near the upper edge |
| JPS/A* generations | 0.5963 | 0.4064 | [0.358, 0.835] | yes, 32% below the paper |

The reported ordering holds: CA* expands about as many states as A* and generates about 7.3x fewer; JPS expands the fewest. The two JPS ratios are the furthest from the paper. Our JPS expands about twice as many states relative to A* as the paper's and counts about a third fewer generations. Both point to a different JPS counting or jump-point rule in HOG2 (for example whether a diagonal step that finds a cardinal jump point is itself expanded), which we did not read. The JPS rows are therefore a weaker match than the CA* rows, and the extension uses only A* and CA*.
