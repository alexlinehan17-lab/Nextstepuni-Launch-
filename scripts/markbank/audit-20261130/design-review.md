# Audit fixes in the agreed Mark Bank frame — 30 November 2026

Design authority: https://claude.ai/artifact/1yieYFcSvhfh1eJsW3n3au#agreed, with Alex’s later dated rulings. Technical authority remains the Mark Bank card audit. This is a representative component review, not final full-app acceptance or a production release.

## Reconciliation

An isolated checkout at `~/Nextstepuni-MarkBank-Audit-Design-QA-20261130/` combines design/screens `c975e6b7` with audit commit `692cdb1b`. The reviewed local merge is `16bd6efdd10ccb576c89c7cb600b94bf5bca0edb`, retained on local branch `codex/markbank-audit-design-review-20261130`. Claude’s original design checkout and branch were not changed. Eight conflict regions in four files were resolved:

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
