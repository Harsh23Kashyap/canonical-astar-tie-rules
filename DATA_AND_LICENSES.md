# Data and licenses

| Item | Source | License | How it is used |
|---|---|---|---|
| Dragon Age: Origins maps and scenarios (dao-map.zip, dao-scen.zip) | https://movingai.com/benchmarks/grids.html | Open Data Commons Attribution 1.0 | Read from a local cache, not redistributed in this package. Per-problem counts derived from it are in results/ and website/public/data.json. Benchmark citation: N. Sturtevant, "Benchmarks for Grid-Based Pathfinding", IEEE TCIAIG 4(2):144 to 148, 2012. sha256 of both archives in FEASIBILITY.md. |
| "Canonical Orderings on Grids", IJCAI 2016 | https://ijcai.org/proceedings/2016/0103.pdf | Copyright IJCAI | Read and cited; not redistributed. |
| HOG2 | https://github.com/nathansttt/hog2 (commit af9d42d0) | MIT | Named as the authors' implementation; no HOG2 code is read into or copied into this package. |
| Our code (src/, scripts/, tests/, validate/, website/) | this package | MIT (LICENSE) | |
| numpy 2.2.6, scipy 1.15.3, pytest 8.4.2 | PyPI, pinned in environment/uv.lock | BSD-3-Clause (numpy, scipy), MIT (pytest) | Installed, not copied. |
| Vite, TypeScript | npm, pinned in website/package-lock.json | MIT (Vite), Apache-2.0 (TypeScript) | Build tools for the website, not copied. |
