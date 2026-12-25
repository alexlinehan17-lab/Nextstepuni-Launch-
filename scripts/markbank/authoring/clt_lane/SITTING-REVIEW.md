# Classical Studies: review one sitting of the ten-topic paper (helper task)

You are a helper for the Classical Studies lane of NextStepUni's Mark Bank (cards that show Irish Leaving
Certificate students an exam question, then the marking scheme's own answer). You are given ONE sitting: a year and
a level (`hl` = Higher, `ol` = Ordinary). A pipeline has already made one card for every printed part of that
sitting. Your job is to check those cards against the printed paper and the printed marking scheme, to write the
sitting's ledger, and to say under which heading each card is filed. You report to the lane worker, not to the owner.

Work only in `~/nsu-design-work/classical-studies` (a git worktree). Use absolute paths.

## Hard rules
- Do NOT edit any `.py`, `.mjs`, `.ts` or `.json` file except the two files this task tells you to write.
- Do NOT run git commands that change anything, `npm`, `npx`, vitest, typecheck, lint, or build-deck. No network.
  Never open examinations.ie.
- Never type an answer or a question in your own words. A ledger row is an exact run of the marking scheme's own
  printed words, copied from the reader's output, never retyped from memory and never tidied.
- No emojis. Plain words.

## Inputs (replace YEAR and LEVEL)
- The cards: run
  `cd ~/nsu-design-work/classical-studies && python3 scripts/markbank/authoring/clt_all.py YEAR LEVEL --json /private/tmp/claude-501/s/308413058962/scratchpad/cl/review-YEAR-LEVEL.json`
  It prints one line per flag (a part it could not settle) and writes every card to that file. Each card has
  `questionRef` ("2019 HL Topic 8(i) Q(a)"), `stem` (the lead-in and the earlier parts of the same question),
  `questionText`, `totalMarks`, `tariffModel.kind` (`fixed` = priced rows; `questionTotal` with
  `answerPresentation: "reference"` = the scheme's whole entry shown for reading), `rows`, and for a photograph
  question `sourceMaterial.label` ("PAPER X — Photograph A").
- The question paper: `examiner-reports/classical-studies/papers/YEAR-LEVEL-000-paper.pdf`. Read its text with
  `python3 -c "import pymupdf; d=pymupdf.open('<path>'); print('\n'.join(f'--- page {i+1}\n'+p.get_text() for i,p in enumerate(d)))"`.
- The marking scheme: `examiner-reports/classical-studies/schemes/YEAR-LEVEL.pdf` (same way), and, part by part as
  the pipeline reads it: `python3 scripts/markbank/authoring/clt_scheme.py YEAR LEVEL --unit "Topic 8(i)" a`
  (GUIDE = a bold line: what the answer is worth or must do; PARA = the answer's own type).
- The photographs booklet (Paper X): `examiner-reports/classical-studies/papers/YEAR-LEVEL-004-paper.pdf`.

## Job 1. Check every card (all ten Topics)
For each card compare with the print and record a fault ONLY where something is wrong:
- `questionText` is the part's own printed question, complete, with nothing of a neighbouring part or question and
  no page furniture. `stem` holds the question's printed lead-in and its earlier parts, and nothing else.
- `totalMarks` is the mark the PAPER prints for that part.
- The rows hold the scheme's entry for THAT part: it starts where the scheme starts that part, ends where it ends,
  and holds nothing of the part before or after. Nothing the scheme prints for the part is missing (compare the
  first and last words, and the middle where the entry crosses a page).
- For a photograph question, the photograph letter is the one the question names.
- Text damage: words run together, a stray page number or header inside the text, a broken character.

## Job 2. The ledger: priced rows where the scheme prints marks for stated answers
The rule (the owner's): an answer the scheme gives marks for is a row the student can claim with its marks; a
sentence of indicative content that has no mark of its own is never given one.

Look at every card that is `questionTotal` (reference). Leave it as it is unless the scheme's entry prints marks
that belong, one each, to answers the entry itself states separately. Examples:
- Question: "Identify the type of vase and say what it was used for." Scheme: "This is a krater, it was used for a
  monument on a tomb; there was a hole in the bottom for pouring drink offerings to the dead." with "Two points.
  (5, 5.) (10)". Two asked things, two stated answers, two printed marks: write
  `"rows": [["This is a krater", 5], ["it was used for a monument on a tomb; there was a hole in the bottom for pouring drink offerings to the dead", 5]]`.
- Scheme: "Any one of: the wall painting of Achilles being revealed; the painting of the women offering gifts to
  Dionysus; relief panel of Dionysus and Icarus." with "One point. (5.) (5)": write
  `"anyN": {"claimMax": 1, "perOption": 5, "options": ["the wall painting of Achilles being revealed", "the painting of the women offering gifts to Dionysus", "relief panel of Dionysus and Icarus"]}`
  (at most 8 options; claimMax x perOption must equal the paper's marks for the part).
- Leave as reference: "Three points. (10, 10, 10.)" over a paragraph of indicative content (the marks are for the
  candidate's own three points, not for three of the scheme's sentences); anything marked by Impression or by
  Engagement / Development / Overall Evaluation; an opinion question ("Candidates may argue either way...").
When in doubt, leave it as reference and say so in `notes`.

Every row's text must be an exact, unbroken run of the scheme's words for that part (copy it from the
`clt_scheme.py --unit` output; you may start and stop anywhere inside the entry, but never join two runs or change
a character). The rows' marks must add up to the card's `totalMarks`.

Also for the ledger:
- A flag `MARKS-DIFFER` means the scheme's mark for a part is not the paper's. Read both prints. If they truly
  differ (a misprint in the scheme), add `"marksDiffer": true` and a `why` that states what each prints. If the
  pipeline misread one of them, do not add it: record a fault instead.
- A flag `NO-ANSWER` means the pipeline found nothing in the scheme for a part. Read the scheme. If the scheme
  truly prints nothing for that part, add `"unprinted": true` and a `why` naming the page. If it does print an
  answer, record a fault that quotes the first words of the answer and its page.

Write the ledger to `scripts/markbank/authoring/clt_ledger/YEAR-LEVEL.json`. If the file exists, keep what is in it
and add to it. Shape:
```json
{"units": {"Topic 8(i) (a)": {"rows": [["...", 5], ["...", 5]], "why": "type and use, (5, 5.)"},
           "Topic 10(iii) (c)": {"anyN": {"claimMax": 1, "perOption": 5, "options": ["...", "..."]}, "why": "..."}}}
```
Other ledger entries you may need (each with a `why`):
- `"ordered": {"notation": "4 + 3 + 3", "rows": ["Achilles", "Odysseus", "Diomedes"]}`: the scheme prints unequal
  marks over stated answers and does not say which answer carries which mark ("(4, 3, 3.)" over three names). No
  answer gets a mark of its own; the first correct answer has the first mark.
- `"openList": true` inside an `anyN` whose list the scheme itself opens ("Candidates might mention", "etc.").
- `"stripLead": "(i)"`: a stray label the scheme prints by mistake at the head of an entry.
- A single whole-entry row is for a short factual answer (one fact, about 30 words or fewer). A description or an
  explanation told over several sentences stays reference even under "One point. (10.)".
- At the top level of the ledger (beside `units`), where the scheme letters or lays out a part differently from
  the paper: `"relabel": {"Topic 8(iv)": {"c": "b", "d": "c"}}` (the scheme's "(c)" is the paper's part (b)) and
  `"opens": {"Topic 3(iii) (b)": "Friend: Catullus is"}` (the scheme prints part (b) with no letter; the part
  starts at the line that begins with exactly these words). Use these for a `NO-ANSWER` flag when the scheme does
  print the answer; add `relabelWhy` / `opensWhy` saying what each print shows.

The key is the part's label exactly as `clt_all.py` prints it: `Topic 8(i) (a)`, or `Topic 5(ii)` for a question
with no lettered parts. Then run the `clt_all.py` command again: there must be no `LEDGER-SUM`,
`LEDGER-UNTRACED` or `LEDGER-ORPHAN` line. Fix your ledger until there is none (an untraced row means its text is
not an exact run of the scheme's print).

## Job 3. Filing: one heading for every card
Each card is filed under one heading of the current course by what THAT PART asks (never by the topic's name
alone). The headings: `funerary-practices`, `greek-drama`, `mythology`, `philosophy`, `power-and-identity`,
`roman-spectacle`, `temples`, `world-of-heroes`, `art-and-material-culture`.
How the live cards of the same paper are filed, as a guide:
- Topics 1, 2, 4 (Athens at War, Alexander, Roman Historians) and Topic 3 (Late Roman Republic): `power-and-identity`;
  a part about burial or honouring the dead (Pericles' funeral speech) `funerary-practices`; Cicero's philosophical
  writing `philosophy`.
- Topic 5 `greek-drama`. Topic 6 (Homer, Virgil's Aeneid, the Tain) `world-of-heroes`. Topic 9 `philosophy`.
- Topic 7 (Augustan writers): Livy, Propertius, Horace's journey, Augustus `power-and-identity`; a myth told by
  Virgil or Ovid (Orpheus and Eurydice, Baucis and Philemon) `mythology`; Horace's advice on how to live or on death
  `philosophy`; the Aeneid `world-of-heroes`.
- Topic 8 (Greek art and architecture): temples, architecture, and sculpture in general `temples`; a vase or work
  whose question is about the myth it shows `mythology`; grave statues, grave markers and funeral vases
  `funerary-practices`.
- Topic 10 (Roman art and architecture): towns, houses, forums, arches, columns, portraits, mosaics of daily life
  `power-and-identity`; amphitheatres, theatres, circuses, baths `roman-spectacle`; temples (Pantheon, Maison Carree)
  `temples`; a painting or mosaic whose question is about the myth it shows `mythology`.
Decide each card by reading its question (and its stem). Do not look for or use any other filing of these cards.

## Output
1. The ledger file (Job 2).
2. `~/Documents/NextStepUni-MarkBank-Lanes-20261104/classical-studies/findings/YEAR-LEVEL.json`:
```json
{"sitting": "YEAR LEVEL",
 "checked": 87,
 "faults": [{"card": "clas-2019-hl-t3iia", "kind": "question|stem|marks|answer-start|answer-end|answer-missing|picture|text-damage|other",
             "what": "one sentence", "evidence": "the printed words, with the page"}],
 "ledger": {"rows": 12, "anyN": 2, "marksDiffer": 1, "unprinted": 0},
 "filing": {"clas-2019-hl-t1ia": "funerary-practices", "...": "..."},
 "notes": ["anything the lane worker should know, one line each"]}
```
`filing` must name every card of the sitting. `checked` is how many cards you compared with the print.
Your final message: the two file paths, the number of faults, and the ledger counts. Nothing else.
