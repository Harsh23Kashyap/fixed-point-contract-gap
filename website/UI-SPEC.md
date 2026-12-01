# UI spec: where Pacti's fixed-point bound loses tightness

Written 2026-12-01 before any markup. The site is built on the toolkit's site starter (data loading with Retry, storage-safe preferences, finite playback, provenance export, projection check, 404, footer lines); everything below is this study's own design.

## Audience and job

Readers of the Pacti paper who work on contract-based design or fixed-point error analysis, the professor's group, and Harsh. The job: in under a minute, see how the gap between Pacti's composed error bound and the true worst-case error splits into three parts, then open one real configuration and check its numbers against the saved results.

## Direction

- Product: a study page that measures where the pessimism in a composed fixed-point error bound comes from, for people who build or check such bounds.
- Character: exact, measured, quiet.
- World: fixed-point hardware. Word lengths, least significant bits, register bit fields in a datasheet, a highlighter on a printed page.
- Moment: the gap ruler. One configuration's error axis from E (the exhaustive maximum) to B_P (Pacti's bound), cut into three segments: cross-operation slack, within-operation slack and lattice slack.
- Signature: bit cells. Every word length is drawn as a row of square cells, one per bit, with the bits an adder drops drawn hatched. They appear on the setting picker and on the evidence sheet, nowhere else.

## Type pairing

Overpass for headings and text, Overpass Mono for bit cells, exact fractions, triples and figures. Both SIL Open Font License 1.1, bundled through Fontsource 5 so nothing is fetched at run time. Weights 400 and 600 only. Scale 1.25 from 16px: 13, 14, 16, 20, 25, 32, 40. Sentence case everywhere, no tracked uppercase labels, no italic for emphasis, `tabular-nums` on every figure.

## Palette with contrast

A graphite ramp with one accent, a highlighter amber `#ffc670`. The amber is a fill only, always with dark text or a dark outline, because amber on white is 1.6 to 1. Its ink shade `#7a4b00` carries links on light surfaces. Every pair and its ratio is declared in `palette.json` and checked by `python3 -m prt contrast`.

| Role | Light | Dark |
|---|---|---|
| Page | `#f4f4f1` | `#17181b` |
| Raised surface | `#ffffff` | `#202125` |
| Primary text | `#1c1d1f` | `#ececea` |
| Secondary text | `#46484d` | `#c4c5c9` |
| Muted text | `#5d6067` | `#a3a5ab` |
| Hairline and control border | `#8a8d94` | `#7d8088` |
| Accent fill (dark text on it) | `#ffc670` | `#ffc670` |
| Accent ink (links, outline of the accent segment) | `#7a4b00` | `#ffc670` |

In the gap ruler only the cross-operation segment gets the accent. Within-operation slack is a solid graphite step and lattice slack is a hatched light step, so the chart has one highlighted series.

## Spacing

4px grid; steps 4, 8, 16, 24, 32, 48. Card padding 24, page edges 24 (16 under 40rem), 48 between sections, 8 under a heading. Label and value facts use the starter's `.pair-list`, card rows use `.stack-grid`, so both stack at 200 and 250 percent text.

## Layout archetype

Split first screen: question, finding with its denominator, the control result and one action on the left; one saved configuration's gap ruler on the right. Under it, the one measured chart: each of the 40 triples' median cross-operation share on a 0 to 1 strip with the 0.5 target line and the interval band. Then the paper half and our half side by side, then the case bench (the one application view), then closed disclosures for the application, the extension, the reproduction, methods and limits, evidence, and sources and licenses.

```
+-----------------------------+------------------------------+
| question                    | saved case: bit cells        |
| finding (320 of 320)        | gap ruler E .. B_T .. B_L .. B_P
| control (160 of 160)        |                              |
| [Open the case bench]       |                              |
+-----------------------------+------------------------------+
| measured chart: 40 triple medians on a 0..1 strip          |
+-----------------------------+------------------------------+
| the paper                   | our extension                |
+-----------------------------+------------------------------+
| case bench: triple list | setting cells | evidence sheet   |
|                         | compare picker | walk-through | export
+------------------------------------------------------------+
| disclosures                                                |
+------------------------------------------------------------+
```

## Signature visualisation drawn from the research object

The research object is a 3-tap filter whose signals each have a word length, and an error bound built from one contract per operation. So the page draws word lengths as bits (bit cells) and draws the bound as a length on the error axis (gap ruler). The ruler is to scale for the selected configuration; E sits at the left end, then B_T, B_L and B_P, and the three segments between them are the three kinds of slack. The share S is the accent segment's length over the whole gap.

## Control states

Buttons and the select: default (surface, hairline border), hover (one surface step, inside `@media (hover: hover)`), focus (3px outline in primary text color, 2px offset), pressed (`aria-pressed="true"`: accent fill with dark text), disabled (muted text, dashed border). Loading: a status line with `aria-busy="true"`. Error: a sentence that says what failed and a Retry button. Empty compare: the compare row says no second setting is chosen.

## Motion

One user-started walk-through steps the evidence sheet through the selected triple's 8 primary settings, 900 ms per step, then stops. Pause button, pauses when the tab is hidden. Under reduced motion the Play button is hidden and the setting cells do the same job. No looping motion, no entrance animation, transitions only on color and background, 120 ms ease-out.

## Copy tone

Plain statements with denominators. Headings name the setting they cover, such as "Negative control: 160 exact-adder configurations". Short labels without trailing periods. The three differences from the paper's printed numbers sit in the reproduction and limits text, never in a heading or the first screen.

## References used and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md: one bright element and quiet chrome, which put the accent on one ruler segment and on the pressed state only; sentence case and weights 400 to 600.
2. The owner's /ui skill (design-lead method, spacing and type scales, banned palettes): the 1.25 type scale and spacing steps, and the choice to avoid purple, neon cyan and the cream with terracotta look.
3. Pacti paper Section 5.4 (arXiv 2303.17751v1) and the released notebook's word-length setting: the signals' word lengths became the bit-cell signature, and the bound's composition became the ruler's segment order.
4. The toolkit site starter's `base.css`: `.pair-list`, `.stack-grid` and `.scroll-region`, which keep 200 and 250 percent text readable.
5. The package standard's website section: first-screen contents, disclosures, footer lines and the export with provenance.

The /ui skill's floating toolbar and in-page editor are for its standalone HTML themes; this site follows the package standard instead, so they are left out.
