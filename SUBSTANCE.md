# Substance

## What an expert learns

In a separate Python implementation on 300 Dragon Age: Origins problems, Canonical A* stays within 0.4% of A*'s expansions under both tie rules (1.0025 with smaller-g ties, 1.0038 with larger-g ties), and the two searches expand exactly the same number of states below the optimal cost on 300 of 300 problems, so any excess sits on the f = C* plateau.

## Strongest objection

The result is close to what the canonical ordering guarantees by construction, so the tie-rule test had little room to fail: the hypothesis predicted equal counts below C*, and the only open question was the size of the plateau effect. It also uses our counters rather than HOG2's, one map set, 300 of 155,620 problems, and a JPS that misses the paper's expansion ratio by about 2x, which shows our counting can differ from the authors' in places we did not inspect.

## Auditor verdict

Accept. The primary claim C1, the control C2 and the mechanism check C3 trace to results/extension-eval/analysis.json and were recomputed by the separate validator to 1e-12; the strongest objection above is stated fairly and the JPS mismatch is kept out of every claim. One count is wrong: C5 says the validator passed 25 of 25 checks, but results/extension-validation.json holds 28 checks, 28 passing. That is a wording fix for the Writer stage and a site rebuild, not a change to the finding (2026-12-02). Recheck: C5 now reads 28 of 28 in claims.json and on the built site; verdict stays accept.
