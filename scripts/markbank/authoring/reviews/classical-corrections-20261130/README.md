# Classical Studies: source passages, audit context and published assessment

Twenty-one existing cards cut their source passage at 600 characters. Restore
all ten complete source passages, including the second extract missing from
2025 Higher Q8(a), and put the two 2025 Higher Q4 column headings beside their
own text. Also correct 2025 Ordinary Q10(a): its character-identification answer
is four marks, not twenty, and its extra row and note belong to Q11(a).

All 516 card IDs, concepts, references and topic headings remain. This draft
now changes 28 complete card objects from main, preserving the other 488.
The original 22-card passage/context correction is extended by seven audit
repairs (Q10(b) is shared by the two sets), detailed in
[audit-four/README.md](audit-four/README.md). These seven preserve every total:
remove a paper footer, open at the correct photograph, restore the prior part
needed to answer a question, and retain published partial assessment and full
scheme qualifications. No shared presentation/scoring code changes.

## Complete source passages

[The passage review](full-stems/README.md) lists all ten source pages and all
21 cards. [full-stems.json](full-stems/full-stems.json) retains each original
600-character stem, full reader output, reviewed replacement, preserved identity,
original PDF hash and review-image hash. Every full page was visually rechecked
on 30 November. This is a same-reader recheck, not independent review.

The legacy generator no longer cuts stems at 600 characters.
`cl_full_stems.py` applies the reviewed column-order correction and checks each
identity and passage before replacing it. It rejects missing, duplicate or
unreviewed inputs and is idempotent. Existing manual scoring is preserved.

## 2025 Ordinary Q10(a)

| Field | Before | After |
| --- | --- | --- |
| Tariff | questionTotal, 20 | fixed, 4 |
| Row r-1 | Medea or Philoctetes; unpriced | Medea or Philoctetes.; 4 |
| Row r-2 | for any valid lines; unpriced | Removed: belongs to Q11(a) |
| Authoring notes | Q11(a)'s 20-mark explanation guidance | Empty |
| Stem | Cut off at “alone, aba” | Full paper text through “Say something to me.” |

The [paper, PDF page 12](paper-12.png) presents a choice of two extracts and
asks for the character in the chosen extract. The [scheme, PDF page 11,
printed page 9](scheme-11.png) says “(a) 4 marks: Medea or Philoctetes.”
These are alternatives for one answer, so they cannot earn 4 + 4 marks.
The paper prints 30 for Q10 as a whole; the four-mark part allocation is in
the scheme. There is no disagreement between the two documents.

