# website

The study site: the question with C1 and C2 on the first screen, the paper's half and our half, a per-problem viewer for the 300 evaluation problems (A* and Canonical A* under both tie rules), one chart of per-problem ratios by path length, and a JSON export with provenance.

- `npm ci`, then `npm run build` (projects results into public/data.json, then builds dist/), `npm run check` (compares dist/data.json with claims.json and results/), `npm run preview` (127.0.0.1).
- `SITE_BASE` sets the base path (default `./`).
- `tools/check_export.py <export.json>` checks an exported case against rows.jsonl and claims.json.
- `UI-SPEC.md` and `UNSLOP_REVIEW.md` record the design and its review.
