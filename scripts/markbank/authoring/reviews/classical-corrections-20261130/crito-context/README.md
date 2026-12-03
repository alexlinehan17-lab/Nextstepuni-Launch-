# 2024 Ordinary Q8(c): Crito context

The printed question asks: “In your opinion, what is Socrates’ key message in
Plato’s Crito? Explain your answer.” The existing card instead starts by telling
the student to read a passage from Horace’s Odes 1.11.

The [complete question page](2024-ol-paper-12.png) shows that the Horace extract
belongs to Q8(a), and provides the “another ode or epode” context for Q8(b).
Q8(c) is the distinct Crito question at the bottom of the page. Its
[scheme entry](2024-ol-scheme-08.png) also identifies a key message and
explanation of Crito, with indicative material about duty, law and justice.

Remove the unrelated Horace stem from `clas-2024-ol-q8c`. Keep the original
question-page attachment on page 12 and describe it as an original question,
using the existing `source-question` type and established reader wording.
The neighbouring Horace cards keep their passage.

[correction.json](correction.json) contains the exact before/after objects,
source PDF/image hashes and provenance from source-review PR #460 at
`ab042fe25e5899d314b31c15b84eed8487697767`. Both full pages were visually
inspected in that source review. This is a same-reader recheck, not independent
review. `cl_context_corrections.py` applies the correction to the legacy
generator and committed manifest. It rejects missing, duplicate or changed
input, preserves `coversAsks`, and is idempotent.

The ID, concept, printed question, reference, topic, total, tariff, answer rows,
notes, original PDF and page number are unchanged. Only the unrelated stem and
source presentation metadata change. The existing answer still needs its
separately reviewed 2+10 rubric treatment; this context repair does not certify
its scoring or whole-subject completeness.

```sh
python3 scripts/markbank/authoring/cl_context_corrections.py scripts/markbank/authored/classical-studies.json
```