[correction.json](correction.json) contains the complete before/after objects,
page text and image hashes, original PDF hashes and source-review provenance
from [PR #460](https://github.com/alexlinehan17-lab/Nextstepuni-Launch-/pull/460).
Both source pages were viewed again before applying the correction.
`cl_source_corrections.py` guards the complete reviewed objects; it also accepts
the exact original object with the now-complete, reviewed passage, allowing the
uncapped generator to apply the separately reviewed marks correction.

## 2024 Ordinary Q8(c): Crito context

The Crito question incorrectly carries the neighbouring Horace Odes 1.11
passage. [The context review](crito-context/README.md) retains the full paper
and scheme pages, exact before/after and source hashes. Remove that unrelated
stem and use the existing original-question reader description for the same
page-12 attachment. The card’s ID, concept, question, reference, marks and
answer rows stay unchanged. Its separate 2+10 scoring repair remains open.

## Reproduction and integrity

Do not regenerate the entire manifest from `cl_all.py`: five pre-existing manual
differences remain between the generator and manifest. They are preserved and
listed in [full-stems/integrity.json](full-stems/integrity.json).

The earlier helpers retain their historical before/after guards. Do not replay
those older source corrections against later boundary-adjusted records. From
`7d4f7c02f`, apply the final source-only overlay, then rebuild:

```sh
python3 scripts/markbank/authoring/cl_boundary_corrections.py scripts/markbank/authored/classical-studies.json
bash /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/heavy.sh node scripts/markbank/build-deck.mjs scripts/markbank/authored/classical-studies.json
node scripts/markbank/authoring/reviews/classical-corrections-20261130/question-boundaries/verify.mjs
```

[The section 11 review](question-boundaries/README.md) records 23 bounded
attachments on 12 fully inspected source regions. The five photograph bindings
already met the new boundary rule. Complete shared passages and required
prior-part facts remain; neighbouring assessed prompts are excluded. The latter
facts are exact source substrings with an explicit app context label, not a
second task. Every question, answer row, total, tariff and identity is unchanged
from the preceding head. Eleven targeted tests pass after this extension;
latest required checks remain separate. Earlier scripts/evidence are pinned
historical proofs, not current-head acceptance.


The rebuild retains 516 cards and drops none. Authored objects, generated card
blocks and before/after legacy-generator output independently agree on the same
28 changed IDs. All reviewed source PDFs and page-image hashes match the review.

Only Classical's content fingerprint changes, from the main-base
`5329cf932e3d9e7c` (one-card revision `cb16196bdea4645b`) to
`cfe044c6c6999bd6` (audit extension `aaec9460b3157233`; preceding head `bd00ac45a662bb5d`; passage-only revision `2b32006008ef72ea`). [content-fingerprint.json](content-fingerprint.json)
records the narrow change. Coverage measurements, stored paper scope, reference
hashes, preservation baseline and every other subject are unchanged.

Those retained historical counts are not current whole-subject coverage. The
build's current parser ledger reports 525/2,599 asks covered, 115 excluded,
1,959 open, zero orphans and 1,072 census flags. That parser output is also not an
independent denominator: PR #460 retains 2,750 first-reader candidate tasks in
32 complete readings, and the 2011 Ordinary scheme remains unresolved.

## Validation and release

The seven-card audit extension passes four regression tests, covering all 16
Text A/B partial-mark combinations, actual reveal/grade interaction, invalid
and obsolete claims, whole-answer Pompey scoring, guarded source corrections
and photograph bindings. The preceding run passed the other 439 tests across
six required/targeted files; its one failed new text lookup was corrected and
all four new tests passed twice, including after the final crop adjustment.
There are 443 unique passing focused tests. Lint and configured test type
checking pass. The final rebuild retains 516 cards and drops none. Complete
runtime/authored comparisons prove exactly seven changes and 509 unchanged
objects from `152d69fa5`, or 28 changes and 488 unchanged from main. All fifteen
full source pages and three source crops have been viewed. The generator
reproduces these repairs while retaining its five pre-existing manual
exceptions; it does not overwrite the authored manifest. Detailed evidence,
initial failures and recovery logs are in `audit-four/`.

Current parser counts are not a completion claim. All 25 audit categories have
an explicit batch disposition in [AUDIT-CHECKS.md](audit-four/AUDIT-CHECKS.md).
The 9+8+8 painting and 10+10 sculpture assessments remain open with the audit
lane's shared scoring work, as does the earlier Crito 2+10 assessment.
Independent source review, actual source-reader operation and current approved
design phone/laptop light/dark acceptance remain outstanding. Prior Safari
accessibility checks are not visual acceptance. The earlier Computer Use
denial applied to the Studyclix URL then open; it has not been retried.

Alex's 1 December ruling permits this terminal to merge its own checked work
and verify it live. Release follows #464, current-main integration and required
checks on the latest head, with the STATUS.md MERGING/MERGED protocol. The design
branch #432 is excluded. Q10(a)'s proposed 20-to-4 correction still needs the
specific live-mark confirmation recorded by CARD-STANDARD: the four-mark part
allocation is printed in the scheme, while the standing exception names marks
printed in the paper. Keep this PR draft until its outstanding checks and
release conditions are satisfied. Neither the subject nor the four audit
examples are claimed fully accepted or live.


2 December paragraph follow-up: `paragraphs/` restores the printed introduction,
Text A and Text B boundaries on the three2023HigherQ10 stems using whitespace
only. The new source helper runs last in the legacy generator and guards exact
before/after source strings. Its current proof supersedes the older boundary
verifier for final-head acceptance, retaining that earlier evidence unchanged.
The shared S5/S16 renderer remains audit-owned; no shared UI/style changed.

##2December analytical-scoring follow-up

`analytical-scoring/` records the original9+8+8painting,10+10sculpture and2+10Crito
allocations. Complete guidance and source evidence are preserved; stable cards
and totals remain. New score keys ignore old fragment ticks. Shared renderer
acceptance remains with#461 and current approved-frame review.
