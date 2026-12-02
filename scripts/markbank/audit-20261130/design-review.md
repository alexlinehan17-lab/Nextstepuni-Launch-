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

## Browser recovery and Business source fixes

Chrome became available again after Alex finished using the laptop. The native app connection was used for this review; Safari produced blank screenshots and is not counted as visual evidence. The same combined frame at `16bd6efd` was overlaid with audit `8be3c8dc` Accounting data and the two Business source repairs in this batch. The Business panel kept Claude’s styles and received only the new reference-list rendering block. Do not copy the audit branch’s older panel styles into the design branch.

- Business 2013 Ordinary Section 1 Q3: all seven entrepreneurship alternatives are readable in plain reference text at 390 × 844 in light and dark. The unrelated Maslow answers are absent. The published 0/4/7/10 controls remain; selections show 4/10 in light and 7/10 in dark with ink outlines and ticks. Examples do not award the whole allocation.
- Business 2023 Higher Section 3 Q8(C): both phone themes show the three complete calculation references. Selecting 4 marks for each indicator gives exactly 12/25 while all chart components remain unclaimed. The source reader opens the complete original PDF page 60, including the priced chart and calculations. The laptop dark view retains separate question and answer columns and readable reference text. The later annotation key is absent from the answer.
- Accounting 2022 Higher Q7(b): the complete fourteen-row answer is readable in both phone themes, including expenses, loss, depreciation and final surplus. Selecting sundry expenses plus surplus gives exactly 3/35 in both themes.
- Accounting 2023 Higher deferred Q9(a): both themes show the restored separate monthly receipts and final June balance. The two June credit-receipt claims give exactly 2/58. The source’s contradictory date heading is explicitly explained; January–June 2024 remains the task period.
- Accounting 2011 Higher Q5(b): the restored long advice block wraps without clipping in both phone themes. Sector and the alternative purpose-for-loan paragraph remain in one five-mark claim; selecting it gives exactly 5/40, not ten. The complete paragraph ending remains visible.

These observations close the previously blocked two Accounting answer checks. They do not establish every device/theme combination, native safe areas, or signed-in application acceptance. The owned preview server was stopped after this review to release the shared heavy slot.

This follow-up is retained at local integration commit `96c112b281a3bc20c4bf4fef1f2621ad08e5f1dd` on `codex/markbank-audit-design-review-20261130`. Its six Business interaction tests pass in the approved frame. The integration patch now also records the Business panel reference block relative to the design base. Audit-branch regression verification covers 876 checks after the targeted answer-inventory rerun; types and changed-file lint pass. These overlapping suites are not added to prior totals.

## Cumulative Business allocation guard

The explicit one-response, one-allocation cumulative-sequence scope contains 209 cards. Their examples now use the same reference treatment, leaving the published score buttons and saved total keys unchanged. Three source spot checks cover equal matching/True-False sequences and the unequal 3+3+2+1+1 sequence. The 2013 Higher Q4 table also now includes its missing fifth statement and removes the table-heading pseudo-answer.

All 893 audit/Business/preservation/inventory checks pass after the targeted fourteen-test answer-inventory rerun. Test type checking and changed-file lint pass. All nine Business interaction tests pass in the approved-frame checkout. Browser review of the new fifth-answer card reached the light-theme revealed answer in the accessibility tree, but another active Chrome workflow changed windows before the screenshot/theme check; no new visual acceptance is claimed for that card. The owned server was stopped, and source work continues.

The cumulative Business follow-up and its nine passing approved-frame interaction tests are retained at `de918253` on the local review branch. The ten subsequent 2016 Ordinary Accounting repairs have source and regression verification; their new answer-screen checks remain open. No new browser acceptance is inferred from those tests.

## Accounting source follow-ups

The approved-frame checkout now retains the 2012 and 2016 Accounting repairs at `ee1eabf5bb4d2fc4390202562440dd93db78798b`. All 69 checks across Accounting source-only assessment, Business reference/scoring interactions and the November audit regression file pass there. The nine 2013 repairs pass their 574-check audit suite and type checking; they still need to be copied into the integration checkout and visually reviewed.

At the latest browser attempt, both Chrome and Safari returned `cgWindowNotFound`; the browser host was unavailable. No new visual acceptance is claimed. Source work continues independently, with the owned preview server stopped.

## Accounting through 2019 and original-issue checks

