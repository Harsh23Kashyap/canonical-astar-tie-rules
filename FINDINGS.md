# Findings: Canonical A* expansion parity with A* under two tie rules

Paper: Sturtevant and Rabin, "Canonical Orderings on Grids", IJCAI 2016, Table 1. Data: Moving AI Dragon Age: Origins benchmark (156 maps, 155,620 problems, ODC-By 1.0). Code: a fresh Python reimplementation of A*, Canonical A* (CA*) and JPS, not HOG2. Weight 1, octile heuristic, no corner cutting.

## Primary result

With ties broken toward smaller g, CA* expanded 1.0025 times as many states as A* (ratio of mean expansions, 300 of 300 evaluation problems on 99 of 156 maps, map-clustered 95% CI [1.0008, 1.0043]). The CI lies inside the pre-registered margin [0.97, 1.03], so the sealed decision is equivalent. Label: actual local execution, then separately implemented local validation and clean rerun.

## Control beside it

The control is A* on the same problem with the same heuristic, tie rule and counters; the ratio above is CA* over this control. Under the paper's rule (ties toward larger g) the ratio was 1.0038 (CI [1.0017, 1.0059], 300 problems, 99 maps), also equivalent. The paper's Table 1 gives 1.0005 for that rule.

## Mechanism check

On 300 of 300 problems under each tie rule, A* and CA* expanded the same number of states with f below C* minus 1e-6. So the small excess for CA* comes only from states at or above C* minus 1e-6, which fits the claim that the canonical ordering keeps an optimal path to every state. Every solved cost matched the scenario optimal: 900 of 900 rows per tie rule (3 algorithms x 300 problems).

## Checks on the numbers

- A separate validator that imports none of the study code re-parsed the 155,620 problems, redrew the cohort and recomputed both ratios from the raw rows: 28 of 28 checks pass, and the ratios agree with the analysis output to 1e-12.
- After Amendment 1 (path change only, made after the run) the validator ran again into results/amendment-1-validation.json: 28 of 28 checks and the same primary ratio.
- It rejected 6 of 6 planted corruptions (row reorder, score +1, membership swap, A*/CA* label flip, tie label flip, dropped row).
- A clean rerun of all 3 algorithms under both tie rules produced byte-identical rows (same sha256, 0 differences). It called the run script directly, so it has no gzip receipt.
- The CI matches with z = 1.96. With the exact normal quantile the bounds move by about 3e-8 and the decision does not change.

## What failed or did not match

- Our JPS does not match the paper: on the 300-problem development slice, JPS/A* expansions were 0.0331 against the paper's 0.0171 (about 2x), and JPS/A* generations 0.4064 against 0.5963. We did not read HOG2's JPS counters, so JPS is excluded from every claim.
- On the development slice CA*/A* expansions were 1.0027 and generations 0.1374, against the paper's 1.0005 and 0.1337. Both fall inside the pre-stated tolerances.
- Both evaluation CIs exclude 1: CA* expands slightly more than A* in our implementation (0.25% and 0.38%). That is inside the margin, so the study reads it as parity, not as a difference.

## Limits

- 300 of 155,620 problems on 99 of 156 maps; absolute means are not compared with Table 1.
- One map set (Dragon Age: Origins), weight 1, no corner cutting, our own counters. Nothing here covers mazes, rooms, random maps, weighted search or HOG2's code.
- The paper does not state its corner-cutting rule or its generation definition; we chose no corner cutting because the scenario optimal lengths assume it.
- Novelty against later work on CA* tie rules was not searched.

## Unrun

- Secondary measures from the protocol: the generation ratio under both rules, the difference between tie rules, and mean open-list size at the end of search. analyze.py does not compute them; they need a separate script over results/extension-eval/rows.jsonl.
- A full 155,620-problem run for a direct comparison with Table 1's absolute means. The runner accepts only `--cohort dev` or `--cohort eval`, so this needs a new cohort option and a protocol amendment before any command exists.
- Reading HOG2's JPS counters to close the JPS gap.
- A novelty search.
