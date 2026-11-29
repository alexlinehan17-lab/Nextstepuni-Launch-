# Twenty approved asks dropped by the current builder

The actual isolated run built 105 asks and dropped 20. These 20 carry 77 of the approved 463 marks. Both real lane snapshots and all frozen approval/fixture hashes were unchanged. The run stopped at its dropped-card assertion; it did not complete the later field/output verification. This report diagnoses all twenty failures; it does not turn the other 105 into full application or release clearance.

Sixteen asks have the same failure: 44 criterion rows each contain exactly one `parts` entry, while `build-deck.mjs` lines 1471–1479 and `rowPartsReconcile` require at least two. Every sole part has the same maximum and permitted score steps as its parent row. No other condition in that exact parts predicate fails. Their original row labels also pass the current source matcher.

| Ask | Marks | Immediate cause |
|---|---:|---|
| 2025 C2(d), reasons | 3 | Three singleton criterion parts |
| 2025 C4(d), challenges | 3 | Three singleton criterion parts |
| 2025 C4(d), remedies | 6 | Three singleton criterion parts |
| 2026 C2(c), barriers | 3 | Three singleton criterion parts |
| 2026 C2(c), overcoming barriers | 6 | Three singleton criterion parts |
| 2023 B3(i), research types | 2 | Two singleton criterion parts; distinct child label `type` |
| 2023 B3(i), examples | 2 | Two singleton criterion parts; distinct child label `example` |
| 2024 C2(d), reasons | 3 | Three singleton criterion parts |
| 2024 C3(d), issues | 3 | Three singleton criterion parts |
| 2024 C5(c), resources | 3 | Three singleton criterion parts |
| 2024 C5(c), reasons | 3 | Three singleton criterion parts |
| 2019 C5(d), challenges | 3 | Three singleton criterion parts |
| 2022 C5(d), challenges | 6 | Three singleton criterion parts |
| 2022 C5(d), remedies | 3 | Three singleton criterion parts |
| 2018 C1(c), agencies | 2 | Two singleton criterion parts |
| 2018 C1(c), support | 6 | Two singleton criterion parts |

Removing the singleton array is **not merely schema normalization**. The existing SessionScreen checks for `row.parts` directly and renders a labelled component-control group with component claim keys. Removing it switches to the parent criterion's controls and row claim key. All 44 awardable score sets remain equal, but layout, labels and claim identities change. In particular, the two 2023 B3(i) asks have `type`/`example` child labels distinct from their `Primary/Field` and `Secondary/Desk` parent labels. The alternative draft retains those words as literal context text, but this still moves their presentation. Do not call that unchanged approved controls.

Two concrete remedies are therefore separated:

- **Preserve the exact approved payloads and controls:** refer `singleton-standard-proposal.patch` to the shared-code coordinator. It proposes allowing one-or-more parts consistently in the builder and runtime reconciliation predicate. Empty arrays, duplicate IDs, incorrect sums and invalid score steps still fail. The existing rendering/scoring branch already handles one part, but this remains a shared-standard/code decision requiring the coordinator's regression and UI evidence. No shared code was edited here.
- **Flatten the data:** `representation-alternative-16-cards.json` removes the singleton arrays and preserves parent identities, marks, steps, questions, answer pools, notices and context; only the four distinct `type`/`example` label occurrences are copied to the corresponding context. This is an explicit user-facing representation alternative, not an automatic implementation of an exact approved packet. It needs a concrete representation review/approval determination before use.

The other four asks fail literal tracing of row labels, not the parts schema:

| Ask | Approved row label → minimal source-backed draft | Original scheme evidence |
|---|---|---|
| 2023 C4(d), method/explanation, 6 marks | `Method + Explanation of Method` → `Method` on three rows | Physical p16 prints `1 for Method` and `1 for Explanation of Method` separately. Both original one-mark part labels/controls remain. The combined headline is not contiguous scheme text. |
| 2024 C3(d), remedies, 6 marks | `First way to overcome + Second way to overcome` → `2 ways to overcome` on three rows | Physical p10 prints `Challenge/Issue 1m + 2 ways to overcome 1m, 1m`. Both original one-mark parts and the scoped notice remain. |
| 2022 C7(c), reasons, 4 marks | `Four matching reasons` → `Four valid points` | Physical p20 prints `Four valid points` and `4 x 2 marks (1m (way) + 1m (why))`; p21 continues the models. All four one-mark reason controls and matching-preparation guidance remain. |
| 2018 C2(d), career influence, 4 marks | `Describe how your work experience/shadowing…` → `Describe how the work experience/shadowing…` | Physical p13 uses `the`; the paper/question uses `your`. Only the criterion label changes. The question remains exactly as approved from the paper, and both two-mark response controls remain. |

`proposed-source-labels-4-cards.json` changes only those eight row-label fields. Every card/row/part identity, question, heading, model, notice, context, mark and permitted score remains exact. These are source-backed wording amendments to frozen approved payloads; keep the originals immutable and obtain the appropriate exact amendment decision before application. Do not mark a row as `unprinted` or relax provenance to bypass a mismatch.

Small pure checks use the exact extracted parts predicate and the pinned `schemeText.mjs` matcher, without executing the generator. They confirm 16 current parts failures, zero parts failures under the proposed minimum of one, no hidden row-claim failures among those sixteen, and source matches for all four label drafts. The flattening alternatives preserve all 44 numeric score sets. This does not prove whole-generator, saved-response, UI or application behavior; no heavy generator/browser run was started.

Source evidence is attached per card with original PDF hashes and physical pages. Existing images were reopened for scheme 2018 p13, 2022 p20, 2023 p7/p16 and 2024 p10. The 2022 p21 continuation and other relevant source pages were checked from their original PDF text layers; no new render was made and no new full-sitting visual-read claim is made. Prior complete original-page readings remain the source census evidence.

Every approved packet, candidate, active helper, lane and shared source file remains unchanged. Root owns any approval request, shared-code handoff and later isolated rerun.
