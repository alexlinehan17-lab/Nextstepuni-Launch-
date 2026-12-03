# Four Classical Studies audit examples

Seven cards are changed from `152d69fa5`: the four named examples and the three
sibling parts which use the same Photograph B. All card and concept IDs, topic
filings, references and totals are retained. The change is part of draft #462.

| Audit example | Source-confirmed change |
| --- | --- |
| `clas-2022-hl-t10ivc` | Remove the answer-paper footer from the question. Bind the complete Photograph I region on Paper X page 7. |
| `clas-2023-hl-q10b` | Keep both complete extracts; add the preceding part for “other” techniques. Move printed Text A/Text B response labels into their assessment components. Restore the complete example line, 1–3 marks for each text, and the explicit rule that terminology is not required. |
| `clas-2021-ol-t8iid` | Keep the correct booklet and page, but open at the full Photograph B instead of the unrelated Photograph A above it. Apply the same binding to (a), (b) and (c). |
| `clas-2022-ol-t3ivb` | Carry the exact preceding part identifying the Battle of Pharsalus. Restore the complete analytical paragraph as one criterion, with its published 10-mark total and the scheme's explicit full-range rule. |

`corrections.json` retains complete before/after cards, exact changed fields and
source provenance. `prepare.py` lifts wording from saved source text; it does not
hand-author questions or scheme answers. The fifteen full source pages were
visually checked on 1 December. Source/image/text hashes are in
`source-pages.json`. Crop coordinates are `[left, top, right, bottom]` PDF
fractions, matching the actual renderer, and retain every edge of the printed
photograph. The original paper remains available separately.

The Text A/Text B component labels come directly from the printed response
areas. Their 0–3 controls assess referenced techniques, not whether the student
copied a term from the examples. The legacy `r-1` yes/no claim alone contributes
no marks; the new component IDs require their own placements. The Pompey
criterion similarly ignores obsolete claims for removed sentence fragments.
Its 0–10 range is supported by the same sitting's explicit full-range direction;
no quality bands or per-sentence awards are invented.

`cl_audit_corrections.py` guards the complete input objects, permits idempotent
reapplication and preserves `coversAsks`. The normal generator applies it last.
The existing passage helper accepts only the complete reviewed later Q10(b)
object, so it cannot silently erase the newly restored preceding-part context.
Five unrelated pre-existing manual generator differences remain preserved.

Reproduce the scoped change and build through the shared heavy queue:

```sh
python3 scripts/markbank/authoring/reviews/classical-corrections-20261130/audit-four/prepare.py
python3 scripts/markbank/authoring/cl_audit_corrections.py scripts/markbank/authored/classical-studies.json
node scripts/markbank/build-deck.mjs scripts/markbank/authored/classical-studies.json
node scripts/markbank/authoring/reviews/classical-corrections-20261130/audit-four/verify.mjs
```

Do not regenerate the entire authored manifest from the old parser: its five
unrelated manual differences must not overwrite live cards. Generated deck
modules are rebuilt, never manually merged.

This is not a declaration that all four examples are fully accepted. The
painting's three-reason 9+8+8 assessment and the sculpture's two developed
10-mark points still need faithful discursive assessment and coherent shared
guidance. Their existing example sentences must not become separately priced
facts. Independent source review, actual source-reader operation, approved-frame
phone/laptop light/dark review and live confirmation remain outstanding. See
`AUDIT-CHECKS.md` for the complete 25-category pass and explicit limits.
