# Mark Bank audit implementation — 30 November 2026

Alex explicitly assigned this audit implementation to Codex on 30 November. This branch implements the confirmed batch and shared presentation repairs. It does not claim that every audit candidate has been examined, take over ongoing subject carding, or authorize a production merge.

Baseline: `cd09d2ef4d7e42557aaf396ae381ad9d1b4c7c7d` (80,979 served cards, 55 subjects).
Reviewed specification: https://mark-bank-revised-decisions.nextstepuniinfo.chatgpt.site/handoff.html

Live review page: https://mark-bank-fix-progress.nextstepuniinfo.chatgpt.site — refresh for the latest published checkpoint. Its source is `~/NextStepUni-MarkBank-Audit-Progress-20261130/`; update `checkpoint.json`, regenerate `dist/progress.json` with `scripts/update-progress.py`, then publish to the existing Site identity in `.openai/hosting.json`. Keep implemented repairs, verification, remaining source review and app release status distinct. The page reloads published progress; it does not run the audit itself.

**Authority for this work:** the Mark Bank card audit and reviewed specification above govern technical fixes, source evidence, context, scoring, affected-card scope and regression checks. Claude’s agreed Mark Bank boards govern the design those fixes use. Alex explicitly confirmed this distinction on 30 November: "primary reference  - Design wise - We are still following the mark bank card audit technical fix wise". Both requirements apply; the design reference does not replace the audit.

## Approved design reference

**Primary design reference explicitly named by Alex:** https://claude.ai/artifact/1yieYFcSvhfh1eJsW3n3au#agreed — "Look at mark bank bits in this doc - These were the designs we settled on" and "iF THEY are not the style references you are using, use them". Follow Agreed sections 23 "Mark Bank, rebuilt", 24 "The Practice button", and 67 "Mark Bank" (phone and laptop states); section 22 is the old-page comparison. The saved page at `~/NextStepUni-Design-System-20261124/site/dist/index.html` and its `c-markbank.html` / `r5-c2.html` source sections were inspected. The screenshots listed below are references from that design package. The remote artifact did not load in Guest mode; no fresh remote-version comparison is claimed.

Alex reiterated on 30 November that card repairs must follow the agreed new Mark Bank design. The reference is the design system in `~/.claude/skills/nextstepuni-design/`, with the approved boards under `~/NextStepUni-Design-System-20261124/`: laptop question `site/src/every/after-png/mark-bank-laptop-r6-4.png`, laptop revealed scheme `mark-bank-laptop-r6-6.png` in the same directory, phone question `mark-bank-phone-4.png`, and phone revealed scheme `mark-bank-phone-r5-2.png`. The laptop revealed board was opened in recovered Chrome and shown to Alex. These are approved design boards, not captures of this audit branch.

Use the shared sans-serif system, white page in light mode, thin neutral control borders, charcoal actions and clear ink selection. On a laptop the question stays at the left and the answer and scheme sit at the right; on a phone the card fills the screen. Preserve exact exam wording, all necessary source context and published allocations inside that frame. Later owner rulings supersede details in the boards: laptop content uses the room with 48px side clearance and a 1280px maximum, source links open in place, saving questions is present, and self-mark scrolls with the scheme on a phone. The 30 November source-fidelity rulings also apply.

Alex confirmed these references after seeing them: "Yeh you got it - Make sure that we use the new design going forward when fixing cards". This is a standing rule for subsequent card fixes, recorded in the home `AGENTS.md` and the design skill's dated decisions.

The audit branch starts before the separate design build in PR #432. Its older-frame captures establish content and interaction evidence only: they do **not** establish compliance with the approved design. Final visual acceptance requires the repaired cards in the current design frame, at laptop and phone sizes and in light and dark. Do not replace the design branch's shared frame/styles with the audit branch's older versions when reconciling the two.

## Applied changes

