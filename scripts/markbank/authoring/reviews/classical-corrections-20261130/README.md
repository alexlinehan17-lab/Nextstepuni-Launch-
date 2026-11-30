# Classical Studies: complete passages, question context and Q10(a) marks

Twenty-one existing cards cut their source passage at 600 characters. Restore
all ten complete source passages, including the second extract missing from
2025 Higher Q8(a), and put the two 2025 Higher Q4 column headings beside their
own text. Also correct 2025 Ordinary Q10(a): its character-identification answer
is four marks, not twenty, and its extra row and note belong to Q11(a).

All 516 IDs, concepts, references, topic headings and source bindings remain.
Twenty cards change only their stem. Q10(a) changes its stem and the answer and
marks described below. One further card, 2024 Ordinary Q8(c), loses an unrelated
Horace stem and its attachment is correctly described as the original question
page. The other 494 authored and runtime cards are unchanged. No card boundaries
or shared presentation/scoring code change.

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

```sh
python3 scripts/markbank/authoring/cl_source_corrections.py scripts/markbank/authored/classical-studies.json
python3 scripts/markbank/authoring/cl_full_stems.py scripts/markbank/authored/classical-studies.json
python3 scripts/markbank/authoring/cl_context_corrections.py scripts/markbank/authored/classical-studies.json
bash /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/heavy.sh node scripts/markbank/build-deck.mjs scripts/markbank/authored/classical-studies.json
```

The rebuild retains 516 cards and drops none. Authored objects, generated card
blocks and before/after legacy-generator output independently agree on the same
22 changed IDs. All reviewed source PDFs and page-image hashes match the review.

Only Classical's content fingerprint changes, from the main-base
`5329cf932e3d9e7c` (one-card revision `cb16196bdea4645b`) to
`bd00ac45a662bb5d` (passage-only revision `2b32006008ef72ea`). [content-fingerprint.json](content-fingerprint.json)
records the narrow change. Coverage measurements, stored paper scope, reference
hashes, preservation baseline and every other subject are unchanged.

Those retained historical counts are not current whole-subject coverage. The
build's current parser ledger reports 525/2,599 asks covered, 115 excluded,
1,959 open, zero orphans and 1,072 census flags. That parser output is also not an
independent denominator: PR #460 retains 2,750 first-reader candidate tasks in
32 complete readings, and the 2011 Ordinary scheme remains unresolved.

## Validation and release

The preceding 21-passage revision passed 439 required/targeted checks, lint,
both type checks and the production build; all three GitHub workflows also
passed at `0d7551960`. The Crito addition’s initial run
passed 440 checks and failed one DOM text lookup because the app styles the
follow-up instruction in a separate span. That assertion is corrected. Fresh
verification is pending CI: local free disk fell to about 318 MiB, so no further
heavy local checks or 2.5 GiB build were started. The lightweight context-helper
checks pass. Details are in [integrity.json](integrity.json). Tests cover
the actual session reveal and 0/4 or 4/4 scoring, obsolete saved row claims,
complete long passages, correct extract-heading order, and guarded idempotent
restoration which preserves manual scoring.

The previous one-card revision passed 270 targeted/required checks, lint,
application type checking and its recovered production build. Its full suite
had 663 passing files, 12,448 passing tests and six skips; five files failed
because of one changed-content fingerprint assertion and missing local Functions
dependencies. After those causes were addressed, all five failed files plus the
correction regression passed: six files, 197 tests. These historical logs are
retained and are not presented as a fresh full-suite pass for the 21-card change.

Native Safari previously confirmed one four-mark answer row and a 4/4 selection
through accessibility controls. The original source reader cleared loading with
a temporary local Vite allow-list configuration. Visual sign-off is still open:
captures omitted the main card/source modal. Later browser inspection was stopped
by automatic approval review because Computer Use was not allowed on the current
URL. No browser retry or bypass was attempted. The owned preview is stopped.

This is a proposed correction set, not subject completion. The broader boundary
review, other card issues, missing source and uncarded tasks remain in PR #460.
The coordinator owns merging. Because Q10(a)'s marks change to a part tariff
printed only in the scheme, release awaits Alex's confirmation under
CARD-STANDARD's live-card marks rule; the standing exception expressly names
marks printed in the paper. Keep this PR draft pending visual review and release
confirmation.
