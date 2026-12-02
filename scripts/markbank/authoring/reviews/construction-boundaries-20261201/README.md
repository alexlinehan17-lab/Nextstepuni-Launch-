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

Replay: python3 scripts/markbank/authoring/construction_boundaries_20261201.py (PyMuPDF/Pillow required). Add --write to reproduce the reviewed overlays while verifying the pinned inspected assets. Then run the canonical Construction deck build and recompute only its verified content hash. The main-compatible sourceBindingRegions helper from Agricultural Science commit174ac409 is required. If #453/#466 precedes #442, copy only that helper and its two-line build-deck wiring (plus its tests); do not pull unrelated Agricultural Science data into Construction.

Current-design phone/laptop/light/dark review, final-main checks, release and live verification remain required. This handoff is not a main merge or visual/live acceptance claim. Do not merge any QA branch containing #432.

## Complete-question mirror follow-up, 1 December23:19

The recovered reader found the same part(b) excerpts in cons-2011-hl-q3-complete. This follow-up removes only those two contextNotes, preserves both part(a) authored criteria and every published mark/part/taskGroup, and replaces the incomplete design-only solution with the complete original Question3 guide from schemePDF8–11. The inspected composite contains every design note/sketch and all part(b) discussion, ending before Question4. The page8 left edge is widened to preserve the entire roof sketch. A separate exact question figure and source-reader region retain the full Q3 stem/plan/elevation/(a)/(b), excluding Q1/Q2 and the cover. The standalone Q3(a)/(b) figures are not altered.

Five final panels inspected separately at full size; two source PDFs and scheme allocation page32 remain pinned. Canonical build1310/drop0; exactly the complete-Q3 card changes against the prior four-boundary checkpoint, with1309byte-identical and everyID/order preserved. Total60 stays40+20, including both20-mark design criteria with10+10subparts and both10-mark reasons. All369tests across5files pass (including3required suites), followed by configured test types, targeted lint and guarded source/pixel replay. The first four boundary records remain unchanged.

Apply the separate follow-up source commit after0d819c96, then regenerate on the final reader source. Its generated checkpoint is older-base evidence only. Final approved-design/latest-main/live checks remain required. This is a scoped association/boundary repair, not whole-card acceptance across the remaining audit categories.

Runner portability: PNG compression bytes may differ across platforms even with the pinned image-library versions. Replay therefore requires the saved inspected asset SHA256 (and Maths MD5) to remain exact, and every decoded pixel, mode and dimension of the fresh original-PDF render to match it. It retains the inspected bytes; it never replaces or tolerates changed source pixels. The assets must already be present from the reviewed source commit.