- All 734 Maths cards in the print-first scope have a bound original question source; the shared renderer now displays it before answering. Existing complete question figures, including the 2012 circle question, stay intact. On reveal, Maths shows the original worked solution and task notes when no reviewed solution figure exists. Published scales and deductions are unchanged.
- Five source-reviewed questions now show original dependencies inline: Chemistry 2023 Q2(b)(iii), Ancient Greek 2024 Q3(ii)(g), Biology 2025 Q13(c)(iii), Agricultural Science 2021 Q8(b) and 2026 Q16(a)(v). Required print, tables, passages and meaningful underlining are preserved. Chemistry explicitly identifies the assessed six-mark subpart beside the shared twelve-mark print.
- Agricultural Science 2021 Q8(b) accepts the correct final amount alone for four marks, as the scheme instructs. Working and final-answer routes cannot double-count. Agricultural Science 2026 Q16(a)(v) requires a position plus one matching reason for six marks; two reasons alone cannot earn six.
- DCG 2018 OL Q4(a) is fifteen marks. The whole-question presentation award does not belong to this isolated part.
- Sixteen Biology cards across three pooled allocations retain their IDs and original answers as unscored single-part practice. They show the official pooled total without inventing a standalone share.
- Lithuanian 2024 Q1(c) retains the whole four-mark response and general deductions, without an invented two-mark price per profession.
- Three Accounting answer blocks are restored in full with source-hash and parser-baseline checks. Their whole allocations and row identities stay unchanged.
- The remaining 127 Accounting cards show the complete original scheme inline and the existing manual task-mark entry: 122 incomplete-extract candidates plus five further visually confirmed task/row mismatches. The original 130-card discovery inventory remains frozen; three wrong-task answers are now reconstructed against the printed allocations. Broken rows are suppressed and old saved row claims cannot award credit. Task totals, card IDs and stored history remain intact; assessed scope is labelled before the original pages.
- Physics 2013 Ordinary Q3(ii) now offers the published six-mark partial answer “angles / height” as its own alternative. All five existing rows, full twelve-mark methods, question wording and card identity remain intact. The source compiler checks lower-credit routes separately from full methods; they cannot add together.
- Solution figures wait for answer reveal. App-added command underlining is removed; source underlining remains in the original print. Disabled claim controls no longer fade accepted answer text.
- 417 language-points cards can claim details without a redundant group-heading click. This applies only when every group is required and no shared cap, alternative set or group criteria exists. Real choices, answer limits, stored group IDs and scoring functions stay intact; dormant old marks are cleared before a new claim activates a group.

## Evidence and exact scope

- `source-evidence.json`: the fourteen source-confirmed cases, official PDF paths/pages and SHA-256 hashes.
- `source-regions.json`: reviewed original question/answer regions. Its `src` image references belong to the published review package, not app assets.
- `confirmed-changes.json`: authored changes, including all sixteen Biology siblings; `accounting-confirmed.json`: exact six Accounting before/after objects, including three full answer blocks and three wrong-task row reconstructions.
- `category-card-ids.json.gz`: every card ID in all twenty-five audit categories. These are candidate/renderer scopes, not proven errors. `catalog.json` carries the category-specific fixes, limitations and acceptance checks; `issues.json` maps all 203 original issues.
- `renderer-scopes.json.gz`: complete initial shared-renderer inventories; `direct-claim-card-ids.json`: exact baseline membership of the newly simplified claim interaction.
- `accounting-source-only.json`: the frozen 130-card discovery inventory with source hashes, existing pages and scope limitations, plus the three reconstructed IDs and current active count. `accounting-additional-mismatches.json` records the eight new confirmed cases, their exact old rows and original-source findings.
- `source-followup.json`: four additional T3 source reviews with exact PDF hashes/pages. Two keyword flags are false positives; Physics has a separate partial-credit omission now repaired; the Japanese published scoring conflict remains open. The remaining 608 T3 candidates have not been source-reviewed in this follow-up.
- `content-fingerprint-amendments.json`: reviewed content-hash changes; all eight subjects retain their original card counts and ID/reference hashes.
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

