# Russian Atlas links: coordinator preview before shared code

29 November 2026. This folder is evidence and a candidate mapping only. No shared code or generated model has been changed for it.

Recommendation: preserve all existing Atlas rows and all card identities, and let the model associate an older parent/duplicate question with its already-filed cards. There are 203 older numeric Atlas rows representing 350 existing cards. Nine other cards need their explicit reviewed Atlas address: the 2011 Higher summary’s retained ID belongs to `c2-1`, and eight retained 2019/2020 listening IDs belong to their first printed part. After the remaining approved 2011 summary split is applied, the other three summary questions have their own cards. Together these account for all 215 question misses and all nine card misses. Do not exclude rows or add duplicate cards.

`legacy-row-links.candidate.json` gives each numeric row, its printed label and original question/scheme pages, and every card’s exact question and source pages. The source-reading records in the parent folder cover all papers. All 350 links overlap their parent row’s scheme pages. Eight parent question starts differ from their later language-awareness page; the boundary note explains each. `canonical-address-corrections.candidate.json` is taken from the reviewed source manifest, retaining card IDs. Refresh the 2011 entry after its approved split.

Proposed shared change, for the coordinator before implementation:

1. In `scripts/atlas-model/cardAtlasAddress.ts`, use a Russian-only explicit override for the nine retained IDs; all other subjects keep the existing branch unchanged.
2. In `scripts/atlas-model/askTopics.ts`, derive an optional Russian question-alias list from the reviewed mapping. An alias references existing card IDs, rather than storing another copy of their topics. Keep each card’s canonical question unchanged. Omit the optional field entirely for other subjects so their generated files stay byte-identical.
3. In `components/PaperTrail/atlasModel.ts`, register alias questions in `asksByQuestion` after canonical records. Reuse the existing ask records; do not overwrite `askById`. This lets an older whole-question row show the same heading and its existing cards, and keeps every card’s current deep link stable.
4. Make the automatic checks verify those actual runtime links, not just credit extra rows in a counter. Assert every alias resolves only to cards in the same subject/year/level/booklet, and test both link directions and headings. Rebuild all model files and show a byte comparison proving every other subject is unchanged.

The shared UI currently only offers the Mark Bank practice link when a question’s parts span several headings (`PartsOnThisTopic`). The coordinator should assess the same-heading question route too; a counter-only credit cannot satisfy the plan’s link in both directions. This preview requests a coordinated model change, not a design restyle.

## Current behavior captured before any change

Eight screenshots use the real SessionScreen and VaultQuestionCard, at 390 and 1440 pixels in light and dark. All eight were visually inspected. `screenshots/results.json` records `atlasLink: null` for `ru-2019-hl-l1`, and an empty ask list for the older 2018 Ordinary Text 1 row, although its seven retrieval cards and language-awareness card already exist. The original paper renders. The Atlas component remains white in dark mode; this is the current component, not a new theme treatment.

The harness deliberately blocks SEC and every recording request, so the visible audio-unavailable state is a test constraint, not evidence that the recording is absent. Matching saved PDFs supply the source renderer. No recording was downloaded. This is a component-level browser reproduction, not a physical device or live-site check.

The coordinator owns the shared model. This candidate is not counted as a fix and the known-miss list is unchanged. Russian sitting replay work can continue independently once the four-sitting PR is landed.

## Full candidate projection

`check-candidate.py` first reproduces the committed baseline exactly: 1,485 cards, nine missing card links and 215 missing question links. It then overlays the approved remaining cards, their ten explicit new filings, seven generated language-part anchors, the nine address corrections and the 203 numeric aliases. The result in `candidate-validation.json` is 1,495 cards covering 1,496 printed asks, and 1,698 Atlas rows, with no missing links in either direction. The shared 2015 listening allocation explains the one-card/two-ask difference.

The projection checks every alias against subject, year, level and booklet, and reuses each canonical record and its heading list. None of the ten newly split cards needs a numeric legacy alias: the seven new language-part rows are created by the existing sitting anchor generator, and the four 2011 summary rows already exist. The retained first-part IDs remain unchanged. This is a read-only data proof for the coordinator, not a runtime implementation or a live-completion claim.