The isolated agreed-frame checkout retains local integration commit `9f07c9d2863faee4833cbae5280009f757fa1a64` on `codex/markbank-audit-design-review-20261130`, with the complete reviewed Accounting data through audit commit `7967c7b5`, plus the original Mathematics, Applied Maths and Accounting source-reader checks. All 142 tests across `accountingSourceOnly`, `markBankAuditNovember2026` and `appliedMathsAuditSources` pass inside Claude’s frame. `SessionScreen`, `AccountingAssessment`, `SourceMaterialReader` and `BusinessRubricPanel` stayed byte-identical to the retained design integration during this update. The harness also includes the Applied Maths deck for the pending visual checks.

This remains component evidence: the PDF canvas is mocked in these tests, and source regions were separately rendered and visually read. No new browser/device acceptance or signed-in navigation is claimed. The latest browser host is unavailable and native Chrome returns `cgWindowNotFound`; source work continues.

### 2020 source batch in the retained agreed frame

Local integration `a55347a8` contains the data/evidence/test update through audit `3c6219f6`; SessionScreen, AccountingAssessment, SourceMaterialReader and BusinessRubricPanel hashes remain unchanged. All 153 checks across Accounting source-only, November audit and Applied Maths source files pass.

The 2020 Higher Q5(b) shareholder answer was revealed at 390 × 844 in both light and dark. Its be/not-be opening judgment retains the two-mark award; selecting it gives 2/40 in both themes. The screenshot confirms readable text, neutral borders and the agreed selected outline. The accessibility tree exposes all seven complete blocks and separate unpriced Investment Policy guidance. Later-block visual/scroll acceptance was not completed: Chrome changed to another active task between observations. No additional visual success is claimed. The owned Vite process was stopped without closing the other task's window.

### 2021–2024 source batches in the retained agreed frame

Local integration `48959954b9dd881ac6bb30921df100f750281d3b` contains the data/evidence/tests through audit `cc546e34`. All 199 checks across Accounting source-only assessment, November audit and Applied Maths source files pass. The four shared design-component hashes remain unchanged.

Native Chrome exposed the retained Mark Bank review tab, but selecting it did not change the active page, and the next screenshot call timed out. No new visual acceptance is claimed. The owned Vite process was stopped without closing or navigating other tabs. New priced headings, long explanations and source reader/device acceptance remain open.

### Final Accounting, Computer Science and Business source presentation

Local integration `ceeb13445f65c8a629fa4ab9088380955c5e20d4` contains all Accounting repairs through audit `69012382`, plus the two Computer Science and three Business source repairs in this follow-up. All 232 checks across five Accounting, Mathematics, Applied Maths, Computer Science and Business source/interaction files pass in Claude’s retained frame. The Computer Science output block uses the existing `t-readout`, ink and spacing tokens. This seven-line insertion is the only SessionScreen change; AccountingAssessment, SourceMaterialReader and BusinessRubricPanel are unchanged. Apply `printed-output-integration.patch` after the existing integration patch, retaining the design branch’s surrounding styles.

The 2023 Ordinary Q16(a)(ii) question and original eleven-line program are visibly readable in both 390 × 844 phone themes. The restored output preserves its asterisk rows, title, multiplication heading and separate number lines. It has no decorative panel or accent rail. Safari’s accessibility controls open the exact two-page reader, zoom to 125%, reveal only the corrected five-line solution and select the published eight-mark band in both themes. These interactions are **not final visual acceptance**: screenshots after opening/reveal show blank animated content, and the laptop capture does the same. No successful visual source-reader, enlarged-solution or answer review is inferred from the accessibility tree. The owned Vite process was stopped without closing or navigating personal tabs.

Audit checks cover 620 tests across five files; the final source-content fingerprints pass another 167 checks. Test type checking and generator syntax pass. The initial lint command included the intentionally ignored `.mjs` generator and exited on that warning; the final changed-TypeScript-only lint invocation has now passed with no warnings. The original source PDFs and all new crop boundaries were separately rendered and visually read. Card IDs, counts, published task totals, bands and saved marking keys remain unchanged.


### Engineering and Home Economics original issues

Six Engineering and four Home Economics card records have source-verified repairs. Engineering retains the deliberately unlabelled original graph while restoring the missing measured stress/strain table to all three sibling tasks. The source-priced lathe/CAD alternatives and manufacturing-process/component pairs stay exclusive; the photovoltaic headings appear once. Home Economics shows the original answer tables once behind reveal, using the existing SourceMaterialReader, and keeps each row identity, group and published allocation. Internal authoring notes are replaced with student instructions.

The audit branch passes 398 tests across twelve files, configured test type checking and changed-TypeScript lint. Both runtime generators drop zero cards; independent reconciliation finds no open, orphan or unparsed tasks. Home Economics retains its eleven pre-existing census flags. All seventy cards from the four original Home Economics section builders reproduce exactly. Source hash/crop replay passes for both subjects; the full Engineering author reproduces all 2,269 current authored cards exactly after restoring local source PDF mounts. Complete question crops replace redundant diagram bindings, so each printed graph or diagram appears once. A final 42-test Engineering/shared-reader follow-up passes. Initial Engineering generation rejected empty presentation notes; that was corrected and all six cards are present. New test expectations were corrected for printed-question labels, source capitalization, split property claim keys and the visible Practise prefix.