After the shutdown, the pushed head `4883f68e` was recovered and verified against PR #461. Disk space recovered to about 13GB. Chrome's two AppleEvent timeouts (-1712) were traced to an orphaned headless process using an isolated temporary capture profile. That owned process was stopped; normal Chrome opened with the existing profiles intact, and QA used Guest mode. The Accounting 2019 Q5(a)(iii) original scheme and bounded manual score were inspected at laptop size. This was the older audit-branch frame and is not approved-design acceptance; phone/dark and integrated design-frame checks remain pending. The existing GitHub browser-review workflow passed for the recovered head; it does not replace these card-specific checks.

The Physics source follow-up passed 607 tests across six files after correcting the new interaction test's accessible-name selector and rerunning its 14-test file. The required preservation, curriculum-registry and deck tests passed. Test type checking, lint on the two changed test files and the source replay/three invalid-route checks passed. The eighth content fingerprint is Physics; its card count and ID/reference fingerprint are unchanged.

GitHub verification at recovered head `4883f68e` completed successfully: functions, lint, both type checks, tests, web build and Android build passed (run `46450042493`). Browser review and CodeQL also passed. Production deployment jobs were skipped. These results precede the Physics follow-up; the new commit needs its own remote checks.

## Reproduction

From the repository root with the official corpus mounted at `paper-trail-corpus`, run `PYTHONPATH=<PyMuPDF environment> python3 scripts/markbank/audit-20261130/apply-confirmed.py`. This verifies source hashes and the recorded authored before/after hashes before writing data; it refuses to overwrite a later card review. Regenerate the six affected subjects with the normal `scripts/markbank/build-deck.mjs` command, and Accounting rows with `python3 scripts/markbank/authoring/acc_rows.py --write`. Follow the repository heavy-check queue for generation, tests and builds.

For the Physics follow-up, mount the source aliases recorded by `phys_review_2013_ol.py`, run `python3 scripts/markbank/authoring/phys_review.py 2013 ol --write`, then `node scripts/markbank/build-deck.mjs scripts/markbank/authored/physics.json`. `python3 scripts/markbank/audit-20261130/verify-physics-followup.py` verifies the pinned PDFs, rebuilds the 100 source-derived sitting cards without writing, checks the repaired rows, and proves that full-priced, unflagged and unbound partial routes are refused.

Never update preservation baselines simply to make a failing check pass. Keep the branch for coordinator review; do not merge or deploy it automatically.

Full Accounting reconciliation also passed 20,820 checks over 70 editions and 1,442 tasks. A fresh full Agricultural Science census could not be reproduced from the mounted partial corpus (1,039 of the original 2,927 asks); its original coverage/denominator was preserved, and the unchanged runtime IDs/references were checked separately. This does not establish a newly missing production card.

The first representative check in the agreed frame is recorded in `design-review.md`: the isolated design/audit merge retains Claude’s frame, with Physics laptop/phone claims, Accounting phone source/manual marks, and Maths dark-laptop original print inspected. The combined checkout passed 273 audit/preservation/curriculum/deck tests, 68 shared/Accounting/source-reader tests and test type checking. Remaining cards, device/theme combinations and full-app review stay open; neither main nor design/screens was changed.

### Accounting row reconstruction follow-up

Original papers and schemes were visually checked for 2020 Higher Q4(d), 2022 Ordinary Q7(c), and 2024 Higher Q8(b)(ii). The reviewed before/after rows and both PDF hashes are in `accounting-confirmed.json`. The 2020 drawings account preserves its two shared one-mark cells and four half-mark cells; the club account restores bar profit and excess income; the trading account restores all five priced figures. Unpriced account subtotals have no invented claims. Correct old row IDs remain; wrong-task row IDs are retired so saved selections cannot acquire a different meaning. Card IDs, task totals and source bindings are unchanged. This adds three individual repairs (30 total) and reduces active original-source fallbacks to 127; source-level review of those 127 remains open.

Validation of the reconstruction batch: 510 tests across eight files, test type checking and changed-test lint pass. Source regeneration changes exactly the three reviewed cards. Independent Accounting reconciliation passes 20,820 checks across 70 editions and 1,442 tasks. All three new answers were checked in the approved frame at 390 × 844 in light and dark; the club account was also inspected on a dark laptop. See `design-review.md` for the exact interactions and limits.
