# Independent source review of PR #442

Source-wording verdict: PASS at b6866d4b2d95e44e4ca028f0527583318727cd2e. Release verification remains separate.

The reader visually inspected the full original PDF pages recorded in source-evidence.json, then compared actual runtime loaders before and after the PR. Across Japanese 1,941, Agricultural Science 2,549 and German 1,776 cards, only the three listed fields change. Every ID, order, mark, scoring rule and other field is preserved (preservation-before-integration.json).

- Japanese ja-2011-ol-3b-1, row (v): the 2011 Ordinary paper p10 prints で as option b and has no option d. The scheme p10 prints d. で, 2 marks. The revised note accurately explains this discrepancy while preserving both source labels and the award.
- Agricultural Science agsci-2025-hl-q1a, first row: the 2025 Higher scheme p12 prints A: Aberdeen Angus and B: Hereford, with 5+1 against the pair. It does not print the removed description of the two bulls. The question photographs and their description remain unchanged.
- German de-2014-ol-at-b, point A: scheme 2014 Ordinary PDFp18 (printed16) includes the complete line Ich heiβe .... Ich bin ... Jahre alt. Ich komme aus Irland. The restored opening matches the glyph-derived reading and the rendered page. The criterion remains two marks with the published one-mark partial award, and its original scheme image is retained.

## Existing scoring issue outside these three wording changes

The Agricultural Science card fixes A=5 and B=1, whereas the scheme places 5+1 against the pair. This needs the audit's T1/S11 source adjudication; this wording pass does not certify the existing scoring allocation. Its separate crop/context issue is agricultural-science-issue-4. The audit-fixes terminal was asked to handle both in STATUS.md on 1 December at21:42 UTC. Do not reintroduce the removed note through its correction overlay.

## Release gates

Runner regeneration, current-main integration after #464, required latest-head CI and approved-design laptop/phone/light/dark review must pass before this release merges. #432 is not part of this release. The source-packet history is input only and must never merge to main.

## Source reader boundaries — 1 December, Alex’s section 11 ruling

Original Japanese paper pages8/10 and German pages10/11 were independently viewed. Japanese2011OL3B1 wrongly opened the home-stay passage onp8; its reader now uses only the complete particle task onp10, with the same inspected region as its existing question image. German2014OLAT(b) formerly included option(a) onp10; its reader now uses only its own task onp11, retaining both language versions of the instructions, all five points, the word limit, full job advertisement and email headings. The two rendered reader crops were inspected and are retained beside this report with SHA256 digests.

`source-reader-boundaries.json` pins the exact original/after authored and runtime sourceMaterial objects and original PDF hashes. The source generators apply guarded replacements; the complete6,266-card runtime proof permits only the original three text changes plus these two reader fields. It preserves all questions, rows, IDs, order, totals and scoring. Historical coverage/count/address measurements remain frozen; only the affected content fingerprints refresh after the full proof passes.

The Agricultural Science image/scoring correction remains with audit#461 for a portable handoff. These two source bindings do not certify its current5+1 row assignment or wider image boundary. Approved-design device/theme and live acceptance remain outstanding.

## 1 December, portable Agricultural Science integration

The audit handoff174ac409 was independently checked against the exact Q1(a)-only image and original scheme pages3/4/12. Both complete photographs and A/B labels stay; sibling(b)/(c) disappear. The general instructions confirm that either first correct breed earns5 and both earn6. The portable commit changes no shared screen. It is included with the two own-question reader bindings above.

The release verifier first proves the original three wording fixes against their original base, then applies only the exact Japanese/German sourceMaterial replacements and the reviewed Agricultural Science rows, question image, source region and resulting card kind. The full6266-card comparison still rejects every other difference; IDs, order, totals and historical measurements remain frozen. Source replay and the targeted boundary/5+1 behaviour suites run before generated output can be accepted. Final generated output, latest-head CI and approved-design review are still required.
