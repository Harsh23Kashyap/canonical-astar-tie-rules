# Paper selection

Speed-first selection (quick depth, 1 Dec instruction): at most 2 candidates, take the first that passes the feasibility gate. Both candidates are on the official faculty directory's "Selected Publications" list (https://www.digipen.edu/about/our-faculty/computer-science). Checked 2026-12-02.

## Candidate 1: Canonical Orderings on Grids

- Venue and year: IJCAI 2016, pages 683 to 688
- Authors: Nathan R. Sturtevant (University of Denver), Steve Rabin (Department of Computer Science, DigiPen Institute of Technology), as printed on the paper. Rabin is second of two authors.
- Open-access URL: https://ijcai.org/proceedings/2016/0103.pdf (landing page https://ijcai.org/proceedings/2016/103)
- Code: the authors' experiments use HOG2 (https://github.com/nathansttt/hog2, commit af9d42d06827e5bd96d093c17e4d98b5e4f99e79). LICENSE.txt read: MIT License, "Copyright (c) 2015 Nathan Sturtevant". HOG2 is C++; it is a reference only. The reproduction is a fresh Python reimplementation (pip: numpy, pytest), so no compile-from-source toolchain is needed.
- Data: Moving AI grid benchmarks, Dragon Age: Origins set (https://movingai.com/benchmarks/grids.html; dao-map.zip 807,804 bytes, dao-scen.zip 1,955,464 bytes). License stated on that page: "All data is made available under the Open Data Commons Attribution License" (ODC-By 1.0).

### Feasibility gate
- Authorship: pass (professor is a printed author with DigiPen affiliation).
- Access: pass (open PDF downloaded, sha256 57f0e4c0d6a4252f5ee0fe2d1a3fc8b46535006d7e7df9e7489b89ff8701a1e5).
- Artifact: pass (MIT reference code; Python reimplementation planned).
- Data: pass (public, ODC-By, under 3 MB zipped).
- Compute fit: pass, estimated. The primary result is Table 1 at weight 1: average expansions (A* 13,295; CA* 13,302; JPS 228) and generations (A* 99,483; CA* 13,301; JPS 59,325) on Dragon Age: Origins maps. These are counts, not timings, so a pure-Python run gives comparable numbers. Conservative estimate: a stratified subset of a few hundred problems per algorithm in Python should finish in about 15 minutes on one CPU core; this is an estimate, unrun.
- Scale: pass. The effect (CA* expansions about equal to A*, CA* generations about 7.5x below A*) is a per-problem ratio and should show on a subset of maps and buckets.
- Timing columns of Table 1 are excluded (wall-clock study, implementation-dependent).

### Substance scores
- Scientific value 22/30: isolates how much of JPS's gain comes from the canonical ordering versus jumping.
- Centrality 22/25: on the professor's official selected-publications list.
- Headroom 14/20: the paper reports only averages over one map set at weight 1 to 10; per-bucket and per-map-type behaviour is open.
- Scale invariance 13/15: count metrics do not depend on hardware.
- Application and fit 8/10: game AI pathfinding with a small Python experiment on public grid maps.
- Total: 79/100.

## Candidate 2: Combining Bounding Boxes and JPS to Prune Grid Pathfinding

- Venue and year: AAAI 2016 (as listed on the official faculty directory)
- Authors: Steve Rabin, Nathan R. Sturtevant (from the directory listing; affiliations not checked on the paper)
- Not evaluated further: candidate 1 passed the gate first, so the card's stop rule applies. Open-access URL, code, data and license not checked (unrun).

## Chosen paper

Chosen paper: Canonical Orderings on Grids (Sturtevant and Rabin, IJCAI 2016). It is the first candidate and it passed every gate item, with count metrics on public ODC-By maps and a pure-Python path.
