# Existing Classical Studies cards beside the completed readings

This is an authoring and review worklist, not a coverage sign-off. The 2011
Ordinary scheme gap and current archive scope checks remain open. The six
application/data inputs are byte-identical to base
`cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d`. Every existing runtime card's ID,
concept ID, reference, question text and total matches its authored record.
No application file was changed.

| Observation | Count |
|---|---:|
| Completed first readings | 32 |
| First-reader tasks | 2,750 |
| Existing cards, all from 2021–2025 | 516 |
| Tasks at a candidate existing-card reference | 598 |
| Tasks without a candidate existing-card reference | 2,152 |
| Existing cards overlapping multiple first-reader tasks | 50 |
| Tasks at more than one candidate card reference | 0 |
| Existing cards without a read task at their reference | 0 |
| Old exclusion records | 115 |
| Tasks at those old exclusion references | 109 |

The ten sittings with existing cards contain 707 first-reader tasks: 598 have
a candidate card reference and 109 have only an old exclusion reference.
The other 22 completed readings contain 2,043 tasks and no existing cards.
Thus 2,152 without a candidate reference is 2,043 plus 109. Exclusions remain
work to do under R3. The incomplete 2011 Ordinary reading is not included.

The historical 525 covered asks and 516 card IDs measure different units.
This comparison does not certify 598 correct tasks. A reference match proves
no answer, score, figure, full context, choice handling or topic correctness.
The 50 multi-task references require source-boundary review; preserve existing
IDs and concept IDs through any later split.

The [focused boundary review](boundary-review/README.md) now checks all fifty
such references in 2021–2025 against 95 visually inspected paper, scheme and
illustration pages. It proposes 27 splits, eleven retained responses and four
retained diagrams. Seven allocations and one unpriced-demand boundary remain
explicit decisions. Those references overlap 132 frozen first-reader candidates.
The 42 references with proposed groupings would form 85 practice units; there
is no whole-batch unit total, denominator or new card count while eight
groupings remain open. This completes the focused source recheck; independent
review remains outstanding for every proposal and scoring shape, including
unequal components within retained responses. The 2023 review explicitly
flags factual grids versus diagram labelling; the 2022 review preserves the
potter cap, unassigned 13+12/8+7 values and the Ostia figure's repeated and
background labels.
The 2021 review retains a three-heading comparison as one response, the
complete Timgad diagram and a requested vase activity which the scheme answers
but does not separately price. It also retains compulsory coverage of each
named man or quality within shared allocations, without assigning unequal
marks by textual order. See [2021-README.md](boundary-review/2021-README.md).
The review also confirms that 2024 Ordinary Q8(c), which asks about Crito,
carries an unrelated Horace passage in the preserved base card. See the before
object and page-12 evidence in [2024-2025.json](boundary-review/2024-2025.json).
The guarded removal is saved separately in correction PR #462 at `152d69fa5`,
which remains draft and unmerged. That context fix does not repair its 2+10 scoring.

## Source-confirmed issues in three existing card records

Current card objects were manually compared with their paper and correct
scheme-page images. Adjacent Q11(a) scheme text identifies the contaminating
material in the two Ordinary records. This is a focused recheck by the first
reader, not independent review by a second person.

| Existing ID and reference | Current total | Source-supported task total | Evidence and required treatment |
|---|---:|---:|---|
| `clas-2023-hl-q4b` — 2023 HL Q4(b) | 4 | 18 | Paper p6; scheme PDF p7: four naming marks plus fourteen description marks. The second row truncates the description allocation. Preserve the open four-feature choice and complete marking guidance; review the scoring structure. |
| `clas-2024-ol-q10a` — 2024 OL Q10(a) | 20 | 10 | Paper p14; scheme PDF p9. Three architectural rows and the twenty-mark note came from Q11(a), PDF p10. Keep the actual discussion band and indicative material for the statement about power. |
| `clas-2025-ol-q10a` — 2025 OL Q10(a) | 20 | 4 | Paper p12; scheme PDF p11. The extra lines row and twenty-mark note came from Q11(a), PDF p12. Keep the character-identification answer alternatives and both complete extracts. |

The paper prints a whole-question total in each example; the part allocations
above come from the scheme. They must not be described as part marks printed
on the question paper. Q4(b) is retained as one open choice in the first
reading; independent boundary and score-shape review remains.

`existing-card-source-issues.json` preserves each before-card object, source
excerpts, proposed treatment, source hashes and six checked image hashes.
No correction, score migration or release has been applied. Read-only
inspection of these same three authored records in the active audit checkout
also found the old values; that checkout was not changed.

Three other total differences are now rechecked in the
[2023 boundary review](boundary-review/2023-README.md): HL Q5(a) should retain
one complete diagram with five one-mark labels (current total one); OL Q4(a)
should split its printed (i)/(ii), preserving the old ID on the eight-mark
(i) and adding the five-mark (ii); OL Q9(a) should retain one emotion with
supporting phrases at 4+3+3 (current total four). These proposals preserve the
source allocations and original IDs without blindly increasing bundled
totals. Independent review, score treatment and release remain outstanding.
All fifty multi-task candidates and exact addresses remain in the JSON report.

## Existing generated Atlas model

The current model has 100 question groups and 516 card entries. Each existing
card appears once, with matching year, level, paper file, question/topic group
and heading IDs from its filing record. There are no missing or extra card
IDs in this existing model. This checks stored data, not browser navigation,
topic correctness or inclusion of the uncarded source tasks. The unchanged
legacy card topicId is not substituted for the shared display-heading filing.

## Reproduce and inspect

Run `map_existing_cards.py` through the plan's `tools/heavy.sh`. It reads the
frozen independent ledgers and existing card/model files, never the ask parser.
Strict parsing fails on an unclassified reference. Semantic splits stay at
their printed parent address; printed roman subparts remain distinct. Parent
references are flagged. Shared/unassigned marks are not converted to zero or
distributed between targets.

`existing-card-source-map.json` contains six input hashes, all 32 ledger
hashes, the per-sitting table, every task/card candidate join, all exclusion
joins and the existing Atlas identity checks. Input and reverse-join checks
verify the worklist's integrity, not independent boundaries or whole-subject
completion. No source total, live ID or concept ID changed.
