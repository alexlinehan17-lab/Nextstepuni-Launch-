# Complete Classical Studies source passages

The generator used `stem[:600]`, cutting 21 existing cards mid-passage. Ten
full original paper pages were visually compared with the complete reader text.
All original 600-character values match the reader's first 600 characters.

| Paper | Cards | PDF page | Complete characters |
| --- | --- | --- | --- |
| 2023 Higher | Q9(a), Q9(b) | [11](2023-hl-paper-11.png) | 972 |
| 2023 Higher | Q10(a), Q10(b), Q10(c) | [12](2023-hl-paper-12.png) | 1,467 |
| 2023 Ordinary | Q9(a), Q9(c) | [12](2023-ol-paper-12.png) | 913 |
| 2024 Ordinary | Q7(a), Q7(b) | [10](2024-ol-paper-10.png) | 693 |
| 2025 Higher | Q3(a), Q3(c) | [5](2025-hl-paper-05.png) | 648 |
| 2025 Higher | Q4(a), Q4(b) | [6](2025-hl-paper-06.png) | 844 |
| 2025 Higher | Q6(a), Q6(b) | [8](2025-hl-paper-08.png) | 607 |
| 2025 Higher | Q8(a) | [10](2025-hl-paper-10.png) | 2,281 |
| 2025 Higher | Q11(a)(i), Q11(a)(ii) | [16](2025-hl-paper-16.png) | 620 |
| 2025 Ordinary | Q10(a), Q10(c), Q10(d) | [12](2025-ol-paper-12.png) | 706 |

The 2025 Higher Q4 page uses two columns. The raw reader placed both headings
before Medea's text. The reviewed stem places “Extract B: Sophocles’ Philoctetes”
after “remain one day.” and before “I know”. No words are changed. This preserves
each extract's identity when the passage is displayed as continuous text.

Paper wording is preserved, including “They fare you well.” in 2023 Higher Q9,
“that day would never return.” in 2023 Higher Q10, and “Extract A is a from…” in
2025 Higher Q4. These are visible source wordings, not silent editorial fixes.

[full-stems.json](full-stems.json) records every changed ID, before/reader/after
text, preserved identity and source/image hashes. [integrity.json](integrity.json)
records the authored/runtime/generator comparison: 21 changes, 495 unchanged
cards and the five existing manual generator differences preserved. Twenty of
the 21 changes are stem-only; Q10(a)'s separate marks correction is documented in
[the parent review](../README.md).

This work does not decide the remaining multi-task card boundaries, fix every
answer-label issue, or establish whole-subject completeness. The source recheck
was performed by the same reader; independent review remains outstanding.
