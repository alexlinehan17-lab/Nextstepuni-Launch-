# Mark Bank audit implementation — 30 November 2026

Alex explicitly assigned this audit implementation to Codex on 30 November. This branch implements the confirmed batch and shared presentation repairs. It does not claim that every audit candidate has been examined, take over ongoing subject carding, or authorize a production merge.

Baseline: `cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d` (80,979 served cards, 55 subjects).
Reviewed specification: https://mark-bank-revised-decisions.nextstepuniinfo.chatgpt.site/handoff.html

## Applied changes

- All 734 Maths cards in the print-first scope have a bound original question source; the shared renderer now displays it before answering. Existing complete question figures, including the 2012 circle question, stay intact. On reveal, Maths shows the original worked solution and task notes when no reviewed solution figure exists. Published scales and deductions are unchanged.
- Five source-reviewed questions now show original dependencies inline: Chemistry 2023 Q2(b)(iii), Ancient Greek 2024 Q3(ii)(g), Biology 2025 Q13(c)(iii), Agricultural Science 2021 Q8(b) and 2026 Q16(a)(v). Required print, tables, passages and meaningful underlining are preserved. Chemistry explicitly identifies the assessed six-mark subpart beside the shared twelve-mark print.
- Agricultural Science 2021 Q8(b) accepts the correct final amount alone for four marks, as the scheme instructs. Working and final-answer routes cannot double-count. Agricultural Science 2026 Q16(a)(v) requires a position plus one matching reason for six marks; two reasons alone cannot earn six.
- DCG 2018 OL Q4(a) is fifteen marks. The whole-question presentation award does not belong to this isolated part.
- Sixteen Biology cards across three pooled allocations retain their IDs and original answers as unscored single-part practice. They show the official pooled total without inventing a standalone share.
- Lithuanian 2024 Q1(c) retains the whole four-mark response and general deductions, without an invented two-mark price per profession.
- Three Accounting answer blocks are restored in full with source-hash and parser-baseline checks. Their whole allocations and row identities stay unchanged.
- 130 additional Accounting cards show the complete original scheme inline and the existing manual task-mark entry: 122 incomplete-extract candidates plus eight further visually confirmed task/row mismatches. Broken rows are suppressed and old saved row claims cannot award credit. Task totals, card IDs and stored history remain intact; assessed scope is labelled before the original pages.
- Solution figures wait for answer reveal. App-added command underlining is removed; source underlining remains in the original print. Disabled claim controls no longer fade accepted answer text.
- 417 language-points cards can claim details without a redundant group-heading click. This applies only when every group is required and no shared cap, alternative set or group criteria exists. Real choices, answer limits, stored group IDs and scoring functions stay intact; dormant old marks are cleared before a new claim activates a group.

## Evidence and exact scope

- `source-evidence.json`: the fourteen source-confirmed cases, official PDF paths/pages and SHA-256 hashes.
- `source-regions.json`: reviewed original question/answer regions. Its `src` image references belong to the published review package, not app assets.
- `confirmed-changes.json`: authored changes, including all sixteen Biology siblings; `accounting-confirmed.json`: exact three Accounting before/after objects.
- `category-card-ids.json.gz`: every card ID in all twenty-five audit categories. These are candidate/renderer scopes, not proven errors. `catalog.json` carries the category-specific fixes, limitations and acceptance checks; `issues.json` maps all 203 original issues.
- `renderer-scopes.json.gz`: complete initial shared-renderer inventories; `direct-claim-card-ids.json`: exact baseline membership of the newly simplified claim interaction.
- `accounting-source-only.json`: all 130 fallback IDs with source hashes, existing pages and scope limitations. `accounting-additional-mismatches.json` records the eight new confirmed cases, their exact old rows and original-source findings.
- `content-fingerprint-amendments.json`: reviewed content-hash changes; all seven subjects retain their original card counts and ID/reference hashes.
- `implementation.json`: explicit category dispositions. Candidate lists remain open until source checks establish a defect or a valid existing card.

The 239,811 overlapping category memberships are not an error count. Proposal regressions are not proof of live-card faults. The original proposal's removal of the circle diagram was rejected; the real app crop is preserved.

## Remaining work

- `accounting-restored.json` records 138 truncated-row candidates across 125 cards. Three extracted blocks are source-verified and restored. The other 122 now use complete original-scheme assessment, alongside eight newly found wrong-task extracts. Reconstructing trustworthy row-by-row versions remains open: removing the importer limit blindly can attach later calculations or annotation keys to an answer. The general importer limit remains; no faulty scoped row is offered for marking.
- Other source-specific category candidates remain open. Inferred marks, document dependencies, symbols and crop completeness require their actual paper/scheme; no blanket text or tariff rewrite is authorized by a heuristic match.
- Reconcile existing work before editing overlapping cards: PR #445 (Maths stems), #443 (Applied Maths i/j), #453 (Construction rows), #442 (three card faults), #447/#451/#452 (Russian), #455–#459 (LCVP), and later Russian refresh branches. The design-system branch #432 is separate.

## Validation

The final local regression suite covered 110 files: 1,676 tests passed and six existing tests were skipped, across the main run and the corrected fractional-interaction test rerun. The required card-preservation, curriculum-registry and deck checks passed without changing preservation or coverage counts. The seven changed-content fingerprints were refreshed after verifying all ID/reference hashes and card counts; no denominator or exclusion baseline was relaxed. Test type checking passed. Lint on all changed TypeScript files produced no warnings or errors. Accounting and the six subject decks regenerate with zero tracked differences. Remote CI status is recorded in the PR. The first full run exposed stale historical tariff/content assertions and the source reader’s additional custom control; all five failing files now pass locally in a seven-file / 507-test follow-up, using the recorded source amendments and shared Button component. The Accounting follow-up passed nine files / 345 tests, type checking and lint.

Actual SessionScreen rendering was inspected in Chrome at laptop and 390px phone widths: original Maths question and scheme, the complete circle diagram, Chemistry shared context, Biology original underlining in dark mode, in-app enlargement and the Agricultural Science zero/three/six-mark interaction. New inline-source controls use neutral borders; source canvases do not round off content edges. This is an isolated harness of the real component, not a signed-in end-to-end production run.

A full local production build is deferred to CI because available disk fell below 400MB during validation. The final Accounting browser check remains pending: macOS ScreenCaptureKit returned capture failure -3811. The temporary QA window was closed and the owned Vite server stopped. Earlier Maths/context/scoring visual checks described above succeeded; no final Accounting phone-layout sign-off is claimed. No production deployment or merge has occurred.

## Reproduction

From the repository root with the official corpus mounted at `paper-trail-corpus`, run `PYTHONPATH=<PyMuPDF environment> python3 scripts/markbank/audit-20261130/apply-confirmed.py`. This verifies source hashes and the recorded authored before/after hashes before writing data; it refuses to overwrite a later card review. Regenerate the six affected subjects with the normal `scripts/markbank/build-deck.mjs` command, and Accounting rows with `python3 scripts/markbank/authoring/acc_rows.py --write`. Follow the repository heavy-check queue for generation, tests and builds.

Never update preservation baselines simply to make a failing check pass. Keep the branch for coordinator review; do not merge or deploy it automatically.

Full Accounting reconciliation also passed 20,820 checks over 70 editions and 1,442 tasks. A fresh full Agricultural Science census could not be reproduced from the mounted partial corpus (1,039 of the original 2,927 asks); its original coverage/denominator was preserved, and the unchanged runtime IDs/references were checked separately. This does not establish a newly missing production card.
