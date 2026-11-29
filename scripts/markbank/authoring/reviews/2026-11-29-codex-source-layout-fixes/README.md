# Two source-layout fixes — prepared, not applied

The original pages were rendered through heavy.sh and inspected on 29 November. Both proposed changes affect **questionText only**. Every ID, concept, answer, mark and other prepared field is unchanged. These belong to Codex’s Russian and Link Modules sittings; the submitted branches remain frozen.

- **LCVP 2020 B1**, paper physical page 10: the PDF prints (i), (ii) in the left column and (iii), (iv) in the right. The current prompt follows row extraction order i, iii, ii, iv. The proposed prompt lists the four exact terms in their numbered order, one per line. The instruction still asks for three terms; no choice becomes another card.
- **Russian 2010 Higher guided writing**, paper physical page 14: eleven English-side list bullets use Wingdings’ private U+F0D8 character, which appears as empty boxes in the app. The proposal replaces those eleven characters with the equivalent Unicode arrowhead ➢ (U+27A2). All question words and their order stay unchanged. A proposed copy of the subject’s 2010 source reader normalizes that glyph when the sitting is regenerated; no shared code is changed.

The live-before, prepared-before and prepared-after files distinguish these two display corrections from the earlier approved Russian answer/mark changes. The native text, exact PDF hashes, font spans and inspected page images accompany them. The LCVP term order also shows a limit of the earlier segmented-literal question check: every term was literal, but their numbered reading order still needed visual inspection. The new order is now recorded explicitly.

Resume after EVENING MERGES LANDED: apply each correction in its own subject/sitting commit, regenerate using the owned reader, and inspect the resulting live component through heavy.sh. The original-source and browser results added below are separate from any live application release.

The proposed Russian source reader has now been executed through heavy.sh. It builds all 43 original-source asks with the same 300 offered marks and matches the exact prepared payload. Only ru-2010-hl-gw questionText differs from the earlier approved input; the other 42 cards are unchanged. No source-reader save function or application write was called. See russian-source-reader-result.json.

The six related prompt repairs now pass 24 real-component browser scenarios, plus four focused Russian scroll-end checks. All twenty distinct retained images were inspected. The initial phone view scrolls for the long Russian prompt; its last line and remaining bullets are verified visible above the fixed reveal button. Full evidence and scope limits are in browser/.
