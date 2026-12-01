# 2026 Higher Q3: names and matching, six published marks

Two new cards preserve the two printed tasks: Q3(a) asks for the two boys in
Image C; Q3(b) asks for four Roman names in a matching table. The scheme prints
one mark for each name: two and four marks respectively. No part inherits the
whole question's twenty marks.

The paper, Paper X and scheme were checked against their original PDFs. The
three complete relevant pages are retained here. The invisible Wikipedia link
in the paper's answer box is absent from the print and is omitted from the
question. The source-record retains that raw extraction. Printed “Sybil” and
curly apostrophes are preserved exactly.

The two final cropped assets were visually compared with the complete originals:

- Image C retains the full mosaic and its C label, without the page furniture.
- The complete matching table retains both headings, four descriptions, all
  ruled lines and four empty answer cells. Neither neighbouring (a)/(c) nor a
  writing area enters the crop. Its instruction remains typed once above it.

Both crops appear before reveal through the existing question-figure contract.
They are explicitly not substitutes for the complete typed instruction/stem.
Both cards retain the Image C source reader because the table's first row
refers to its boys. After reveal, each matching answer retains the exact paper
description identifying its cell. No answer leaks into the table or image alt.
There is no shared UI or scoring change.

`classical_higher_points_20261201.py` lifts the exact source strings and checks
the PDF hashes, six named answers and independently printed allocations. It
will not write cards before both cropped assets have been visually approved.
The figure manifest is separate from the authored cards; the canonical builder
resolves the inspected keys and verifies the image hashes.

Canonical build: 518 cards, zero dropped, 242 Higher and 276 Ordinary. Complete
authored/runtime and Atlas comparisons preserve all 516 prior objects and joins.
Both new tasks are filed under Higher Mythology, with zero unplaced cards. The
source base is #460 at `993682d35afc6770d737c0aa2fd21daec70162fe`, including main
`9982663b`/#464. These are additions alongside that base, not a union with the
separate #462 correction or #467 Ordinary drafts.

The 336 focused checks across six files pass after updating the two-card total
and removing only `2026|higher|LC008ALP000EV.pdf|3` from the generated Atlas
missing-question record. The original run's two maintenance failures remain in
`tests-before-ratchet-refresh.log`. All four and sixteen possible score
combinations pass. Configured test types and lint also pass; their logs are retained separately.

The coverage baseline is a parser measurement, not a completion claim: 527 of
2,599 parser leaves covered, 115 excluded, 1,957 still open, zero orphans and
1,072 census flags. The historical baseline measured a smaller paper scope;
this revision records the currently available scope. `reconcile.py` writes that
measurement and exits 120 because work remains. It is not a clean whole-subject
reconciliation. Every other subject's baseline remains unchanged.

All 25 audit categories and CARD-STANDARD section 11 have explicit dispositions
in AUDIT-CHECKS.md. Independent source/category review, current approved-design
phone/laptop/light/dark and enlargement/reader checks, final-main CI and live
verification remain outstanding. This batch is draft and is not live.

Release uses Alex's 1 December own-merge authority and the STATUS.md
MERGING/MERGED sequence. Integrate the then-current main and regenerate the
deck, Atlas and counts without manually merging generated files. The isolated
#432 design review branch is never part of a release merge.
