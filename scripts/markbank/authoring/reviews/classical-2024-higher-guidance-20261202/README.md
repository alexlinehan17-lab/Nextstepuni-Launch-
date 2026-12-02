# Classical Studies 2024 Higher: three complete own-task responses

Adds Q1(b), Q7(a) and Q9(b), 28 published marks, to the reviewed 599-card source at 6379618bbbbb8660db2d5fa808049b752242d125 (#478). Canonical output contains 602 cards (275 Higher, 327 Ordinary). Every previous complete authored/runtime object, identity, order, filing, Atlas join and original figure is preserved. These are additions, not subject completion.

All nine original paper/illustration/scheme pages and thirteen final regions were actually viewed. `full-pages.json` and `regions.json` pin source PDFs, pages, coordinates and inspected pixels. `source-records.json` records exact question wording, complete required context, published guidance, selection analysis and the boundary of each own task.

- Q1(b): one ten-mark explanation of one term's contribution. Retains the complete ten-term prior list as neutral context and both original army images, without the prior matching instruction or shuffled definitions. Only 0/4/7/10; all three printed bands retained.
- Q7(a): one three-row/two-column table, six marks. Retains the complete blank original table and fresco. Each name and identifying feature is independently priced at one mark. The paper says “deities” and “god / goddess”; the scheme says “goddess”. Both exact published wordings stay intact. No accepted names, model features or dependencies are invented.
- Q9(b): one twelve-mark evaluation using two examples. Retains the complete Book 6 introduction and Aeneid paragraph. Its reader has two separately clipped regions on PDF11, showing the passage and its own (b), excluding (a)/(c). Complete 1–4, 5–7, 8–10 and 11–12 guidance; no invented 6+6 split.

The 2024 scheme's PDF3 explicitly defines “Zero” as “Zero marks awarded.” The controls support zero; no general zero-award sentence is borrowed from 2025.

`prepare-source.py` and `prepare-regions.py` reproduce review pixels and deliberately reset their inspection flags. The guarded authoring helper rejects uninspected or changed source bytes. `verify.mjs` proves every prior full object, order, asset and Atlas join before updating preservation pins. It also checks the actual public reader region contract (`p`/`r`) and all source/crop hashes. `run-checks.py` records canonical generation, reconciliation, focused tests, types and lint. The mandatory full-deck/curriculum checks run separately against the exact committed source in the complete CI checkout.

Two pre-validation corrections are recorded in `pre-validation-corrections.json`: the scheme extraction places the printed Q9 total before `(b)`, so the helper removes that single asserted layout fragment; the initial Q9 source-binding serialization used `page`/`region` instead of `p`/`r`. The latter was fixed before acceptance, keeping all inspected pixels/coordinates unchanged. Neither issue changed prior cards or published scoring.

All 25 audit categories and CARD-STANDARD section11 are addressed in `audit-categories.json`. Current reconciliation reports 616 of 2599 asks covered, 91 excluded, 1892 open, no orphan or unparsed references; 21 pre-existing stale exclusions remain separately visible. These parser counts do not constitute independent completeness proof.

Independent source review, approved current laptop/phone/light/dark review, final-head CI, main integration and live verification remain pending. The audit-owned generic numeric-only copy dependency remains open. This branch changes no shared renderer or design-system file; #432 and isolated QA branches are not release inputs.

Local validation: 351 tests across nine suites PASS, plus the all-subject Atlas presence check; configured test types and full lint PASS. Every recorded pipeline step succeeded (coverage exit120 explicitly records the still-open subject). See `corrected-exits.jsonl`. The current approved design2cd32a979 is scoped-equivalent for all three criterion cards:26 frame/reader/style files and the numeric assessment block match, with unrelated differences reviewed in `current-design-equivalence.json`. This proof does not replace actual screenshot inspection.

First12-mode browser run46824307213 caught a real Q7 context omission: the printed question replaces the typed stem, but the original crop began below the fresco introduction. Its failure artifact was SHA-verified and actually viewed. The source crop now includes the full introduction, own question and all blank cells, still excluding(b). The corrected crop was re-inspected; a source-bound regression checks intro containment. No published wording/scoring or previous599cards changed. Browser/full-source checks must rerun on the corrected head; the earlier scoped design equivalence is unchanged.

After the crop correction: canonical602/drop0, full integrity and five scoring/source-boundary tests PASS (`context-exits.jsonl`). The351-test/type/lint run above preceded this one-asset correction; final current-head CI and browser replay remain required.
