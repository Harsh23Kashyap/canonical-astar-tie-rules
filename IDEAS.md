# Ideas

## Candidates

1. Tie-rule dependence of CA* expansion parity. Run A* and CA* with ties toward larger g and toward smaller g on the same problems; test whether the CA*/A* expansion ratio stays inside an equivalence margin, with a per-problem count of expanded states below C* as the mechanism check. Cost: about 1 minute of CPU for 300 problems.
2. Map openness and the generation saving. Per map, relate the mean number of legal neighbours of free cells to the A*/CA* generation ratio across the 156 maps. Cheap, but close to tautological: A* generations per expansion are the local degree by definition, so a positive correlation says little about the ordering.
3. JPS counter fidelity. Read the HOG2 JPS counters and align our generation and jump-point rules to close the 2x expansion gap. Engineering rather than a hypothesis; listed as unrun.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself (Sturtevant and Rabin, IJCAI 2016, https://ijcai.org/proceedings/2016/0103.pdf), which uses one tie rule and does not report counts below C*. Whether later work varied the tie rule for CA* is unknown.

## Chosen hypothesis

Candidate 1. Mechanism: the canonical ordering keeps one optimal path to every state, so A* and CA* expand exactly the same set of states with f < C*; they can differ only on the f = C* plateau, which on the development slice was a small share of expansions. Prediction: on every evaluation problem the two counts of expansions below C* are equal, and the CA*/A* ratio of mean expansions lies within [0.97, 1.03] under both larger-g and smaller-g ties.

Outcomes that can be told apart: (a) counts equal and both ratios equivalent: supports the mechanism; (b) counts equal but the smaller-g ratio not equivalent: parity depends on the tie rule; (c) any unequal count: the mechanism is wrong; (d) a CI across a margin edge: inconclusive.

On the development slice (300 problems, used before the seal) the counts below C* were equal on 300 of 300 problems under both rules and the ratios were 1.0027 (larger g) and 1.0010 (smaller g), so outcome (a) is the expectation. The sealed run tests it on fresh problems.
