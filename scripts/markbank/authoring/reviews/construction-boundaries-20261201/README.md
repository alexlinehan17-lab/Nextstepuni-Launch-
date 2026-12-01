# Construction own-question release handoff

Four existing cards have exact question figures and source-reader regions under CARD-STANDARD section 11. The source change is portable onto #453/#466 and does not require the audit's new reader UI or design branch. Apply the source commit, then regenerate on the reader's final authored inputs; the separate generated checkpoint on this branch is evidence against its older base, not a replacement for the reader's restored answer rows.

- 2012 Higher Q5(c): retain its complete Passive House/radon task; omit the unrelated uninsulated-floor stem and parts(a)/(b).
- 2013 Higher Q4(c): retain the shared wood-stove/solar-collector description and complete collector drawing, with only the advantages/disadvantages ask.
- 2018 Ordinary Q2(c): retain the shared hollow-block-wall/external-insulation description and wall drawing, with only the advantages/disadvantages ask.
- 2011 Higher Q3(b): retain the complete house description, both renovation aims, full plan/elevation and its reasons task. Exclude the separate notes/sketches instruction(a). The original part(b) guide remains once in the existing solution figure. Remove per-row illustrative excerpts because the former layout list borrows three bullets from part(a); the scheme does not partition its illustrations into priced examples. The published external-envelope and layout criteria remain at ten marks each, with their original IDs and permitted marks.

The three part(c) answer-row sets are not overridden: the reader's restored hardcore, silent-solar and BER bullets survive. Eight original PDF hashes, ten inspected full pages, four inspected final crops, all before/after fields and accepted old/reader raw inputs are pinned in review.json. Existing solution figure bytes remain unchanged. The new image keys leave sibling cards' shared assets untouched.

Validation:

- Build 1,310 cards, zero dropped. Exactly four generated records change; all 1,306 others are byte-identical. All IDs, concepts, references, question wording, totals and order remain. All 53 marks on these four cards remain.
- 377 distinct tests pass across six files, including all three repository-required suites. The initial sparse checkout omitted historical fixtures; those tracked files were restored. The source-review test now checks the four exact later overlays while preserving all historical source/identity assertions. Its 101 tests pass. The final seven interaction tests pass again after correcting a TypeScript narrowing assertion.
- Configured test type checking, targeted lint and guarded source/pixel replay pass. Six invalid-overlay mutations (unknown, missing and altered records in each overlay file) are rejected.
- The historical Construction validator continues rejecting unknown overrides. It permits only these exact later reviewed fields and requires them to be present; no blanket exception or weakened source assertion.

Replay: python3 scripts/markbank/authoring/construction_boundaries_20261201.py (PyMuPDF/Pillow required). Add --write to reproduce the reviewed assets/overlays. Then run the canonical Construction deck build and recompute only its verified content hash. The main-compatible sourceBindingRegions helper from Agricultural Science commit174ac409 is required. If #453/#466 precedes #442, copy only that helper and its two-line build-deck wiring (plus its tests); do not pull unrelated Agricultural Science data into Construction.

Current-design phone/laptop/light/dark review, final-main checks, release and live verification remain required. This handoff is not a main merge or visual/live acceptance claim. Do not merge any QA branch containing #432.
