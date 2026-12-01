# Validation of the seven draft additions

- Source/PDF hashes, all 12 retained page images, exact lifted fields, all 516 prior full runtime objects and 516 prior Atlas joins: passed (`integrity.json`). Seven new Atlas joins; zero unplaced.
- Deck build: 523 emitted, zero dropped (`build.log`). Only the seven new Ordinary card objects are added.
- Source authoring `--check`: passed; 516 previous authored objects and filings preserved. Cardlint: 523 cards, clean.
- Four focused test files pass: the new source/scoring regressions, deck invariants, full identity preservation and coverage coupling. The first combined run had 419 passes and one Atlas known-miss failure (`initial-focused-tests.log`).
- That failure identified five formerly missing Atlas questions now reached by the new cards. The official shrink-only writer removed exactly those five Classical entries; every other subject and every card-side miss is unchanged (`atlas-ratchet-refresh.log`). All six Atlas checks then passed (`atlas-tests-final.log`). Across the focused set, all 420 checks now pass.
- The coverage measurement and scoped ratchet write completed, but reconciliation exits 120 because the whole subject still has 1,950 parser-open entries. This is not a complete reconciliation pass (`reconcile.log`). No denominator reduction, orphan growth or lost card was accepted.
- ESLint reports no errors in the new regression test. The review verifier is excluded by the repository’s lint ignore pattern; its executed integrity check passes (`lint.log`).
- No local production build: the Mac is on battery and shared resource limits apply. Full lint/types/build/test CI belongs to the draft PR's exact head; do not infer a green result before observing it.
- Independent source approval and approved-design visual acceptance remain open. Five open example menus still need the shared renderer/scorer change described in README.md; these checks do not certify that missing interaction.
