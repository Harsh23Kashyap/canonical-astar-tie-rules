# Protocol: does CA* expansion parity with A* depend on the tie rule?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal` (results/freeze.json). The development slice (300 problems, seed 174001) was used before the seal for the baseline and the power check; the evaluation cohort has not been run.

## Question

Sturtevant and Rabin (IJCAI 2016, Table 1) report that Canonical A* expands about as many states as A* on Dragon Age: Origins maps, with ties broken toward larger g. Does that parity hold when ties are broken toward smaller g, and is it explained by both searches expanding the same states with f below the optimal cost C*?

## Hypothesis

The canonical ordering keeps an optimal path to every state, so A* and CA* expand the same set of states with f < C* and can differ only on the f = C* plateau. Predictions: (1) mechanism check: on every evaluation problem, under both tie rules, the number of expanded states with f < C* - 1e-6 is equal for A* and CA*; (2) primary: the CA*/A* ratio of mean expansions under smaller-g ties is equivalent to 1 within [0.97, 1.03].

## Data

Moving AI Dragon Age: Origins benchmark, 156 maps and 155,620 scenario problems (dao-map.zip sha256 229393af..., dao-scen.zip sha256 7a007245..., full hashes in FEASIBILITY.md), ODC-By 1.0. All buckets, weight 1, no corner cutting.

## Evaluation cohort

300 problems drawn uniformly at random with seed 174002 from the 155,320 problems not in the development slice (`src/cohort.py`, `eval_cohort(problems, 300)`). Size rule: the precision floor needs a 95% half-width of at most 0.01 on the ratio (the development slice gives at most 8 problems for that, map-clustered); the binding floor is the mechanism check: to see at least one violation with probability 0.95 if violations occur on 1% or more of problems needs n with 0.99^n <= 0.05, so n >= 299. 300 is the smallest cohort that clears both.

## Methods

`src/gridsearch.py`: A* and CA* (and JPS, recorded but not analysed) with octile heuristic, closed list, no reopening, flat padded grid, cost check against the scenario optimal. Two tie rules, applied through the heap key (f, -g) or (f, g), then insertion order. Run: `scripts/launch.py --cohort eval --size 300 --ties high_g,low_g --out results/extension-eval` under `prt heavy`, then `scripts/analyze.py results/extension-eval`.

## Control

A* on the same problem, same heuristic, same tie rule and same counters. It is the strongest equally informed control: the only difference is the canonical successor rule.

## Primary endpoint

CA*/A* ratio of mean expansions under smaller-g ties, with a map-clustered delta-method 95% CI. Target: CI inside [0.97, 1.03] (equivalent).

## Analysis plan

- Independent unit: the problem; problems cluster within maps, so the standard error sums residuals c_i - R a_i by map (156 possible clusters) with a k/(k-1) correction.
- Minimum detectable effect: a ratio of 1.03 or 0.97 (the margin). On the development slice the clustered SE was 0.00037 (smaller g) and 0.00080 (larger g) at n = 300, so a 0.03 departure is at least 37 SE away.
- Equivalence margin for a tie: [0.97, 1.03]. Decision in `scripts/analyze.py`: CI inside the margin is equivalent, CI entirely outside is not equivalent, anything else is inconclusive.
- Discordant-pair floor: for the mechanism check every problem counts; one problem with unequal counts below C* refutes prediction 1.
- Seeds: cohort seed 174002; the searches are deterministic.
- Inconclusive: a CI crossing 0.97 or 1.03, or any problem whose cost differs from the scenario optimal (then the run is invalid, see Failure handling).

## Secondary measures

- Same ratio and decision under larger-g ties.
- Difference between the two tie rules in the CA*/A* ratio.
- CA*/A* ratio of mean generations under both rules (paper 0.1337).
- Mean open-list size at the end of search for A* and CA* (paper 305 and 122).

## Costs

About 1 minute of one CPU core (development slice: 47.4 s for 300 problems x 3 algorithms x 2 tie rules). No paid service, no network during the run.

## Rerun tolerance

Searches are deterministic, so a clean rerun on the same cohort must reproduce every count exactly and the ratios to 1e-12. Any difference is a defect.

## Failure handling

The runner refuses to start if the seal is missing or broken and refuses to overwrite `rows.jsonl`, `analysis.json` or the receipt. A crash or a cost mismatch keeps its directory and logs; a fix goes into `AMENDMENT-<n>.md` and a new run directory. Cost mismatches against the scenario optimal invalidate the run rather than being dropped.

## Validation scope

Only the Dragon Age: Origins set, weight 1, no corner cutting, our counters. It says nothing about HOG2's counters, other map sets (mazes, rooms, random), weighted search, or JPS. Our JPS ratios already differ from the paper's by up to 2x, so JPS claims are excluded.

## Unrun

- The sealed extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/launch.py --cohort eval --size 300 --ties high_g,low_g --out results/extension-eval` then `environment/.venv/bin/python scripts/analyze.py results/extension-eval`.
- Novelty search for later work on CA* tie rules (quick depth).
- Reading HOG2's JPS counters to close the JPS gap.
- Full 155,620-problem averages for a direct comparison with Table 1's absolute means.
