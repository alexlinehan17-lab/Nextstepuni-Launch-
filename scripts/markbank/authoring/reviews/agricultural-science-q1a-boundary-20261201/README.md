# Agricultural Science Q1(a): portable release handoff

This commit can accompany #442 before #461. It uses the existing question figure and source-reader region contracts; it does not require the audit's inline-question or answer-source UI. Do not copy the full audit or design QA branch into a release.

The original paper's complete Q1(a) and both labelled breed photographs are retained. Q1(b), Q1(c), response boxes and unrelated pages are excluded from the figure and source reader. The unique new figure key leaves sibling cards' shared assets unchanged. The source scheme prints 5+1, and its general instructions award the first value to the first correct response. Either correctly labelled breed therefore earns 5, and both earn 6. The old row keys are retired so a saved claim cannot silently acquire a new price. #442's removal of the invented photograph-description answer note is preserved.

Original paper page 3 and scheme pages 3, 4 and 12 were visually inspected. `review.json` pins both original PDFs, the exact inspected image bytes and region, before/after overlays, and preservation proof. `agricultural_science_q1a_boundary_20261201.py` verifies these and reproduces the image/overlays with `--write`; the normal mode requires byte-identical regeneration. PyMuPDF is required.

Validation on the #442 c8d4a09e4 predecessor:

- 2,549 cards build, zero dropped; only Q1(a) changes. All 2,548 other generated records are byte-identical. All IDs, concepts, references, typed questions, totals and order remain. Ordinary/raw inputs unchanged.
- 512 distinct tests across seven files pass, including the three repository-required suites. The initial sparse checkout lacked source fixtures; after restoring those tracked fixtures, both affected files passed (172 tests). No expectation was weakened.
- Configured `npm run typecheck:test`, targeted ESLint and guarded source replay pass. Type checking was rerun after restoring the tracked functions/landing JSON files omitted from the initial sparse checkout.
- Only Agricultural Science's content hash changes; no coverage denominator changes.

Reader integration: cherry-pick this commit, regenerate the Agricultural Science deck and its scoped content hash against the final source/main head, rerun final-head checks and review in the approved design. This portable commit itself has no live or approved-frame acceptance claim. The audit's separate approved-frame six-card run is evidence for its own later rendering, not automatic acceptance of this portable release.
