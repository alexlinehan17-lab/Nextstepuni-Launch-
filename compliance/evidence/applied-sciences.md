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
| 2026-11-29 | 02 Engineering, "Semiconductor Doping": the doping simulator's label under the centre atom | **Corrected a display fault, no word changed.** The label was written in the diagram's markup as `Group {group} \u00b7 {valence}e\u207b`, where a code like `\u00b7` is not turned into its character, so students saw the six characters `\u00b7` where a middle dot (U+00B7) belongs: "Group IV \u00b7 4e\u207b", "Group V \u00b7 5e\u207b", "Group III \u00b7 3e\u207b". Those six characters are now the middle dot itself, so the label reads "Group IV", a middle dot, "4e\u207b". Nothing else in the module changed. | `applied-sciences-protocol-001` (action: corrected) |
| 2026-11-29 | 02 Engineering, "Semiconductor Doping": the same label, the free electron in N-Type, and the PN Junction line | **Corrected a display fault, no word changed** (the owner: "FIX"). Three more codes were written in the simulator's markup and shown as six characters each: `\u207b` after the valence number in the label ("4e\u207b") and inside the free electron's circle in N-Type ("e\u207b"), where a raised minus (U+207B) belongs, as in e⁻ for an electron; and `\u2014` in the line shown once all three states are seen ("electrons fill holes at the boundary \u2014 forming the PN Junction"), where a dash (U+2014) belongs. Each is now the character itself: "Group IV · 4e⁻", "e⁻", "at the boundary — forming". The module was then searched for any other code of this kind shown as text: none is left. Its remaining codes (`\u2192`, `\u2019`, `\u201c`, `\u201d` in the three states' descriptions) sit inside quoted strings, which turn into their characters, so students see the arrow and the quotation marks. | `applied-sciences-protocol-002` (action: corrected) |
