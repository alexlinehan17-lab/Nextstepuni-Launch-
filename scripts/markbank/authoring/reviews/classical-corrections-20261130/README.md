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
passed: five files, 270 tests. Lint and application type checking also passed.
After recovering disk space, the full production build passed. The subsequent
full suite completed with 663 passing files, 12,448 passing tests and six skips;
its five failing files had one stale Classical content-fingerprint assertion
and four collection failures caused by missing local Functions dependencies.
After installing the locked dependencies and acknowledging the reviewed content
change, all five failed files plus the correction regression passed: six files,
197 tests. See [recovery-tests.log](recovery-tests.log). The full-suite run is
retained as a failed run, not relabelled as green.

The preservation baseline, every coverage measurement and every other subject
remain unchanged. Only Classical's content fingerprint changed, from
`5329cf932e3d9e7c` to `cb16196bdea4645b`, after verifying all 516 IDs/references
and the unchanged 515 other cards. [content-fingerprint.json](content-fingerprint.json)
records that scoped change. The old paper scope and coverage counts have not
been remeasured and are not evidence of whole-subject completeness.

Native Safari confirmed one four-mark answer row and a 4/4 selection through
accessibility controls. With a temporary local Vite allow-list configuration,
the page-12 source reader cleared its loading state without the earlier worker
error. Visual sign-off remains open: native captures showed the header/footer
but omitted the main card and source modal. No visual acceptance is claimed.
The owned tab and preview server were closed. The integrity report retains
these limitations and the earlier disk-exhaustion failures alongside the
successful recovery logs.

This is one proposed live-card correction, not subject completion. The broader
source review, other card issues, missing 2011 Ordinary scheme and uncarded
tasks remain in PR #460. The coordinator owns merging. Because this changes
live marks to a part tariff printed only in the scheme, release awaits Alex's
confirmation under CARD-STANDARD's live-card marks rule; the standing exception
expressly names marks printed in the paper.
