# Classical Studies: seven priced 2026 Ordinary draft cards

Seven of the sitting's 41 frozen first-reader candidates now have draft cards:
Q1(a), Q1(b), Q3(b), Q4(b), Q6(a), Q7(a) and Q7(b). The other 34 remain in
scope. This is a partial authoring batch, not sitting or subject completion.
The 516 prior authored/runtime card objects, identities, concepts and Atlas
joins are preserved. No existing correction from PR #462 is replaced by this
branch; this terminal must integrate that separately reviewed repair before release.

The source-review base is PR #460 at `9f08a750d`. The addition branch is based
on main and carries only the five unchanged source-reading files it uses,
alongside this batch’s evidence. The broader review stays in #460. To rerun
the preservation helper in a shallow clone, fetch that source branch first
(`git fetch origin codex/classical-studies-20261130`). This branch adds seven cards
(55 marks), bringing the stored deck to 523: 240 Higher and 283 Ordinary.
All seven have an Atlas question under their part's own heading. The topic
crosswalk gives one Ordinary heading for each selected curriculum topic, so
the filings use `x`, not a claim of independent reader agreement.

| Task | Source marks | Treatment | Heading |
| --- | ---: | --- | --- |
| Q1(a) | 4 | One identification; both printed names accepted | Mythology |
| Q1(b) | 8 | Two symbols, 4 each; examples remain non-exhaustive | Mythology |
| Q3(b) | 9 | Three features, 3 each; non-exhaustive | Temples |
| Q4(b) | 12 | One complete true/false question; three verdicts, 4 each | Funerary practices |
| Q6(a) | 10 | Three features; 4+3+3 in any order | Greek drama |
| Q7(a) | 4 | One event; non-exhaustive | Roman spectacle |
| Q7(b) | 8 | Two similarities, 4 each; non-exhaustive | Roman spectacle |

## Source and preservation checks

`classical_points_20261201.py` lifts each prompt, necessary lead-in, answer,
allocation and example directly from the frozen source text, with PDF hashes
checked against the saved originals. Full paper, scheme and Paper X pages
were visually rechecked: 12 pages, retained here with hashes. `source-records.json`
retains the exact slices and original first-reader task; `cards.json` is the
reviewable addition set. Only empty numbered answer spaces are omitted. The
true/false tick uses the existing glyph map's U+F0FC → U+2713 repair, confirmed
against the printed page. All three statement labels and statements survive.

Q1 opens only Image A on Paper X page 1; Q3 only D on page 3; Q6 only I on
page 5, excluding the neighbouring Crito cartoon; Q7(a) only J on page 6.
The Q7(b) comparison retains both J and K, with both complete buildings and
labels. Q4(b)'s source region contains only its complete three-row true/false
grid, excluding (a), (c) and their answer boxes. Its unrelated image lead-in
is unnecessary. Q3(b)'s D/E lead-in is removed and Q7(a) keeps only the exact
sentence about J. Every attachment has a verified region and explicit source
file. These changes apply Alex's 1 December CARD-STANDARD section 11.

[The batch audit](AUDIT-CHECKS.md) records all 25 category checks and section 11.
[boundaries.json](boundaries.json) retains each source region, source/image
hash and inspected crop, with a per-card reason in `source-records.json`.
The rendered crops contain no neighbouring question; this source-image check
is separate from actual app reader/design acceptance.

`verify.mjs` compares complete before/after runtime objects, new authored versus
runtime fields, all 516 prior Atlas joins, all seven new joins, source image
hashes and other subjects' coverage records. It writes `integrity.json` only
after passing. The preservation pin is refreshed only after confirming that
all 276 previous Ordinary IDs remain. The Higher pin is unchanged.

The parser measurement is retained separately. It reports 534 covered parser
leaves, 1,950 open, 115 excluded, 1,072 flags and zero orphans/unparsed citations.
Its covered count rises by nine while seven cards are added because it counts
Q4(b)'s three true/false rows separately. The source reading treats that printed
question as one candidate. These figures are maintenance measurements, not an
approved denominator or completion claim. The measurement writes the scoped
baseline and exits 120 because the subject still has open tasks; that is not
reported as a complete reconciliation pass.

## Printed grid repair, 2 December

Run 46766945787 exposed a flattened typed True/False prompt despite the
correct original grid in its reader. The exact already-inspected Q4(b) crop
now replaces that typed display before reveal. It preserves the instruction,
three complete statements, True/False headings, six blank boxes and the tick;
no neighbouring (a)/(c) is included. `grid-repair.json` pins the source and
records all 25 categories and section 11. No shared screen or style changes.

Canonical output remains 523/drop0. The strict proof preserves all 522 other
full runtime objects and every authored field except this card's figure binding.
The existing generator normalizes only fallback whitespace for a printed prompt;
that exact change is separately asserted, never treated as unrestricted text drift.
All 326 tests/four files, configured test types and lint pass. The required full
deck provenance check is queued with all assets in CI; current-design grid
readability/enlargement still needs actual screenshot inspection.

## Release dependencies

Keep this batch draft. Independent boundary/category/scoring review and the
approved laptop/phone design checks in light/dark remain outstanding.

Five cards have open example menus: Q1(b), Q3(b), Q6(a), Q7(a), Q7(b). Their
`openList: true` and exact guidance are retained, but the current shared
`SessionScreen.tsx` anyN renderer returns before its synonym/other-answer
control. Its score also accepts only published option indices. A student with
a valid unlisted answer therefore cannot claim it through that menu. The
shared-code owner must provide bounded claims for unlisted valid answers,
preserving each task's limit and the 4+3+3 order-independent allocation. Do
not convert the example list into an exhaustive answer key, invent answer
options, or turn the cards into confidence-only holds.

The current menu also repeats its full e.g. list across the heading/options/guidance; shared S9/T1 must present that pool once without losing its qualification.

Q6(a)'s terms are reproduced as printed. The independent scorer should also
review when descriptions overlap (for example a feature and its Greek name)
so the same architectural feature is not credited twice. No unstated
equivalence rule or named four-mark feature has been invented here.

No shared UI, scoring implementation or stylesheet is changed. No old-frame
capture is offered as approved-design acceptance, and no browser retry or
bypass of the earlier Computer Use rejection was attempted. Nothing is merged
or deployed. These dependencies are follow-up work, not exclusions.

Alex's 1 December ruling permits this terminal to merge its own completed
work after #464, current-main integration/regeneration and latest-head required
checks. Use STATUS.md's MERGING/MERGED protocol, then verify live. The #432
design branch is excluded. No obsolete coordinator merge permission applies.
