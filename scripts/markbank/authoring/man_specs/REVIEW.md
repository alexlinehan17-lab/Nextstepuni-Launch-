# Mandarin source review, 14 December 2026

The ten 2022–2026 sittings contain **703 printed parts**: 376 written and
327 listening. The former census counted 700 because it missed these tasks:

| Sitting | Printed task | Booklet page | Published marks | Cause |
| --- | --- | --- | --- | --- |
| 2022 Higher | Listening Section D, schedule | 7 | 20 | No question number precedes the table |
| 2022 Ordinary | Listening Section D, activities | 7 | 18 | No question number precedes the task |
| 2023 Ordinary | Listening Section E Q1(b) | 8 | 6 | The label uses full-width brackets `（b）` |

Section D retains its unnumbered identity. No question number is invented.
The two 2022 tasks count as one printed part each; their individual answer
cells retain their separate published awards.

## Reading repairs

- 2023 Higher Q2(b): recover the Chinese hidden by the PDF's ActualText.
  Wednesday earns 2; any three of four zoo facts earn 2 each; 游乐场 earns 2.
  The any-three instruction belongs to the middle row only.
- 2023 Higher Q2(c): each price permits 0, 1 or 2 marks, including the
  scheme's separate credit for the number and measure word.
- 2024 Higher Q2(c): three of the four printed body parts earn 1 each.
- 2023 Ordinary Q4(g)(ii)/(iv), and 2022 Ordinary Q4(e)(ii): restore the
  card's own wrapped true/false statement and published True verdict.
- 2023 Ordinary Q3(f): all four character structures earn 1 each.
- 2023 Ordinary Q2(a): month and date earn 3 each.
- Every Ordinary Q1 matching task: each printed Word / Letter row earns
  1 mark; keep the complete picture and word grid before reveal.
- Choice answers use the scheme's printed claim limit and per-answer marks.
  Synonyms within one published option do not become extra choices.
- 2022 Ordinary Q2(b): date and time each permit only 0, 4 or 8 marks.
- 2022 Ordinary Q4(i): three Chinese words and three English meanings
  earn 1 each independently, 6 in total. Q4(g) has a 1-mark open award.

Stable card and concept identifiers are retained. `released-order.json` records
the 245-card order from the 2026–2025 release so reviewed replacements stay
in their existing positions within each sitting. The source review also
removes duplicated instructions and crops each source to its own question,
with the complete necessary passage, drawing, character box or table.
Older specs remain inactive until their sitting is included in `RELEASED`.

## PDF and source differences

Only the 2023 Higher scheme needs `TEXT_IGNORE_ACTUALTEXT`; visible Chinese
is otherwise lost on physical pages 5, 6, 14, 15 and 16. `man_visible.py`
appends those recovered printed rows and cells to the local Markdown evidence.
The other nine schemes were checked for the same fault.

2026 Higher Q4(c) asks for coffee shops other than Italian, but the marking
scheme includes Italian among the accepted options. Preserve the published
option; this is a source inconsistency, not an inferred correction.

2024 Ordinary Q5 lacks a nearby question heading. Its number comes from the
paper's instruction page; retain the printed Section B heading and choices.
Older Ordinary answer maps label printed Q6 as row5. Separate topic maps use
printed Q5/Q6 while preserving the legacy full-paper map and reading entries.

## Listening release condition

Listening specs cover all six sections A–F, preserve section and question
lead-ins, omit hidden white answer-box text and retain the published
wrong-language half-credit rule. The final section ends before the back cover.
Cards remain held until the official recording is in the hosted catalogue.
`MAN_LISTENING=1` is for the held branch only; missing-audio pins are not used.
