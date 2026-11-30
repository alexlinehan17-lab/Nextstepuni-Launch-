# Audit fixes in the agreed Mark Bank frame — 30 November 2026

Design authority: https://claude.ai/artifact/1yieYFcSvhfh1eJsW3n3au#agreed, with Alex’s later dated rulings. Technical authority remains the Mark Bank card audit. This is a representative component review, not final full-app acceptance or a production release.

## Reconciliation

The isolated review at `~/Nextstepuni-MarkBank-Audit-Design-QA-20261130/` combines design/screens `c975e6b7` with audit commit `692cdb1b`. The reviewed local merge is `16bd6efdd10ccb576c89c7cb600b94bf5bca0edb`, retained on local branch `codex/markbank-audit-design-review-20261130`. Claude’s original design checkout and branch were not changed. Eight conflict regions in four files were resolved:

- `AccountingAssessment.tsx`: keep the design’s shared text classes, step buttons and mark field; retain source-only scoring, complete embedded scheme and assessed-task label.
- `SessionScreen.tsx`: retain the shared OverScreen, TopBar, SelectionMark, practice layout, save/expand behaviour and phone scrolling. Keep the audit’s complete source placement, solution reveal and source-fidelity treatment.
- `claim-rows.css`: retain the new ink-outline selection. A disabled route dims only its selection marker; the scheme’s answer remains readable.
- `mathematics.css`: retain the design’s credit controls and typography; add original-print layout using the existing spacing/ink tokens, with no rounded clipping of source edges.

Do not resolve these conflicts by taking the audit branch’s older frame wholesale. The isolated combined checkout is for integration review; the coordinator still owns the final merge. `design-integration.patch` is a zero-context diff recording the four resolved files relative to design base `c975e6b7`; it is a review aid, not a substitute for merging the complete audit branch. The remaining shared-file changes merged cleanly.

## Browser observations

The real SessionScreen was loaded through a local harness in Chrome. The phone harness uses 390 × 844 CSS-pixel iframes and the existing development mobile-preview flag. This exercises the real components and styles, but does not establish native-device safe-area or signed-in application behaviour.

| Card | Inspected state | Result |
| --- | --- | --- |
| Physics 2013 Ordinary Q3(ii) | Laptop light; phone light and dark; question, reveal and claimed partial answer | Original stem is intact. The new partial route awards 6/12. Competing full routes lock, remain readable and retain their published 12-mark total. Selected rows use the agreed ink outline and tick. |
| Accounting 2019 Higher Q5(a)(iii) | Phone light and dark; original scheme and manual score | Complete PDF page 11 loads inline, with the assessed task labelled. Half-mark buttons update the bounded task score. Original print, text transcript and enlargement control remain available. |
| Maths 2026 Higher Paper 2 Q1(a) | Laptop dark; original question and revealed solution | Full original stem-and-leaf question, table and working space appear at the left. The original worked solution and marking notes appear at the right on reveal. The published 10D scale remains. |

Remaining visual work includes the other repaired context/scoring cases, remaining theme/device combinations, enlargement and navigation in the complete app, and coordinator integration. These observations do not close the entire design review or the source-specific audit.

## Checks

- 273 tests across four audit/preservation/curriculum/deck files pass after rerunning the deck file with its source mounts present.
- 68 tests across four Accounting/source-reader/shared-parts/colour-guard files pass.
- Test type checking passed using the project’s configured `npm run typecheck:test` command. A prior default-memory invocation hit Node’s 4GB limit; the first configured run identified missing Functions dependencies in the isolated checkout. Mounting the existing reviewed dependency directory resolved those setup failures. No application type errors remained.
- The first deck run failed because the sparse checkout lacked scheme text and figure mounts; the correct existing sources were mounted and all 107 deck tests passed. No test, denominator or baseline was weakened.
- No new dependencies were installed. The owned preview server and temporary QA window were stopped after inspection. The live progress page remains available separately.

Live checkpoint: https://mark-bank-fix-progress.nextstepuniinfo.chatgpt.site

The temporary checkout was removed after the first review to reclaim disk space; its integration commit and branch were retained. It has since been recreated as a sparse checkout at that same commit for the Accounting follow-up, mounting existing dependencies, source PDFs and figures. Claude’s working checkout remains untouched.

## Accounting reconstruction check

The same combined frame, with only the reviewed Accounting `rows.json` and `source-only.json` replaced by this batch, was inspected in Chrome at 390 × 844 in both themes:

- 2020 Higher Q4(d): the joint milk/lamb claim plus the 0.5-mark loan-interest claim produces 1.5/4. Both joint one-mark blocks remain intact, all four half-mark lines are readable, and the selected ink outline and tick are clear.
- 2022 Ordinary Q7(c): restored bar profit and excess income claims produce 3/34. The ten scheme lines remain readable when wrapping and scrolling. The dark laptop retains the separate question and answer columns, including the corrected subscription calculation.
- 2024 Higher Q8(b)(ii): the five claims produce exactly 13/13 in both themes; closing stock retains its parentheses and the unpriced subtotal has no claim.

The follow-up passes 510 tests across eight files, test type checking and changed-test lint. Accounting source reconciliation passes all 20,820 checks for 70 editions and 1,442 tasks. The type check first caught an optional-property access in the new evidence-based test; the test now narrows that field explicitly. No production merge or full-app acceptance is claimed.

## Second Accounting source batch — visual review pending

2022 Higher Q7(b) and 2023 Higher deferred Q9(a) have now been copied into that same approved-frame harness. Their source regeneration, 517 tests across eight files, test type checking and changed-test lint pass. The deferred cash-budget question and January–June wording were visually inspected at 390 × 844 in both themes. Chrome switched to other active work during the attempted reveal, and the isolated browser host is unavailable; neither answer screen nor its interactions are claimed as reviewed. The owned Vite server was stopped to release the shared heavy slot. The temporary review window was left open rather than risking closure of a different active window. Resume these two answer checks in the retained sparse checkout before final visual acceptance.
