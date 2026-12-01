# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md. Run on 2026-12-01 against the screenshots of the second QA run (qa/history/qa-report-2026-12-01T08-36-40-813Z.json is that run's report). Three screenshots were opened, as top crops in qa/review-crops/: desktop-home-top.png (desktop-home.png, top 2,200 px), tablet-200-top.png (tablet-text-200.png, top 3,800 px) and phone-250-top.png (phone-text-250.png, top 4,200 px).

## Direction checked

Product, character, world, moment and signature are in UI-SPEC.md. The screen keeps one bright element, the cross-operation segment of the gap ruler, and the chrome stays graphite. Template check: with another product's name the page would not fit, because the bit cells and the gap ruler only make sense for a composed fixed-point error bound.

## Signs found and fixed

| Sign | Where | Fix |
|---|---|---|
| Empty corner in the split: the left column ran about 250 px below the saved-case card | desktop first screen | The card is centered against the text column (`align-items: center`) |
| Words hyphenated at normal widths, such as "clus-ter", "oper-ation", "note-book" | desktop and tablet paragraphs | Hyphenation is manual above 40rem and automatic only below it |
| A five-letter word split across lines, "er-ror", in the title | phone at 250 percent text | `hyphenate-limit-chars: 7 3 3` on headings and text below 40rem |
| The signature did not match its spec: dropped bits were dashed hollow squares, and the four bit rows had no key on the first screen | saved-case card | Each dropped bit now has a hatch stroke, and one line names the rows |
| The chart's one accent dot marked triple (25, 38, 26), the bench's default, while the first screen showed triple (30, 16, 35) | strip chart on load | The bench opens on the saved case, so the accent dot, the saved case and the bench name the same triple |
| Card title squeezed into a narrow column | phone at 250 percent text (QA run 2) | Card padding 16 px and title 18 px below 40rem |

Earlier, from QA run 1: muted text on the amber pressed state (4.06 to 1 light, 1.59 to 1 dark) now uses the dark on-accent color; buttons ignored the `hidden` attribute, so the walk-through button stayed visible under reduced motion; heading words overflowed the phone at 250 percent text.

## Signs looked for and not found

No hue gradients, gradient text, glows, colored shadows or blobs; no emoji; no uppercase tracked labels; no italic emphasis; weights 400 and 600 only; no exclamation marks or hype words; no pill badges; no looping or bouncy motion; numbers in tabular figures; every button and the select share one 8 px radius.

## Left as is

- The status line "Saved results loaded" stays visible under the first screen. It is the live region the loading check reads, and hiding it to 1 px failed the narrow-column check.
- The bit cells stay 6.25rem wide, so they look small next to 200 percent text. They are a key, and every value they show is also written out in text.

## QA after the fixes

Final run: `cd toolkit/qa && node qa.mjs <package>`, 40 of 40 checks passed (qa/qa-report.json), including both enlarged-text checks, axe with no violations on 8 views (6 viewport states, dark scheme and the 404 page), the export checker and Lighthouse on mobile and desktop (performance 100, accessibility 100). The screenshots of this final run were not opened again, because the review was capped at three screenshots; the 200 and 250 percent checks for overflow and squeezed text passed in it.
