# Unslop review

Source: Unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screenshots opened: desktop-home.png, tablet-text-200.png, phone-text-250.png from the first passing QA run (3 of 3 allowed).

## Signs found and fixed

- Chart: on a log scale from 0.5 to 12 nearly all 300 tiles sat in one line at 1 and the 0.97 to 1.03 band was invisible, so the one bright element said nothing. Fixed: linear scale from 0.9 to 1.2 with the band shaded and labelled, tiles beyond the range drawn hollow at the edge, and the caption gives how many are clipped.
- Enlarged text: at 250% the heading "Does Canonical A* expand" overflowed a 390 px phone by 29 px (QA failure in the first run). Fixed: h1 and h2 sizes capped by viewport width.
- Layout shift: the loaded app pushed the footer down (Lighthouse CLS 0.20 on mobile). Fixed: main reserves a full viewport height before data arrives.

## Signs checked and absent

- Surfaces and color: no gradients, glows, blobs or glass cards; one neutral paper, hairline borders, the green accent only on the selected tile and the rule shown in the chart.
- Type: headings at weight 500, sentence case labels, no tracked uppercase, figures in a monospaced face with tabular digits.
- Icons and emoji: none.
- Copy: no greetings, hype words or exclamation marks; buttons have no trailing periods; every number carries its denominator.
- Components: one chart with one series and one highlight; no badges or pills; the inspector is a plain surface.

## Left as is

- Chart tick labels are set in viewBox units, so they do not grow with 200% or 250% text; the caption and the inspector carry the same numbers in page text.
- The reworked chart was not reopened as an image: the 3-screenshot budget was spent on the first passing run. The rerun QA passed 38 of 38 checks.
