# Classical Studies 2025 Ordinary Q10(a)

The live card `clas-2025-ol-q10a` gives a character-identification answer 20
marks, includes a marking row from Q11(a), and truncates the second extract.
The correction gives one answer four marks and restores both complete extracts.
It preserves the ID, concept, question wording, topic, reference and official
source binding. All other 515 authored and generated cards remain unchanged.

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
from [PR #460](https://github.com/alexlinehan17-lab/Nextstepuni-Launch-/pull/460)
at `89a7e20c46d377939d2f37fc9c805800afa455d9`. Both source pages were viewed
again on 30 November before applying this correction.

`cl_source_corrections.py` applies the reviewed replacement to the legacy
generator and can patch the committed manifest in place. It rejects missing,
duplicate or changed input and is idempotent. Do not regenerate the entire
manifest from `cl_all.py`: five other pre-existing manual differences remain
between that generator and the manifest, listed in [integrity.json](integrity.json).

Reproduce the patch and build:

```sh
python3 scripts/markbank/authoring/cl_source_corrections.py scripts/markbank/authored/classical-studies.json
bash /Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/heavy.sh node scripts/markbank/build-deck.mjs scripts/markbank/authored/classical-studies.json
```

The source-correction regression tests exercise the real session: reveal,
one answer, 0/4 or 4/4 scoring, and no credit for a restored obsolete r-2 claim.
The required preservation, curriculum and deck tests plus Classical topic tests
passed: five files, 270 tests. No preservation or coverage baseline changed.
Lint and type checking also passed. The full production build failed with
`ENOSPC` while copying existing public images; its partial output was removed.
The full-suite attempt reported widespread collection failures during disk
exhaustion and was interrupted, not passed. Native Safari confirmed reveal
and 4/4 selection through accessibility controls. Visual sign-off remains open:
the local preview could not serve the shared symlinked PDF worker. These
limitations are recorded in the integrity report and retained logs.

This is one proposed live-card correction, not subject completion. The broader
source review, other card issues, missing 2011 Ordinary scheme and uncarded
tasks remain in PR #460. The coordinator owns merging. Because this changes
live marks to a part tariff printed only in the scheme, release awaits Alex's
confirmation under CARD-STANDARD's live-card marks rule; the standing exception
expressly names marks printed in the paper.