All 48 checks across five new and existing Engineering, Home Economics, Computer Science, Business and shared-reader files pass inside the retained Claude frame. The only shared presentation change is the source-reader reveal guard, including a guard for a primary source with documentKind scheme. Apply answer-reader-integration.patch after printed-output-integration.patch. The frame, SourceMaterialReader and scoring controls keep the agreed styles.

Native Chrome now provides usable visual evidence in a dedicated Mark Bank tab. At 390 × 844 in both themes, the 2018 Higher flooring question is visible, the original question opens at PDF page 9 and zooms to 125%, the exact answer table appears only after reveal, both scheme pages 18–19 load, and the second page includes the complete wood/carpet profiles plus cork, linoleum and concrete. Selecting a four-mark description and one property gives 5/18 in both themes. The scoring controls and paired headings are visually readable without repeated answer pools. Other repaired cards, laptop combinations and signed-in navigation remain open. Safari still produces blank captures of animated content; no pass is inferred from those captures.

### History original issues

Four cards now retain the correct form of evidence and assessment. Picture Y appears by itself with its caption, rather than a two-page attachment containing Picture X and unrelated questions. Ricci’s six published alternatives are separate choices: any three at two marks each, with paintings and engravings one choice. The two ten-mark document-criticism models retain every paragraph and row identity as read-only source guidance; the published quality scales appear only after reveal. Calvin’s scale includes the five-mark cap for using just one document. The existing Early Modern archive alias already resolves the reported source-routing fault.

All 4,943 card identities/references are preserved. The full original author reproduces every card exactly, all eight source hashes and three crops replay, and independent reconciliation has no missing, orphan or unparsed task (eight existing census flags remain). Initial 363 checks across six files pass; the final 87-test History/shared follow-up passes after the phone review caught and corrected a stale “select points” footer. Configured test type checking and changed-TypeScript lint pass. The agreed frame passes 75 distinct checks across four History, stem, essay and Home Economics files; the final 30-test repeat verifies the corrected footer and manual confidence grading.

The 390 × 844 light/dark phone review shows the complete isolated Life cover, plain model paragraphs, and corrected whole-response footer. The deferred quality scale opens successfully in the light-theme original reader. Attempts to continue with the Calvin documents were interrupted by native macOS capture failure -3811; no reader or Ricci scoring visual pass is claimed for that attempt. Laptop and signed-in checks remain open. The dedicated owned Chrome review window was separated from the user’s other tabs. Apply reference-answer-integration.patch after answer-reader-integration.patch; no shared styles changed.


## French source and gap-scoring follow-up — 30 November, 22:44 UTC

Retained QA commit `ab8e9b911bebfc4cfad90fd75f3520cbdf6193db` contains the eight source-reviewed French repairs. All 83 tests across four French source, cloze, writing and session files pass. No shared component or stylesheet changes were needed: the existing task-group headings, criterion controls, shared French guide and inline source reader present the repaired data.

Four full-letter cards retain every printed blank and word-bank item; each of ten independent gaps offers exactly 0, 2 or 3 marks. One message card carries its complete communication guidance once while retaining three five-mark chosen-point controls and the 15-mark language scale. The 2010 gap-5 instruction appears before reveal, with the complete original letter in the reader. Two Higher tasks use source-faithful regions containing their full illustrations/text and word counts without neighbouring tasks.

Native Chrome control timed out twice during review. The preview server was stopped, releasing the shared heavy-work slot. No French phone, laptop, light or dark visual acceptance is claimed; those checks and signed-in navigation remain open. The earlier confirmed History/Home Economics and other visual checks remain valid.


## DCG typed tasks and original drawings — 30 November, 23:14 UTC

Retained QA commit `7206c1a9a66722dac674f6e1ab489fcd8bfc8154` passes 146 checks across six DCG, figure, History/answer-clarity and session files. All 1,284 typed assessed tasks remain visible beside their unchanged full question figures. The 2010 Ordinary C1(c) and 2025 Higher B2(d) cards show the complete original solution on scheme PDF page 18 after reveal; the 2010 solution rotates 90 degrees, and the original Section A contour map retains its 270-degree orientation before reveal. All original row identities, prices and task totals remain. No shared component or stylesheet changes were needed.

