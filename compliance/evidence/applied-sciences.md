# Mastering Applied Sciences — evidence dossier

Module id: `applied-sciences-protocol` (`components/AppliedSciencesModule.tsx`), category Subject-Specific
(science). Title: "Mastering Applied Sciences: Your 2026 Project & Exam Guide".

**Review status: not yet reviewed for accreditation.** This module is one of the "Remaining 34"
subject-specific modules in `README.md` (Group B), awaiting the per-subject SEC documents. No claim in it
has been verified here and no source is attached; this file exists so that every change made to the module
is recorded beside it, as `CLAUDE.md` ("Module accreditation & evidence dossier") requires.

## Changes made to the module

| Date | Where | Change | Logged in `data/cutContent.ts` |
|---|---|---|---|
| 2026-11-29 | 02 Engineering, "Semiconductors & Your Project": the doping simulator's label under the centre atom | **Corrected a display fault, no word changed.** The label was written as `Group {group} · {valence}e⁻` in the diagram's markup, where a JavaScript escape is not read, so students saw the six characters `·` instead of a middle dot: "Group IV · 4e⁻", "Group V · 5e⁻", "Group III · 3e⁻". The `·` is now the middle dot itself: "Group IV · 4e⁻". Nothing else in the module changed. | `applied-sciences-protocol-001` (action: corrected) |

Left as it is, for the owner: the same label also shows `⁻` (the code for a superscript minus, "e⁻")
as six characters after the valence number. It was not part of this correction (the instruction named the
`·` codes only) and is listed for a decision.
