# A card holds only its own question

Alex's 1 December CARD-STANDARD section 11 was applied to every card in the
28-card correction draft. Five existing photograph bindings already isolate
only the required image. This extension bounds the other 23 attachments to
12 inspected source regions. It changes no question text, scheme row, mark,
tariff, ID, concept, topic or Atlas join.

Complete shared passages, poems, headings and choice instructions remain.
Neighbouring assessed prompts and writing areas are excluded. The Crito card
opens at its own (c), without the Horace passage or (a)/(b). Pompey opens at
(b), without the separate account/death questions. Required prior-part facts
stay as exact source substrings:

- Pompey's battle identification from (a), without its separate “Give an account” command.
- The epic feature referred to in (a), which defines “other” in (b), without the separate “Name” command.

`Context from part (a):` is an explicit app annotation. The following text is
copied exactly from that part, not an invented fact or an answer supplied to
the student. The assessed question itself is unchanged.

| Original source | Cards using the reviewed region |
| --- | --- |
| 2022 ordinary p3 | `clas-2022-ol-t3ivb` |
| 2023 higher p12 | `clas-2023-hl-q10a`, `clas-2023-hl-q10b`, `clas-2023-hl-q10c` |
| 2023 higher p11 | `clas-2023-hl-q9a`, `clas-2023-hl-q9b` |
| 2023 ordinary p12 | `clas-2023-ol-q9a`, `clas-2023-ol-q9c` |
| 2024 ordinary p10 | `clas-2024-ol-q7a`, `clas-2024-ol-q7b` |
| 2024 ordinary p12 | `clas-2024-ol-q8c` |
| 2025 higher p16 | `clas-2025-hl-q11ai`, `clas-2025-hl-q11aii` |
| 2025 higher p5 | `clas-2025-hl-q3a`, `clas-2025-hl-q3c` |
| 2025 higher p6 | `clas-2025-hl-q4a`, `clas-2025-hl-q4b` |
| 2025 higher p8 | `clas-2025-hl-q6a`, `clas-2025-hl-q6b` |
| 2025 higher p10 | `clas-2025-hl-q8a` |
| 2025 ordinary p12 | `clas-2025-ol-q10a`, `clas-2025-ol-q10c`, `clas-2025-ol-q10d` |

`corrections.json` pins complete before/after objects to `7d4f7c02f` and names
the exact changed fields and dependency reason. `regions.json` retains PDF and
render hashes, complete crop text and visual review for all 12 images. All
12 crops were compared with the full source pages. The original full-page
captures remain in `full-stems/`, `crito-context/` and `audit-four/`.

The overlay guards each source identity and changed field, rejects missing,
duplicate or drifted source records, and is idempotent. It deliberately
preserves all unrelated manual scoring fields. The legacy generator applies
it last and retains exactly the five known manual differences; it never
replaces the authored manifest. The generated runtime modules are rebuilt.

`verify.mjs` compares full authored and served objects against the pinned
preceding head: exactly 23 source bindings change and 493 objects remain
identical. Across the complete draft, 28 differ from main and 488 remain
identical. All 516 cards and every mark/answer/identity survive this extension.
The deliberate fingerprint refresh is `cfe044c6c6999bd6`; no coverage count,
source-paper scope, other subject or preservation baseline changes.

Eleven source/scoring regressions and 319 preservation/coverage/curriculum
checks pass after the extension. Configured test types and lint also pass;
the logs and guarded-generator proof are retained in this directory. The complete figure/deck and whole-app checks must
pass on the final remote head; older full-suite results remain historical.

All 25 audit categories remain recorded in `../audit-four/AUDIT-CHECKS.md`,
now with this section 11 follow-up. This proves source boundaries, not source
reader operation or app design. Independent review, current approved-design
phone/laptop/light/dark review and live confirmation remain outstanding. The
painting/sculpture and Crito assessment concerns remain open. No shared UI
or #432 design commit is included, and this work is not yet merged or live.
