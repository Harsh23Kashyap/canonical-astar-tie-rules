# Gap

## Demonstrated

Sturtevant and Rabin (IJCAI 2016) split Jump Point Search into best-first search, a canonical ordering over paths and a jumping successor function. On the Dragon Age: Origins maps from Moving AI, at weight 1 and with ties broken toward larger g, Table 1 reports that Canonical A* (CA*) expands about as many states as A* (13,302 against 13,295 per problem) while generating about 7.5x fewer (13,301 against 99,483), and JPS expands 228. The correctness argument (section 3) is that keeping one parent action for a state reached by two equal-cost actions still reaches every state at optimal cost; the authors checked it by enumerating action pairs. Assumptions: octile heuristic, 8-connected grid, uniform costs, one tie-breaking rule. The corner-cutting rule and the exact counters are not stated.

## Reproducible here

Yes for the A* and CA* counts. A fresh Python reimplementation on a 300-problem development slice reproduces the ordering and the CA*/A* ratios within the tolerances set before the run (CA*/A* expansions 1.0027, generations 0.1374; see BASELINE_FIDELITY.md). The JPS ratios are inside tolerance but further off (expansion ratio about 2x the paper's), so JPS is out of the extension. Timings are out of scope.

## Weakness

The paper fixes one tie-breaking rule (larger g) and reports only averages. It does not say why CA* expands about as many states as A*. If the reason is that both expand exactly the states with f below the optimal cost C*, then any expansion gap sits in the f = C* plateau, and the size of that gap depends on how ties are broken. The paper never varies the tie rule, so whether expansion parity is a property of the canonical ordering or of the larger-g tie rule is untested.

## Prior work

Not searched (quick depth). The paper itself (sections 2.1 and 3) argues that the canonical ordering keeps an optimal path to every state but does not report per-problem counts of states below C*. No later work was read at this depth, so whether someone has varied the tie rule for CA* is unknown.

## Outcomes

- Useful: under both tie rules the CA*/A* ratio of mean expansions has a 95% CI inside [0.97, 1.03], and on every evaluated problem A* and CA* expand the same number of states with f below C*. That supports the mechanism and shows parity does not need the larger-g rule.
- Also useful: the ratio leaves the margin under smaller-g ties, which would show parity depends on the tie rule.
- Tie or inconclusive: a CI that straddles a margin edge.
- Failure of the mechanism: any problem where the two counts below C* differ, which would contradict the reading that parity comes from preserving the f < C* set.
