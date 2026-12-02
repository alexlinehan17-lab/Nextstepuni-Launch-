# Lithuanian 2025 Higher Q3(c): required source context

The existing task explicitly refers to both preceding texts, but its source reader only offered page 10. The repair adds the complete passages from pages 4 and 7, including their illustrations and attributions. Page 10 is bounded to the task heading, 30-mark total, shared 200-word instruction and option (c); neighbouring options and the section total are excluded.

The original PDF is pinned in source-review.json. All four final crop extents were actually inspected. Coordinates use the renderer's normalised x0/y0/x1/y1 convention. There is no transcription or scoring change.

Canonical generation builds 775 cards with zero drops. verify.mjs compares every authored and runtime object with main723: 774 remain exact, and the sole change to the remaining card is sourceMaterial. IDs, order, prompts, rubric, marks, schemes, taxonomy, manifest and Atlas joins remain exact. The coverage content fingerprint is updated only after this comparison; no count or preservation baseline changes.

Validation: 263 tests across the source regression and three required suites pass. Configured test types pass. The TypeScript regression is linted; repository ESLint ignores verification .mjs files, whose actual execution provides validation. Initial missing sparse fixtures/dependencies and the draft coordinate correction are retained in the session evidence. No whole-subject authoring completion claim is made by this source-only repair. Approved-design four-mode review and final-head CI remain release gates. The design branch and review-only branch never merge with this release.
