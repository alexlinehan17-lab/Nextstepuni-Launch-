# Independent source review recovered from the interrupted coordinator

Completed source review: 1 December 2026. This is a source-content review, not design acceptance or permission to merge.

| Draft | Exact reviewed head | Source verdict |
| --- | --- | --- |
| #443 Applied Maths | 3a3313d425c1a2f80625d8b827b4828a758295b8 | PASS |
| #445 Mathematics | 63106a8b67817477bbf7bbb2d67fd0eee64813ff | PASS WITH FIXES |
| #453 Construction Studies | 06f2726a8c8f41581a915e7494c3553d4aaed483 | PASS WITH FIXES |

## Scope and evidence

The interrupted independent reader in Claude session c398d715-6800-411d-b5cf-d1d313fe29c9 had inspected the 17 Applied Maths source-page groups and Maths question groups 0–47 and 50. Its original sample and records were recovered unchanged. This continuation visually inspected all 17 Applied Maths instruction regions again; Maths groups 48, 49 and 51–60, plus the four separator failures and the K-definition context; and the Construction visual sample described below. Prior-reader work is attributed, not presented as newly repeated inspection.

Record hashes and exact reviewed Git heads are in checkpoint-validation.json. Original records are in recovered-records/. Source PDF and retained image hashes are in evidence-hashes.json. The deterministic Maths sample has 183 changed cards: 140 glyph-repaired and 43 unrepaired, grouped into 61 source questions. The Construction sample has 160 primary rows; the visual selection covers all 13 glyph-repaired rows, 30 evenly spaced boundary checks, and both unmatched text-layer entries: 41 distinct rows on 43 distinct full pages. Text matching alone is not visual review.

Full snapshot comparisons confirmed the original drafts preserve IDs and marks: Applied Maths has 447 stem-only card changes; Maths has 352 stem-only changes; Construction has 723 contextNote changes on 444 cards, with all 1,310 card identities retained. These counts describe the original drafts, not the small correction branches.

## Applied Maths — PASS for source wording

All 17 distinct changed-paper instruction regions agree with their assigned sentence. Vector arrows over i and j were read visually. The newer papers' introductory “Unless otherwise indicated,” wording is retained where printed. No source-wording correction was identified in this sample. Current approved-design checks remain outstanding.

## Maths — four required corrections

The following stems insert a middle dot between printed lines. The source has no operator at that join. Preserve a line break instead; preserve genuine printed multiplication signs and decimal dots.

| Card | Paper PDF page |
| --- | --- |
| maths-2012-fl-p1-project-q6 | LC003BLP130EV.pdf, 8 |
| maths-2012-ol-p1-project-q5-c | LC003GLP130EV.pdf, 7 |
| maths-2012-ol-p1-project-q7-a | LC003GLP130EV.pdf, 10 |
| maths-2012-ol-p1-project-q7-f | LC003GLP130EV.pdf, 12; opening context on 10 |

Exact before/after strings are in required-fixes.json. The generator and every current stem/figure-description copy must agree after correction. The printed thousands spacing “11 644” is collapsed to “11644” in the six original/project 2012 Higher Q7(d) cards; this is a spacing observation, not a changed numeric value.

The 2010 Higher Paper 2 Q10(b)(v) text stem alone omits the definition of K from preceding part (iv). The unchanged questionFigure was inspected: it includes that complete definition. Consequently this review does not claim the full card lacks K's definition. The source image must remain available in the approved design; equivalent text/alt context is a separate accessibility follow-up.

## Construction — three required restorations

Each omitted bullet was represented in the prior summary and is printed under the same source part. Restore the exact source line to the primary row and its complete-question mirror, with marks unchanged.

| Primary card / row | Required printed bullet | Scheme PDF page |
| --- | --- | --- |
| cons-2012-hl-q5-c / notes | • Hardcore – 15 to 35 mm diameter | LC029ALP000EV.pdf (2012), 9 |
| cons-2013-hl-q4-c / advantage-1 | • Solar power is silent. | LC029ALP000EV.pdf (2013), 9 |
| cons-2018-ol-q2-c / advantage | • Improves the BER rating | LC029GLP000EV.pdf (2018), 6 |

All 13 selected glyph repairs agree visually with print, including the raised 2 in 2025 Higher Q10(b) CO². Do not silently change a printed raised 2 to a chemically conventional subscript. The two failed normalised text matches (2018 Ordinary Q2(c), 2024 Higher Q4(c)) are two-column extraction-order effects; visual inspection resolves their wording correctly.

Boundary and completeness limits remain: 2011 Higher Q3(b) layout-reasons deliberately includes three lines from part (a), as the existing PR discloses. That cross-part choice remains an explicit coordinator decision. Some closing directions (“Any other relevant points/details”) are absent, for example 2013 Higher Q2(a) teamwork and Q5(b) environmental points. Numbered answer rows sometimes carry selected examples rather than the whole published answer set. This sample does not certify complete published answer coverage. The wider 2,047 rows on 786 cards whose prefix precedes “Such as” remain outside #453's recorded scope. 2011 Higher Q10(c)'s MHRV list was checked against both alternative printed Q10 choices; it is not evidence of a wrong-question attachment.

## Release conditions

The correction branches must preserve all non-target card fields, regenerate through the existing deck builder, pass source-lift checks and required preservation/registry/deck tests, and retain every historical coverage measure. Only the affected content fingerprint may change after preservation is proved. Neither draft is accepted visually by this source review: inspect the corrected cards in Claude's current approved Mark Bank laptop and phone design, light and dark. Captures of the old branch frame cannot satisfy that requirement. The Claude coordinator alone merges to main; no merge or deployment is authorised by this report.
