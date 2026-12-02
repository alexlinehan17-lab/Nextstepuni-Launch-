# Six 2026 Higher responses: twelve published marks

This draft adds Q3(a)'s two-name list and Q3(b)'s complete four-row matching
question, plus four separately priced responses: Q2(a) Feature/Temple (2+2)
and Q4(a) Speaker/Addressee (1+1). The source reading already counts those
four labelled responses separately. Neither identification pair is a matching
grid or an answer-any choice. Q3 remains two whole tasks under section 10c.

The exact source words and independent allocations come from paper PDF pages
4–6, Paper X pages 2–3 and scheme pages 7–8. Sources and page records are in
`../classical-studies-20261130/2026-hl/`; hashes are checked on every authoring
run. Q2/Q4 question clauses are lifted by recorded offsets, with only the exact
shared command “State the name of ” repeated for Q2's second operand. No new
question wording or punctuation is invented. Printed labels distinguish the
references with the existing “Q2(a) — Feature” suffix grammar. The paper's
invisible Wikipedia answer-box hyperlinks are excluded after print inspection.

The full Odyssey extract stays on both Q4 cards, from its original introduction
through the closing quotation mark. No Q4(b) theme question, other answer label
or adjacent assessed ask is included. Each Q2 card retains the complete front
and back views of Image B. The three inline assets and bounded passage reader
have exact PDF regions, hashes and visual findings in `regions.json`.

The approved-design run 46766945787 passed 148 automated cases on the previous
37-card review. Actual screenshot inspection found Q3(b)'s table above the
instruction saying “below”. This revision uses the existing non-solution
`figureKey` slot for the blank matching table after that instruction and keeps
Image C inline through `questionFigureKey`. Neither shared UI code nor styles
change. All descriptions, headings, blank cells and ruled lines remain; the
printed “Sybil” spelling is unchanged. The four revealed names each keep their
own description. Both figures can be enlarged before reveal.

The original source base is #460 at `993682d35afc6770d737c0aa2fd21daec70162fe`.
All 516 prior full authored/runtime objects and Atlas joins remain unchanged.
Against the earlier two-card draft `9e1eb6c9e`, 517 full objects are unchanged;
Q3(b) changes only the displayed figures as specified above. The four further
cards are new. No #462 or #467 card data is silently included in this branch.
`verify.mjs` proves these full-object boundaries before refreshing any count pin.

The current-main extension builds 522 cards (246 Higher, 276 Ordinary), with
zero dropped or unplaced. All 342 checks across six files, configured test types
and lint pass. The first extension run passed 341 of 342 checks; the remaining
check rejected four unsupported reference suffixes. Those were corrected to
the established suffix grammar, not waived. The original failure is retained.
The required full-deck provenance test is queued on exact release 3044ca28b,
using a complete CI asset checkout rather than the intentionally sparse local tree.

Approved-design run 46773935085 passed all 24 cases with zero browser errors
or writes. Its 184 screenshots and 18 four-mode comparisons are retained in the
shared REVIEW directory. `approved-design-second-pass.json` records actual
visual inspection. The repaired table order and selected answers pass that
inspection; tall source/task scrolling, phone grid panning and shared paragraph
separation remain explicit follow-ups before final visual acceptance.

Coverage is a parser measurement, not subject completion. The baseline uses the
current 66-entry, 2,599-leaf scope; its open leaves and census flags remain
explicit in `measurement.json`. Reconciliation exits 120 while work remains.
No other subject's baseline changes. The unsupported temporary references had inflated a local uncommitted measurement to 532; the corrected references measure 529 against the committed 527. Only that temporary record was reset to the committed baseline before fresh reconciliation; no regression override is used. Both records and the refusal log are retained. The Atlas missing-question record removes
only newly represented Q2/Q3/Q4; that whole-question presence test does not
claim the remaining parts have been authored.

All 25 categories and section 11 are recorded in `AUDIT-CHECKS.md`.
Independent review, updated approved-design checks, final-main CI and live
verification remain required. Shared S5/S16 paragraph rendering is also in the
audit lane's review: source-authored breaks must not be collapsed. The previous
QA screenshots and findings are retained under the shared lane directory at
`REVIEW/classical-design-20261201/run-46766945787/`.

Release follows Alex's 1 December own-merge authority and the STATUS.md
MERGING/MERGED sequence. Integrate current main and regenerate instead of
hand-merging generated data. The isolated #432 design QA branch never merges.
