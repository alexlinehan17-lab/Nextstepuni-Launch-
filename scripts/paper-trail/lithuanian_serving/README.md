# Lithuanian answer serving repair — 2 December 2026

Ten completed maps were hidden behind `VAULT_PREFER_ANCHOR_PAPERS`. Six already
match public Storage bytes. Four Higher 2024/2025 EV/IV maps have incompatible
established numbering: 21 shipped full-paper reading parts versus five printed
Topic Atlas questions. Replacing the former with the latter would remove links
and make existing part numbers open unrelated writing tasks.

This release serves separate, committed maps for those contexts. Full-paper
maps retain the 21 reading identities and exact scheme regions, then append
writing tasks as 22–24. Atlas and its focused full-paper reader retain printed
questions 1–5. Additive `topicN` metadata gives the full-paper topic chip and
current-row marker the correct containing question. All other routing remains
unchanged except retiring the ten obsolete Lithuanian paper-only preferences.

The 2025 Irish full-paper map had every reading start at zero. Its 21 corrected
starts come from its own original printed letter markers; English positions
are different. The last old reading endpoint is explicit so appending writing
questions cannot lengthen its crop. The 2025 writing option 3(c) refers to both
earlier texts: both complete original passage pages, with illustrations, are
added before its previous complete question extent in EV and IV. No previous
crop segment, answer region, question wording or scoring allocation is removed.

`publication-preflight.json` pins the ten public legacy maps and eight original
paper/scheme PDFs. `legacy/` retains the four conflicting public maps exactly.
`source-review.json` records actual inspection of 32 source pages in 18 sheets,
including all writing options, their published grids and the corrected starts.
The local source image paths are evidence locations, not runtime dependencies.

Canonical generation, with the pinned originals under `paper-trail-corpus/`:

```sh
python3 scripts/paper-trail/lithuanian_serving/build.py
python3 scripts/paper-trail/lithuanian_serving/build.py --check
```

Regressions in `lithuanianAnswerServing.test.ts` check preservation, complete
question extents, both namespaces, all six already-public maps and unrelated
routes. `paperTrailTopicNumbering.test.tsx` exercises the real Viewer controls
and cross-year current marker for retained parts, new writing and unchanged
normal numbering. Local preview and release evidence is recorded separately
in the shared serving-review directory; a source inspection is not a claim
of production or approved-design acceptance. No Mark Bank cards, scoring,
design styles or production security configuration are changed here.

The separate existing Mark Bank card `lt-2025-hl-b-3-c` also lacks these two
passage pages in its source material. That precise source repair is tracked
in STATUS.md; this answer-map release does not claim to repair that card.
