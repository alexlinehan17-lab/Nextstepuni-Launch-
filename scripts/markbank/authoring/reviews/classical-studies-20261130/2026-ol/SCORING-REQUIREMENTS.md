# 2026 Ordinary: scoring needed for all 41 candidate tasks

This supplements the frozen first reading. It classifies every address in that
reading exactly once; it does not approve the boundaries or establish coverage.
No cards are authored by this file. The paper, illustrations, scheme and original
reading remain unchanged.

| Source scoring | Candidate tasks | Implementation requirement |
| --- | ---: | --- |
| Points or bounded answers | 12 | Published per-answer prices, complete prompts and source material; open-answer guidance still needs R4 review |
| Discrete score steps | 21 | Only the scheme's stated score steps, including its explicit general zero rule |
| 6+4 in any order, with basic partial credit | 2 | Preserve order independence and two-mark basic credit without fixing six marks to a named response |
| Composite essay grids | 6 | Development and overall quality scored separately using the printed allocations |

`authoring-plan.json` gives the exact addresses, source pages, marks, discrete
ladders and original-reading hash. All 41 addresses reconcile with the frozen
reading. The classification comes from re-reading retained scheme text, following
the original full visual reading; it is not an independent second review.

The scheme's PDF page 7 explicitly permits zero for an unattempted or invalid
answer. Q1(d), for example, otherwise offers 6, 11 or 14. It must not acquire
invented intermediate marks. Q9(a) offers 2, 6, 10, 12 or 16, plus the general
zero. The same principle applies to every discrete ladder in the JSON.

Q5(a) and (b), PDF page 8, each have a 6+4 full allocation in any order and a
two-mark basic/very-basic price. Mixed full/basic cases need explicit source
review before coding. Q6(a), PDF page 9, has 4+3+3 for features in any order;
no architectural feature is permanently worth the larger award.

Q11(b), PDF page 11, has two development units, each worth 0, 4, 7 or 10,
and overall quality from 0 to 10. Its printed choice pool remains in the
first-reader record and requires the normal independent boundary/topic check.
The scheme repeats “11bii” in its introductory list; do not silently rewrite
source wording when representing the paper's three options.

Questions 12–16, PDF page 12, use development capped at 30 and quality capped
at 20. The development structures 15+15, 10+10+10 and 8+8+7+7 are indicative.
Do not force every answer into exactly two fifteen-mark units. Keep the
development-unit bands and overall-quality bands distinct.

The current shared generator cannot represent these tasks faithfully by simply
adding Classical Studies to its grid subject list. `spanishGridFault` currently
requires every mark from zero to the maximum and rejects `answerGuide` and
`allocation`. The common panel's unknown-subject fallback says “French”.
Claude owns changes to that generator, scorer and panel. Required changes must
preserve discrete ladders, composite allocations, scheme guidance and the correct
subject label. Do not work around the gate using a misleading subject/type.

Q4(b) stays one true/false card with all three four-mark statements. Q9 needs
both illustration pages 8 and 9. Where the scheme gives only validity criteria
or a price, R4 requires a fresh SEC archive check and retained evidence. If it
still prints no answer, use the exact fixed line “The scheme prints no answer
for this part.” Do not supply an invented or independently composed substitute.
Those tasks remain in scope. Existing cards, Atlas filings and the broader source gaps are
unaffected by this plan.
