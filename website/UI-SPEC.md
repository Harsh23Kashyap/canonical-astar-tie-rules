# UI spec: Canonical A* expansion parity

## Audience and job
A reader who knows A* but has not read the paper, often a game AI programmer or a search researcher. In under a minute they should learn what Canonical A* is meant to keep equal to A*, how close our count came, and then open one real benchmark problem and see the four expansion counts behind the ratio.

## Visual direction from the research object
The object is an 8-way grid map from the Dragon Age: Origins benchmark and the count of tiles each search expands. The page reads like a tile sheet: a faint octile grid behind the chart only, square corners, figures set in a monospaced face so counts line up like tile coordinates. The one bright element is the chart: 300 problems as small squares (tiles), the shaded equivalence band, and the pooled ratio with its interval. Everything else is quiet ink on paper.

## Type pairing
Optima for headings (weight 500), Iowan Old Style for body text, Menlo for figures, counts and the export. Fallbacks: Candara/Segoe UI, Georgia, ui-monospace. Scale: 0.875, 1, 1.25, 1.75, 2.25 rem. Tabular figures everywhere a number appears.

## Palette and contrast (palette.json, all pairs pass)
- Light: paper #f6f5ef, surface #ffffff, ink #151a14 (16.2:1 on paper), muted #4a5247 (7.4:1), control border #7a8175 (3.2:1 on surface), accent #5f9400 for marks only (3.4:1 on paper), band #ecf1e1 (ink 14:1 on it).
- Dark: paper #121611, surface #1b2019, ink #e9ece4, muted #a9b0a3, border #6f776a, accent #7cb518, band #26301c.
- The accent appears in two places: the selected tile in the chart and the selected case marker. Text is never accent colored.

## Spacing
4 px base; steps 4, 8, 12, 16, 24, 32, 48. Sections separated by 48, items inside a group by 8 or 12. One card padding: 16.

## Layout archetype
Split tile sheet. Wide screens: left column holds the question, the paper's claim and our result with its denominator; right column holds the case inspector (selector, four counts, comparison, export). Below, the one chart across the full width, then disclosures for the paper, our extension, the reproduction, methods and limits, evidence and sources. Narrow screens and enlarged text stack every column; label and value rows use `.pair-list` so they stack instead of squeezing.

## Signature visualisation
A strip of 300 tiles: x is the benchmark's path-length bucket, y is the per-problem Canonical A* / A* expansion ratio, the band from 0.97 to 1.03 shaded, a line at the pooled ratio with its 95% interval. One tie rule at a time (toggle). Clicking a tile selects that case in the inspector. Per-problem values are projected from the validated rows; the headline numbers come from claims.json.

## Control states
Buttons and selects: 44 px minimum, 1 px border in the control border color, 2 px ink outline on focus with 2 px offset, pressed state for the tie toggle via `aria-pressed` and a filled surface. Disabled play while playing is shown as Pause instead. Loading uses `aria-busy`; an error shows the reason and a Retry button.

## Motion
One user-started playback: "Walk the longest 12" steps the selection through the 12 problems with the longest paths, one every 900 ms, then stops. Pause and hidden-tab pause. Under reduced motion the button is hidden and the static chart and selector carry everything.

## Copy tone
Plain and specific. Each number carries its denominator. Sentence case labels, no exclamation marks, no trailing periods on buttons. Headings name the setting they cover (tie rule, slice, algorithm) so no claim sits under a heading about another condition.

## References used
1. The Moving AI scenario files (Sturtevant), which group problems into path-length buckets: informed the bucket x axis.
2. The paper's Table 1: a short table of ratios per algorithm informed the four-count inspector layout (A* and Canonical A* under each tie rule).
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent used once or twice per screen, no uppercase tracked labels, mono figures in charts.
4. Edward Tufte's strip plots of individual observations: informed showing all 300 problems instead of a single bar.