Original question, map and scheme pages were visually inspected independently. Component checks verify typed prompts, reveal gating, archive routes, page/orientation, enlargement, original map access and partial/full scoring. Native Chrome could report its current page, but selecting the dedicated review window timed out. These checks are not DCG phone/laptop or theme visual acceptance; those checks remain open.

## Recovery and Construction review — 1 December

The resumed Chrome review of `dcg-2010-ol-c1c` at 390 × 844 confirmed both light/dark themes, the original completed drawing hidden until reveal, its upright enlarged view, and 4/17 partial versus 17/17 full awards. The remaining DCG cases, laptop states and signed-in review remain open.

Local integration `57f30abd404aac61c758236be658bab2c30e0669` adds only the three Construction cards, their evidence and regression tests; shared frame/styles stay unchanged. All 16 Construction source/parts checks pass. Latest design/screens `fac154bc` was fetched: its only Mark Bank changes beyond `c975e6b7` are French line direction and Russian data already present here. A full metadata merge was refused by the review checkout’s deliberate corpus symlinks; no design changes were lost.

Safari accessibility confirms the 2017 typed task and page-5-only reader in light/dark phone harnesses. Its captures show the frame but omit the content (including an opened reader); later native control reports `noWindowsAvailable`. Chrome also reports external user control. These observations are not visual acceptance. The owned preview server was stopped, and source work continued. Construction phone/laptop, light/dark and signed-in review remains required.


## 1 December - Economics source/layout and scoring

Three reviewed Economics records are applied to the retained approved-frame checkout without changing shared components/styles. All nine source-reader, completion-blank, paragraph and scoring interactions pass. Audit validation passes 578 tests in eight files, configured type checking and lint. The 2018 9/4/4 ladder is unchanged; 2011 explanations expose only the source's 0/2/4 steps, preserve row IDs and accept saved full-row claims.

Safari's 390x844 light/dark accessibility trees show the five word-bank choices and three blanks; opening the reader reaches only PDF page 4. Visual acceptance remains open: captured main content is blank despite complete accessibility content, and native capture/input intermittently returns -3811/noWindowsAvailable. No phone image success is inferred from the passing interaction tests. A recovered full laptop capture of Construction 2017 Q9(c) does show its complete original figure, typed task and correct reader control; the remaining Construction views stay open.

Alex's 1 December 21:21 ruling supersedes older coordinator-only release notes: Codex may merge #461 and verify live after #453/#466, #464, current-main regeneration and final-head required checks. The separate design-system PR #432 still needs Alex's say-so.

## Geography source and reciprocal-scoring review — 1 December

Retained QA commit `fb31807b` contains exactly four source-reviewed Geography cards, the factory’s parser-only allocation guidance, source evidence and 13 passing interaction checks. No shared frame or styles changed. The harness now loads only the requested subject instead of every review deck. Original words, totals, criterion IDs and saved SRP keys remain; the published 6//7 text is retained while both valid 7/6 and 6/7 routes work, capped at 13 SRPs total and seven on a single side.

All eight original PDFs and six exact crops were visually inspected independently. Full generation reproduces all 4,641 cards; exactly four complete authored records change. The 2013 matching tables, 2011 world map/legend and 2010 emissions graph appear before answering; task-specific marking guidance appears only after reveal. The scheme prints no model country answer. Its explicit verification notice remains, and the fresh SEC archive recheck failed with unavailable/403 responses, so that original issue is still open.

Native Safari accessibility confirms the 2013 matching prompt and exact PDF-page-3 enlargement in the 390 × 844 light/dark harness. Screenshots still omit the main content, including the open reader. A separate Chrome review window loads the title but shows a blank body. These are not visual passes. Phone/laptop/theme and signed-in acceptance remain required; the owned Vite process was stopped to release the heavy queue.


## Agricultural Science approved-frame runner review — 1 December, 22:55 UTC

QA-only e1170cc2/run46758692268 passed all24 six-card/width/theme combinations and18 source/scoring interactions. The verified artifact contains172 scroll/reader screenshots, zero JavaScript errors and no production writes. Forty-eight before-reveal/final-answer captures were visually inspected in12 contact sheets, plus selected original-size views and the breed-scheme/report source readers. The approved frame, neutral controls, selected states and readable scrollable content remain. Exact report table/keys and own-question crops are present. This QA branch contains the design and MUST NEVER MERGE. Details and image hashes: agricultural-science-design-review.json.

The visual review also identified still-open pre-existing copy on report parts(i)/(ii): the generic orderedSplit explanation suggests unequal answer prices while these rows are unscored. Parts(i)–(iii) also expose extraction/typesetting commentary. These findings remain underS5/S10/T1; layout/source evidence is not full card acceptance or a live-delivery claim. The wider audit and live checks continue.
