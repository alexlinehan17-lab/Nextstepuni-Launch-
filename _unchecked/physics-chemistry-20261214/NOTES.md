## Release-first complete — 2026-12-15 09:58 UTC

Finished work released together in PR597: https://github.com/alexlinehan17-lab/Nextstepuni-Launch-/pull/597. Combined head 3cf12e48a8b9baba451e99cc9d41b52d59755f26; current main effa1741e5 integrated once; normal protected squash f1b2b2dcc85c83e01e46b8556c9cc817455fc551. All required latest-head CI checks passed. Matching main Verify and deploy run 49506183588 passed verify-web, verify-functions, deploy-backend and deploy-hosting. PR595/596 closed as superseded. Only one watcher ran; it exited0. No repeated successful checks or SEC requests.
Mandarin2022, no-award/reference reporting and English printed census are live. Reviewed source/display parity retained, generated outputs rebuilt; no hand-edited card. Local555checks passed; both sparse asset checks were covered by the successful full CI.
PC live preview remains stopped at90ab70798de64a201668c7244c4f01b0b77de357 on NEVERMERGE wip/pc-live-preview-20261215; groups0–3 complete/group4 partial. Source/app/review checkpoints remain preserved. PC2012–13 still needs26third readings; Arabic2016 still needs its five-card check. No held batch was started or bypassed.
Weekly usage96% atcompletion. Codex stops after this finished release. Next owner: Claude's release terminal, once the outstanding source gates are cleared. Exact next step: read this lane's preserved source checkpoints and obtain the missing independent readings before preparing any further release; do not restart the live-fix preview as part of this completed release task. Release proofs/config/status are in release-finished-20261215/; final snapshot record is release-first-final.json below.

## Release-first checkpoint — 2026-12-15 08:35 UTC

Preview cleanly stopped; code branch wip/pc-live-preview-20261215 remains NEVERMERGE at90ab70798de64a201668c7244c4f01b0b77de357; final PC backup pushed4df9ea37d8. No more PC captures/crops/reviews. Groups0–3 complete,group4 partial.
Release terminal combined reviewed595/596/English without hand-editing any card: https://github.com/alexlinehan17-lab/Nextstepuni-Launch-/pull/597, head3cf12e48a8b9baba451e99cc9d41b52d59755f26, base maineffa1741e582f2beee789e56f1cbf26993796ef0. Generated outputs rebuilt once;555localchecks passed;two sparse asset checks require fullCI. Reviewed Mandarin/no-award/English source parity recorded in ../release-finished-20261215/reviewed-source-parity.json.
One watcher release-finished-20261215/release-watch.py owns latest-headCI, normal protected merge and matching backend/hosting deployment. Read release-state.json when it completes; do not duplicate it. On failure inspect the failed job once; no successful-check rerun. Source holds unchanged:PC26thirdreadings,Arabicfive-cardcheck. At98%weeklyusage save/push/next-step/stop under RELEASE-FIRST-20261215.md.
Exact next step: collect this watcher; if live, record release outcome and keep unfinished lanes held. If held, address its named failure only within remaining allowance, otherwise leave a concrete handoff for Claude's next release terminal.

# Physics and Chemistry (LC023) — resume note

Lane: Claude worker launched by the control desk (alexlinehan-75), 8 December 2026. Alex: "Let's give Hebrew and
Physics and Chemistry to this terminal. Get to work". Worktree ~/nsu-design-work/physics-chemistry (sparse; branch
claude/physics-chemistry-20261208 from main 14e40f859). Card id prefix `pc-`, deck id `physics-and-chemistry`.

## Census (the denominator)
`python3 scripts/markbank/authoring/paper_census.py physics-and-chemistry` = **3,550 leaf asks over 32 papers**
(2010-2026, no 2020; the 2022 deferred Higher paper is not yet in the census — see "Deferred").
Two census fixes so far, both gated to this subject: LETTER_RUNS widened to (r) for every P&C sitting (Q1 and Q7
run (a)-(o)/(r)); `_i_is_letter` reads a second inline "(i)" inside the block the letter opens (2026 HL Q7(i)).
Engineering 2010-2020 HL census verified byte-identical under the change.

## Coverage (covered/N) — census N = 3,572 (32 papers 2010-2026; 2022 deferred HL not yet in the census)
N: 3,550 -> 3,560 (2024 HL sub-letters) -> 3,571 (2022 HL paper misprint "5." for Q4(b)) -> 3,572 (2018 OL Q3,
which the census had read into Q2). 2018-2026 leaves are fixed from here on (LIVE).
- LIVE: #564 (10 Dec) 2026 + 2025 = 651; #579 (11 Dec, f231da1e8b, deployed) 2024 + 2023 -> 1,282; #581 (11 Dec,
  592cc5da5a) 2022, 2021, 2019, 2018 -> **2,204 of 3,572**, 2,464 cards, 0 excluded, 0 orphans.
- Drafted, NOT written (ledgers on main via #581): 2017 HL 112/113 (171 cards; Q7(i) waits on F5; the BF₃ card is
  mis-id'd pc-2017-hl-q7-h-i until F5 is fixed), 2017 OL 80/80 (133), 2016 HL 131/132 (166; Q9(d)(iii) waits on F9),
  2016 OL 93/93 (134; 2 TOTAL lines wait on F1). These four -> PR 4 after the Round 5 reader pass.
- Not started: 2015-2010 (12 sittings) and the 2022 deferred HL. Reader drafts after pass 3 e.g. 2010 OL 34/67.
- Known: 2010 HL Q10(e)(ii) census text swallows Q11; 2015 HL Q12(b) "(ii)" line.
- **Filing fault (not fixed):** write_filing's word scoring files many organic-chemistry asks under
  "C | Chemical Equations" ("formula" is one of its words), e.g. pc-2018-hl-q7-m, -n-i, -n-ii, -o; and
  pc-2018-hl-q7-i-2 (acid rain) belongs under Oxides. Fix the scoring (prefer the heading of the card's own syllabus
  node when unambiguous) and re-file; it moves live cards' Atlas headings, so list them in the live-fix PR.

## Plumbing done on the branch (PR 1)
deck.ts DECKS loader; build-deck.mjs SUBJECTS entry; test/markBankDeck.test.ts imports + deckSize rows;
test/markBankServingCounts.test.ts 95 -> 97 decks; atlas model switched on (askTopics.ts MODEL_SUBJECTS) with the
filing written by pc_all.write_filing() on the Atlas's own 28 exam-topic headings (physicsAndChemistryExamTopics
pins 28); test/fixtures/atlasModelKnownMisses.json gains P&C (ATLAS_MISSES_WRITE=1: a newly switched-on subject);
coverage-baseline.json (reconcile.py physics-and-chemistry --baseline write); subjectShowcase.json; pictures
(build.py --subject physics-and-chemistry, then verify.py; the receipt is merged by
physics-chemistry/merge_receipt.py (lanes folder; run from the worktree root) because this Mac's paper store lacks Art 2015 sheets).
Batch-end order: pc_all.py Y L --write (each sitting) -> build-deck -> write_filing -> build-ask-topics ->
ATLAS_MISSES_WRITE=1 vitest atlasModelChecks -> showcase -> landing ask-topics -> pictures build + verify + merge
-> reconcile --baseline write -> tests, typecheck, typecheck:test, lint (no local `npm run build`: disk).

## Pipeline (all mine, all new files)
- pc_scheme.py reads a scheme into units (q, letter, roman, sub): reprint lines, answer lines, mark cells. Two eras:
  2010-2023 (reprint BOLD + tariff "2×3"; answers regular with "…3") and 2024-2026 (reprint regular; answers bold;
  cells "[4+2]"/"(4 + 2)"). Stacked fractions are rebuilt by region_text (a/b). glyphmap-physics-and-chemistry.json
  (derive_glyphs.py --subject) repairs this subject's subset fonts; one survivor hand-settled by looking (U+0D4E = ≈).
- pc_paper.py lifts the question words from the PAPER by matching the scheme's reprint (contiguity-scored).
- pc_cards.py prices rows from the cells (runs across sibling parts, any-N menus, "//" halves, wrapped lines);
  a cell it cannot lay on lines one-to-one across parts becomes ONE questionTotal card at the letter (never split).
- pc_all.py builds cards + the sitting ledger pc_<year>_<level>.py; --write replaces the sitting in
  scripts/markbank/authored/physics-and-chemistry.json, regenerates the scheme .md (extract-scheme.py + an
  appended block of this reader's lines, for the provenance gate) and figures-physics-and-chemistry.json.
- pc_topics.py files each ask under the syllabus outline (curriculum.ts physics-and-chemistry-x-y): the exam-topic
  labels have no heading for sound, waves, Doppler, circular motion, the electron or particle physics.
- Helper brief: HELPER-BRIEF.md in this folder.

## Traps found
- The 2024-2026 schemes set "//" both as route separator (2026 HL Q2(a)(i)) and between two priced halves of one
  line (Q3(a)(i)); the reader splits a single line at "//" only when that gives exactly the cell's addends.
- A non-bold row in an answer area is sometimes an answer (2026 HL Q12(b)(i) "13kg = 13000g [2]"): ledger 'rp'.
- Chemistry subscripts are set as a separate lower row; region_text attaches small type to the nearest full line.
- Paper lift must be contiguous: "Identify compound F." matched inside "Identify a suitable catalyst ... compound F".


## Decisions (recorded 10 Dec 2026)
- **Lift is deterministic** (pc_paper anchors sorted by rarity then reprint order). Check any reader change under
  PYTHONHASHSEED=0 and 1 against the authored deck: repro script logic is in scratchpad/pc/repro.py (copy below).
- **SEC rewording ("SI" vs "S.I.")**: threshold stays 0.85; settle in the sitting ledger with 'question' (a
  token fold broke _text's token-to-text mapping, tried and reverted).
- **Older letters with several separately priced asks and printed subtotals** (2010 HL Q4(a): (6)+(12)+(6)):
  R7 says split where the scheme gives separate marks. Decision: SPLIT, one card per printed subtotal group,
  ids: the letter's plain id first (pc-2010-hl-q4-a), then -2, -3 (as Biology's bio-2024-hl-q14-c-iv / -c-iv-2;
  no 2010-2023 card is live, so no live id moves), refs "2010 HL Q4(a) — <the ask's first words, lifted>" (the
  build keeps an em-dash suffix as a distinct item and reconcile reads the letter).
  BUILT 10 Dec (commit 91bb300266, Sitting._split, 2010-2023 schemes only): a card per subtotal only where every
  printed figure agrees (each reprinted ask has one tariff and they add up in order to the paper's subtotals;
  each row comes from one ask's lines; each ask lifts from the paper on its own). It applies at BOTH levels
  (Ordinary prints more of them): 124 leaves hold 2+ subtotals; 20 letters split into 62 cards; refused letters
  stay one card and print an UNSPLIT line with the reason. Any ledger entry for a letter turns its split off.
  A split card keeps the letter's page picture. RULING (coordinator, 10 Dec evening): where one subtotal group
  holds several asks the scheme prices each with its own tariff, each such ask is its own card (R7; CARD-STANDARD
  5's Biology two-asks-marked-3-each example), never straddling a paper subtotal; fall back to one card per
  subtotal group, then to one card, where the evidence tests fail. Reader pass 3 builds this plus a ledger `split`
  key for units the automatic split refuses. Open: a group whose ask leans on the previous ask ("…cannot
  be deflected by these means?", 2016 OL Q6(b)-5) does not get that ask as its stem yet.
- **An unnumbered ask after the last roman but before the total** is carded with that roman (census files it there).
- **RULINGS 11 Dec (coordinator):** (1) An ask that only points back ("Explain your answer.", "Give a reason for
  your answer.", "Justify…") stays on the card of the ask it explains as its own priced rows, unless the paper prints
  a subtotal between them (pc_all does this since 11 Dec). (2) Romans printed inside one sentence ("Define (i)
  atomic number, (ii) atomic mass") are separate printed parts: one card per roman wherever the scheme's marks lay
  on each roman one to one (its own tariff, or "N×M" with N = the number of romans); otherwise one joint card on
  the printed total, never divided (CARD-STANDARD 5: chem-2020-hl-q4-d-i-ii is the wrongly bundled example).
  Confirmed on pass 4's questions (11 Dec): a short item whose two romans carry "…3" each is two 3-mark cards
  (2021 HL Q7(a), 2022 HL Q1(b): each answer line prints its own …3); asks printed after inline romans stay with the
  last roman where the census counts the romans, at the letter where the census holds the letter whole; a tariff
  printed over asks carded in different places uses the ledger key 'shared' (2018 OL Q6(c)); where two printed
  figures disagree, the card follows the tariff and its note quotes both (2019 OL Q12(c), CARD-STANDARD 10i).
- Ledger keys added by passes 3-4 (see scratchpad r3/ and r4/progress.md): split, groups, 'split': 'asks', unit,
  roman, at, shared; stem and groups work on joint parts.
- Era A reader (helper, 9 Dec): 2023 HL 154/169, 2023 OL 127/146, 2021 HL 141/148, 2016 HL 117/132,
  2013 OL 55/68, 2010 HL 71/84 drafted before ledgers; 88 PROBLEM lines in those six (21 shared cell vs parts'
  tariffs, 17 rows not matching tariff, 15 reprint not found, 9 romans printed twice, 6 unreadable cell,
  5 lines with no mark, 4 further ask after the total, 3 shared-card part with no words, 3 singles).
- 2024 HL: helper C died mid-run (API timeout 9 Dec); its partial ledger is pc_2024_hl.py (untracked) — check it
  with pc_all.py 2024 hl before redoing.
- 10 Dec (second worker): ledgers for 2024 HL/OL and 2023 HL/OL drafted by four check-mode helpers (committed on
  branch claude/pc-2024-20261210). They found ~35 reader defects, listed in READER-DEFECTS-20261210.md (this
  folder) with examples; reader pass 1 (census sub-letters, newer layout, pc_paper, pc_all) then pass 2 (older
  layout) fix them before any more ledgers are written, because a reader fix shifts the answer-line numbers that
  ledgers name.
- Reader pass 1 (10 Dec, commit 24394b1f48): census 3,550 -> **3,560** (2024 HL sub-letters inside romans now
  read as the roman's words: 161 -> 171 leaves; 2024 OL Q12(b)(iv) replaces a false Q12(c)(iv)). 2023 HL 169/169,
  2023 OL 146/146, 2024 HL 171/171, 2024 OL 145/145 in check mode. New ledger keys: `words` (a joint card's words
  without dissolving the joint), `glue: False`, `stem` (a card's whole stem, each piece lifted at 95%+), and a
  sitting-level `TOTALS` (a known paper-vs-scheme total mismatch becomes a NOTED line; say it on the card too,
  CARD-STANDARD 10f: 2023 OL Q10(a) paper (36), scheme 30).
- **HELD live-card fixes (LIVE_YEARS in pc_paper.py):** pass 1's lift and lead-in fixes (A4, A5/A7, A6, P2, the
  lead-in dedupe, the caption trim) are switched OFF for 2025 and 2026, because turned on they change 75 live
  cards (list: scratchpad r1/live-ungated.txt; copy kept in this folder as live-ungated-20261210.txt). Several are
  real faults now live: 2025 OL Q9(b)(ii) "the inert ‐ + electrodes"; a lead-in printed twice on 2026 OL
  Q5(a)(iv), 2025 HL Q11(a)(iv), 2025 OL Q10(c)(iii); equations glued into the ask on 2025 HL Q12(c)(i),
  Q9(c)(iv), 2026 OL Q9(a)(iii); 2026 HL Q7(m) and 2026 OL Q7(l) have picture: True but no page. Plan: a
  separate live-card fix PR under the standing rulings (ids, conceptIds, marks unchanged; every changed card
  listed before/after with its page; coordinator review), never mixed into a coverage PR (R11: no live card
  changes in a coverage merge).
- **Live display fix (10 Dec, in PR 2):** the app treats a question figure as the printed ask and HIDES the typed
  question unless `includesPrompt: false` (SessionScreen.tsx ~3090). Every pc_all paper crop (qfigure) is a figure,
  so pc_all now sets `questionFigureIncludesPrompt: False` (ledger qfigure 'prompt': True for a crop that prints the
  whole ask). 15 live cards showed a figure and no question (e.g. pc-2026-hl-q4-b-iv); only that field changes.
- **Six-row cap (test/markBankDeck "structural caps", MAX_ROWS 6):** where routes take a card past six rows,
  pc_all._rows joins the LAST routes' rows into one row each (scheme lines side by side, printed marks summed, a note
  giving the split); the first route keeps its split (2023 HL Q2(a)(ii), Q2(b)(v), Q5(b)(i)).
- **Picture cuts:** test/markBankPicturesOnCard requires every hole < 25% of its region; restructure into separate
  pieces (figure as its own piece) rather than splitting holes. 25 pc- hand cuts in page-choices.json so far.
- Local test runs in this sparse worktree fail for OTHER subjects (their figure files are not on disk); judge only
  physics-and-chemistry lines and the structural-caps test.
- Dark mode checked 10 Dec on the live 2025/2026 sample (PC1's 11 cards, laptop + phone): looks right (white
  printed pictures on the dark page, thin-line boxes, scheme drawings only after the reveal). Tool:
  tools/card-photos with `CARD_THEME=dark CHROME_BIN=<playwright headless_shell> python3 card_photos.py PCDARK
  after --builds pc --workers 1` (CARD_THEME added to card_photos.py 10 Dec). Cosmetic, live: 2026 HL Q12(a)
  rows end in the scheme's separators ("… remove //", "positive ion formed /").

## Worker 3 (12 Dec 2026, launched by alexlinehan-75) — state as it goes
- Branch claude/pc-2016-2017-20261212 (from main 592cc5da5a); WIP pushes to wip/pc-2016-2017-20261212.
- Reader pass 6 (commit f7cd5cc53c): F1 (ledger LETTERS), F2 (CLOSE_OPEN "according"), F3 (a lower-case line under a
  short line is a new answer, 2010-2017), F5 (2017 HL Q7(i) the letter), F6/F10 (a lift may open on "½"), F7 (romans
  that are only question words share the closing), F8 (regular-type tariff beside a bold ask; a further ask's lines
  after a closing are lines; 'any' options may read another part's line {'unit','line'}; comma-ended closings), F9
  (a page number is never a decimal's whole part), F11 (paper.py INLINE_SENTENCE_MARKERS 2016 HL), F12 (joint rows
  lose a trailing "//", 2010-2017), a level "=" between fractions read as "=" (2010-2017). F4 (CambriaMath bold
  digits) left per sitting (ledger GLYPHS): each sitting's subset differs. Repro 2016-2026: scratchpad r6/repro.py.
- Census convention (12 Dec): romans inside ONE sentence of a letter the census holds whole stay one leaf (cards per
  roman via the ledger's 'roman'); romans on lines of their own, or a run the census read only in part, are leaves.
  Census repairs 2014 HL/OL, 2015 HL/OL (commit 90026c9ed0): N 3,575 -> 3,596.
- Phase-1 census audits (CENSUS-AUDIT-TASK.md) then ledgers (LEDGER-NOTES-R6.md) for 2015/2014 by four helpers.
- Cut review by helpers (CUT-HELPER-TASK.md, tools in scratchpad cuts3/).
- 12 Dec ~05:00: PR 4 content committed e490ad50d6 on claude/pc-2016-2017-20261212 (also pushed as
  wip/pc-2016-2017-20261212): 2017/2016 written, 89 hand cuts, 25 crop fixes, residue for 4 cards, 5 re-filings,
  17 StudyClix pins; P&C test lines clean locally (other subjects fail in this sparse tree, as always); typecheck and
  lint passed. Battery was 17% (on battery): photograph sample PC4 (tools/card-photos/samples/PC4.json) NOT taken yet.
- 2014/2015 ledgers drafted by helpers (untracked pc_2014_hl.py, pc_2014_ol.py, pc_2015_hl.py, pc_2015_ol.py). Open
  for reader pass 7: 2015 HL Q6(a)(i)-(iii) needs a joint card ("first two correct describe and explain pairs 2×6,
  …3 for remainder", max 5×3): plan = 'any' per-line dict taking a list of lines + split group 'span'; 2014 OL
  TOTAL Q2 is check_census counting "(12)" twice (E1 stem cut: skip a leading printed mark); 2015 OL duplicate split
  names (first 8 words) Q4(b); 'any' rows taking a 'note'. 2014 HL report still to come.

- 12 Dec 05:21 UTC: **#582 MERGED** (04b9f8187b): 2017+2016 live -> 2,625 of 3,596. STATUS line posted.
- PR 5 branch claude/pc-2014-2015-20261212 (from 04b9f8187b): reader pass 7 + 2015/2014 ledgers committed dacfd9df40
  (also wip/pc-2014-2015-ledgers); census 3,601 (2012/2013 repairs). 2015/2014 written (build: 3,647 built, dropped
  0). Known, left: 2014 HL Q6(d)(ii) holds the radon-damage ask with (ii) (3 + any-one 6) because the scheme's 3×3
  sits on (i); 2014 HL Q7(j) shows its page (lift drops "+.").
- 2013/2012 ledgers being written by helpers (2013hl a2da20c7eed4e12bc, 2013ol a4c6ae0da05362745, 2012hl
  a34f9b2ac56db6cf7, 2012ol a7bd08d3ae64e7ddf). New LETTERS forms for them: {4: {'b': None}} (2012 HL Q4),
  {11: {'g2': 'h'}} (2013 HL Q11's second "(g)").

- 05:55 UTC, battery 10%: everything is pushed to wip/pc-2014-2015-ledgers (3b39729062: PR5 branch + check_census
  fix + draft 2012/2013 ledgers). To resume PR 5: merge the cut proposals (scratchpad cuts3/proposals/2014-*.json,
  2015-*.json, script as for 2016/2017: regions+why into page-choices.json, indent 2) and apply each cut helper's
  crop-rect fixes to the ledgers; --write the four; batch_end.sh; verify; merge_receipt; reconcile --baseline write;
  tests (P&C lines); remove unused 2014/2015 PNGs from the commit (git rm the ones no card names); PR; merge.

## Worker 4 (14 Dec 2026, Fable 5.2, launched by the coordinator alexlinehan-0c) — state as it goes
- Survived the 12 Dec battery death: branch claude/pc-2014-2015-20261212 at 7a16af7cf4; untracked ledgers pc_2012_hl.py,
  pc_2013_hl.py, pc_2013_ol.py (= snapshot d998964b0b on wip/pc-2014-2015-ledgers; c9ab671816 never reached the remote);
  NO pc_2012_ol.py (redone by a helper, 14 Dec). The old scratch folder was wiped: the cut tool snap.py (edge snap and
  --check) was lost and is rewritten as cuts-20261212/cutsnap.py (copy it to <scratch>/cuts3/snap.py beside draw.py,
  pg.py, zoom.py; make cuts3/authored.json with `node scripts/markbank/pictures/dump-runtime.mjs <path> authored`
  through heavy.sh; pg.py with --file wants a dummy id first: `pg.py x 7 --file <pdf>`). New tools there: pngsheet.py
  (contact sheets of a sitting's ledger crops), usnap.py (the reader's ledger-free reading of every sitting, to prove a
  reader change moved no other sitting's answer lines). Scratch this session: /private/tmp/claude-501/s/308413058962/scratchpad/pc
  (wiped by a reboot; helper task files point at it).
- PR 5 (2015 + 2014): batch end run, verify clean for pc-, receipt merged, 47 cuts and 140 ledger crops all drawn and
  looked at (one crop widened: 2015 OL Q6(b) sentence lost its full stop; 2015 OL Q7(g) now shows Figure 15, whose label
  "limewater turns milky" the ask leans on: ledger picture True + hand cut); 6 residue reasons (Figure 13 on two 2015 HL
  Q11(b) parts, the unmarked thermometer on four 2015 OL Q4(b) asks); StudyClix: 12 differences read, two asks re-filed
  by reading (2015 HL Q3(c)-2, -3 infrared -> Light, Waves and Particles; FILING_READ), the rest pinned.
- Census audits 2010 HL/OL, 2011 HL/OL done by helpers and repaired (commit 015c3788af): N 3,601 -> **3,626**
  (2010 HL 86, 2010 OL 75, 2011 HL 84, 2011 OL 65). 2011 HL Q3(b) prints no ask and no mark (a lettered lead-in to
  (c)-(e)): dropped from the census by an asserted repair in paper_census.census_merged; its words are the stem of
  (c)-(e)'s cards. 2011 HL pp6-7 are strip-set pages (STRIP_SET_PAGES).
- Reader pass 8 (pc_scheme.py, 14 Dec; only 2010 OL's reading moved, proved with usnap.py, repro 2014-2026 TOTAL DIFF 0
  under seeds 0 and 1): QHEAD reads "Question7" (no space; 2010 OL p13); a bold tariff alone on its row and flush right
  ("2×6" at x 470, 2010 OL p17) is the tariff, not a reprint line. 2010 OL draft went 47 cards 35/67 -> 65 cards 58/75.
- Ledger helpers running (phase 2): 2012 OL, 2011 HL, 2011 OL, 2010 HL. 2010 OL waits for a free slot (its audit lists
  about a dozen scheme-side faults for the ledger or a further reader pass: inline romans welded after "Calculate:",
  bold answer lines read as reprint, Q9(a) cells set a line low).

- **HANDOFF 19:12 UTC, 14 Dec: Claude's weekly usage is running out; Alex is handing the lane to a Codex terminal.**
  The prompt for Codex is ../codex-handoff-2026-12-14/physics-chemistry.md (state, order, commands, traps).
  PUSHED: branch claude/pc-2014-2015-20261212 at 305d9dd006 (PR 5 complete bar typecheck/lint result, photographs,
  the pull request itself, merge, STATUS line). Snapshot wip/pc-2010-2013-ledgers-20261214 at 9af2e9bb02 = the eight
  2010-2013 ledgers + 342 crop PNGs (untracked in the worktree on purpose). main still 04b9f8187b.
  PR 5 checks done after the last notes: batch end re-run clean; repro seeds 0/1 TOTAL DIFF 0; no live card block
  changed vs main (573 added); tests show no physics-and-chemistry line (37 failures are other subjects' missing files);
  StudyClix fixture: only this subject's list changed (46 -> 57); Atlas known misses 144 -> 96.
  2012 OL ledger DONE by its helper (131 cards, 81/81, 0/0/0); read by the worker (Q1-Q12): sound. Its open point:
  Q7(k) scheme misprint (QUESTION FOR ALEX, default = as printed with the note).
  Reader pass 9 APPLIED 19:19 in the worktree only (uncommitted pc_scheme.py; on snapshot 6cdc5562da; keep it OUT of
  #586; repro seeds 0/1 still to run with it): reader-pass9-joiner.patch here (2011 HL pp6-7 joiner: digits, -0.2 overlap, no join onto a
  chunk that opens on a space, closing punctuation); trial over all papers 2010-2023 changes only those four lines and
  the 2011 OL cover line (cuts-20261212/segdiff.py). Helpers still writing 2011 HL, 2011 OL, 2010 HL, 2010 OL.
  PR 5 IS OPEN: #586 (19:15 UTC, from 305d9dd006). Local typecheck rc 0.
  EXACT NEXT STEP: read tct.log/lint.log (or re-run), photograph PC5 (PC5.json here), one light watcher on #586
  (`gh pr checks 586 --watch --interval 60`), squash-merge on verify-web + verify-functions + analyse, confirm
  "Verify and deploy" on main, MERGED line at the top of STATUS.md (2,979 of 3,626).

- **STOPPED 19:13 UTC, 14 Dec, on Alex's word (relayed by the coordinator): all work ended; the lane goes to Codex.**
  (Clock note: the times written in the bullet above were guessed a few minutes fast; this one is read from `date -u`.)
  FINAL STATE: PR #586 open from 305d9dd006 (2015 + 2014; 2,979 of 3,626); at 19:12 verify-functions had passed and
  verify-web, analyse and three others were still running; not watched since. Local typecheck passed; local
  typecheck:test and lint were stopped unfinished; the PC5 photographs were NOT taken (samples PC5.json, PC5DARK.json).
  Snapshot wip/pc-2010-2013-ledgers-20261214 at b0e20b9abf = the whole working copy beyond #586: eight ledgers
  (2012/2013 four at 0/0/0; 2011 HL ~Q8-9, 2011 OL at Q5, 2010 HL at Q3-5, 2010 OL just begun: all four UNCHECKED,
  helpers were stopped mid-edit, every file parses), 366 crop PNGs, and reader pass 9 in pc_scheme.py (repro seeds 0/1
  TOTAL DIFF 0 for 2014-2026; its effect on the 2010-2013 drafts not compared). Nothing is unpushed.
  The full handoff for Codex: ../codex-handoff-2026-12-14/physics-chemistry.md. NEXT: `gh pr checks 586` once; if
  green, photographs, squash-merge, confirm deploy, MERGED line; then PR 6 (2013 + 2012).
  QUESTION FOR ALEX not yet posted to STATUS.md: 2012 OL Q7(k) scheme misprint (default: as printed, with the note).

## Next step (for whoever resumes)
0. STATE 12 Dec ~06:05 UTC (worker 3; Mac on battery ~8%, may die). LIVE: 2,625 of 3,596 (#582 merged 04b9f8187b;
   its deploy run was still in progress at 06:00: confirm it succeeded with `gh run list --branch main --limit 1`).
   Census N is now 3,601 on the PR 5 branch (2012/2013 repairs in paper.py).
   SNAPSHOT: branch wip/pc-2014-2015-ledgers (6819ae0b50) = PR 5 branch claude/pc-2014-2015-20261212 (local commits
   dacfd9df40 reader pass 7 + 2015/2014 ledgers, 3e272aa2c4 2015/2014 written + batch end, not cuts) plus every
   reader/ledger file as of 06:00 (check_census first-run fix; crop fixes for 2014 HL/OL and 2015 OL applied;
   ledgers 2012 HL and 2013 OL finished, 2013 HL and 2012 OL nearly finished by helpers).
   PERSISTENT COPIES (scratchpad /private/tmp is wiped by a reboot): cuts-20261212/ in this folder holds the cut
   proposals for 2014-2017, the review tools (draw.py, snap.py, pg.py, zoom.py, repro.py, chk.sh ...) and
   PENDING-CROP-FIXES-2015-HL.md (16 crop rects still to apply to pc_2015_hl.py, plus typed-text notes).
   UPDATE 06:12: final snapshot d998964b0b on wip/pc-2014-2015-ledgers (2012 HL, 2013 HL, 2013 OL ledgers 0/0/0;
   2012 OL ledger was still being written by its helper, NOT on the snapshot (if the Mac survived, look for an
   untracked scripts/markbank/authoring/pc_2012_ol.py and run `pc_all.py 2012 ol` before redoing it): redo it from CENSUS-AUDIT-TASK.md's
   phase 2 with the 2012 OL census decision (Q2(i)-(v) leaves, 81 leaves; Q12(a) first run 'at' the letter)).
   #582 deploy ("Verify and deploy" on 04b9f8187b) SUCCEEDED (06:15 UTC): live.
   UPDATE 06:15: steps (1)-(3) below are DONE and committed as 7a16af7cf4 on claude/pc-2014-2015-20261212 (snapshot
   c9ab671816 on wip/pc-2014-2015-ledgers adds the 2012/2013 ledgers). Resume at (4).
   TO FINISH PR 5 (2015 + 2014): (1) apply PENDING-CROP-FIXES-2015-HL.md; (2) merge cuts-20261212/2014-hl.json,
   2014-ol.json, 2015-hl.json, 2015-ol.json into scripts/markbank/pictures/page-choices.json (regions + why; json
   indent 2, ensure_ascii False, trailing newline); (3) `pc_all.py Y L --write` for 2015/2014 HL/OL (must print 0
   PROBLEM/UNCOVERED/TOTAL), build-deck "dropped 0"; (4) batch_end.sh, then verify.py must show no pc- neighbour,
   merge_receipt.py, `reconcile.py physics-and-chemistry --baseline write`; (5) tests via heavy.sh (P&C lines only;
   expect StudyClix differences for 2014/2015 to read and pin as done for #582 with STUDYCLIX_MODEL_DIFFERENCES_WRITE=1
   STUDYCLIX_MODEL_REFILED=physics-and-chemistry, and residue.json entries for "nothing" picture faults); typecheck,
   lint; (6) git rm the unused 2014/2015 PNGs (no card names them) from the branch; delete the 2012/2013 ledgers from
   the PR (they go in PR 6); repro 2016-2026 under seeds 0 and 1 must be TOTAL DIFF 0; (7) PR, merge on verify-web,
   verify-functions, analyse; STATUS MERGED line; NOTES.
   THEN PR 6 = 2013 + 2012 (ledgers on the snapshot branch; check each pc_all 0/0/0; cut review with 4 helpers via
   CUT-HELPER-TASK.md), PR 7 = 2011 + 2010 (census audits first: CENSUS-AUDIT-TASK.md), then the 2022 deferred HL
   (census_pc_deferred as census_chemistry_deferred; reconcile deferred regex '^pc-\d{4}-(?:hl|ol)-deferred-';
   deferredIds.mjs; pc_all --deferred; its trial census reads 91 leaves with roman-gap flags in Q2/Q3), then the
   live-fix PR. zsh trap: `"$C:refs/..."` is read as the `:r` modifier; write `"${C}:refs/..."`.
   Not done in #582: the app-photograph sample PC4 (tools/card-photos) was held by the battery rule; the cuts were
   all drawn as the app stacks them (draw.py) by the helpers and a sample by the worker.
00. (older) STATE 11 Dec ~19:05: #579 and #581 merged (STATUS lines posted). Worktree on branch claude/pc-2018-2022-20261211
   (= #581), clean apart from untracked check-mode PNGs. Next: (a) a reader pass for Round 5 (F1-F13 in
   READER-DEFECTS-20261210.md), keeping 2018-2026 identical; (b) re-check the 2016/2017 ledgers, --write, draw every
   picture cut, batch end, gates, PR 4; (c) 2015-2010 in fours; (d) the 2022 deferred HL; (e) the live-fix PR.
1. Worktree ~/nsu-design-work/physics-chemistry. Branch fresh from origin/main for each PR; keep untracked ledgers
   and crops. Disk was 9 GB free on 11 Dec; never run `npm run build` locally.
2. Helpers: one sitting each, check mode, launched with "Your sitting: YEAR=…, LEVEL=…. Read and follow
   LEDGER-HELPER-TASK.md" (this folder), plus the r3/r4/r5 progress notes for the newer ledger keys. Only ONE session
   edits the reader (pc_*.py, paper.py) at a time; a reader change must reproduce every shipped sitting (2023-2026,
   then 2018-2022 once PR 3 merges) card for card under PYTHONHASHSEED=0 and 1; run reader passes between ledger
   batches. NEVER write a file with open(P,'w') in the same expression that reads it (it empties the file first:
   lost pass 4's pc_all.py edits on 11 Dec; recovered from the helper's own record).
3. Batch end: `pc_all.py Y L --write` per sitting, then `bash batch_end.sh` (this folder), then heavy.sh:
   typecheck, typecheck:test, lint, `npx vitest run test/markBankDeck test/markBankPicturesOnCard
   test/markBankCoverage test/atlasModel test/markBankServing test/studyclixQuestionParity` (judge
   physics-and-chemistry lines only). build-deck must print "dropped 0" for pc- cards (too-short questions, lettered
   parts without a labelled figure, a crop bound twice, untraceable rows are dropped). Then LOOK: draw EVERY new
   picture cut (the automatic cutter is poor on these papers: 138 of ~190 cuts in 2023-24 and 220 of ~250 in
   2018-22 needed hand cuts; verify.py misses cuts whose neighbour markers are cut off) and photograph a sample.
4. Order: PR 3 (2018-2022) -> 2017-2014 -> 2013-2010 -> the 2022 deferred HL last (census: census_<subject>_deferred
   pattern as Chemistry's; reconcile.py deferred list + id regex '^pc-\d{4}-(?:hl|ol)-deferred-'; deferredIds.mjs).
5. Separate live-fix PR: held reader fixes (live-ungated-20261210.txt, 75 cards), 39 wrong live picture cuts
   (live-bad-cuts-20261211.md), the organic-chemistry filing fault (Coverage section).

## Codex continuation — 14 December 2026

Takeover posted at 19:40 UTC. Worktree retained on `claude/pc-2014-2015-20261212`; all eight untracked ledgers match snapshot b0e20b9abf exactly; reader pass 9 remains unstaged and excluded from #586.
- Main 28c9a63e06 was brought in once, generated showcase/landing/Atlas outputs rebuilt (six Atlas tests passed), and committed/pushed as 537f5c1679. PR #586 holds that commit. Pending reader and ledger work was excluded. Photograph run PC5/PC5DARK is running through heavy.sh; one GitHub watcher watches the PR.
- Fresh check-mode runs: 2013 HL 150 cards/95 of 95; 2013 OL 128/68 of 68; 2012 HL 154/93 of 93; 2012 OL 131/81 of 81; 2011 HL 166/84 of 84; 2011 OL 138/65 of 65. All six print no PROBLEM/UNCOVERED/TOTAL. The two 2011 ledgers remain UNREVIEWED despite these counts.
- 2010 HL 129 cards/82 of 86, 6 PROBLEM/4 UNCOVERED/3 TOTAL; 2010 OL 82/64 of 75, 11 PROBLEM/11 UNCOVERED/9 TOTAL. Full reports are `codex-20261214/check-YEAR-LEVEL.txt`. No deck writes performed.
- Reader pass 9 comparison completed with no worktree changes: before loaded pc_scheme.py from 305d9dd006 in an isolated Python module; after used the working file. All 2010–2013 scheme units and problems are identical. Only two ledger-free draft question texts change, 2011 HL Q7(o) Figure 12 and Q8(a) chlorine; all other readings byte-identical. `codex-20261214/reader-pass9-review.txt` records both; 2012/2013 are unaffected, so pass 9 can accompany their batch after the existing shipped-deck reproduction evidence is checked.

Continuation checkpoint: the unchecked pending work is safely pushed at `wip/codex-pc-ledgers-20261214` / dd8dbdda47921f020da4c339b1699781ad9ac2ff (never merge as-is). 2010 HL now checks 150 cards, 86/86 parts, zero PROBLEM/UNCOVERED/TOTAL after finishing Q10–Q12; full content review remains required. Reader pass 10 normalizes the sitting-specific 2010 HL Q12(d) dotted tariff and permits small reviewed holes in ledger crops. Both shipped 2014–2026 reproduction seeds finish TOTAL DIFF 0. Ledger-free comparison confirms only 2010 HL changes versus pass 9; all other 2010–2013 readings are identical. These changes remain outside #586. Source review renders and logs are in codex-20261214/.

Continuation checkpoint (photo review): all 40 PC5/PC5DARK captures completed and every laptop/phone light/dark reveal inspected (20 paired sheets under codex-20261214/photo-review). Two defects found: 2015 HL Q3(d)(i)–(iv) inherited the unrelated Q3(a)–(c) prism stem; 2014 HL Q6(d)-2 Figure 10 included neighbouring (15). Both ledger fixes now applied, both sittings rewritten with 0/0/0. Authored JSON comparison proves only the four mirror stems changed. Figure 10 hole (363,763,389,780) removes (15) and preserves axes/caption; repaired PNG inspected. Batch end running (session 8146, pr586-photo-fixes-build.log). Only pc_all.py crop-hole support is STAGED via a HEAD-derived blob; its future table-cell extension remains UNSTAGED. Do not `git add pc_all.py` whole: would include future work. pc_scheme.py pass9/10/11 and eight ledgers remain outside #586. PR head still 537f5c1679 until photo-fix commit/push; one watcher session 77555. Need finish build/checks, commit named files, new photos of four mirror cards and the repaired radon graph in both sizes/themes, update PR body, latest-head CI and merge/deploy.

Pending 2010 OL now checks 128 cards/939 marks, 75/75, 0 PROBLEM/UNCOVERED/TOTAL/UNSPLIT. Script codex-20261214/finish-2010-ol.py mechanically lifts question strings to the ledger. Q6–Q12 completed; source pages rendered/read. Q8 table now has six separately scored cells through new ledger row kind `cells` (PDF rectangles selecting headers, nuclide and answer, 3 marks each); no hand-authored answers. Q7(j) scheme prints no individual cells: two working lines joint6, not an invented split. Q12(b)(i) scheme reverses solid/liquid in its reprint; card follows paper A=solid/B=liquid, note records discrepancy. New source reader pass11 is gated to 2010 OL: right-side tariff classification, regular-type question classification, bold working lines classification, Q8(ii) two printed 3 cells exposed as heading tariff. Both shipped 2014–2026 reproduction seeds finish TOTAL DIFF0 before the intentional 2014/2015 photo repairs. FULL content and crop review of 2010/2011 remains owed; do not ship from counts alone. In particular original 2010 OL Figure6 crop ends at808 but caption ends809.1: extend and inspect during crop review. Snapshot file records new unchecked pushed branch head.

Crop review checkpoint: all 35 2010 OL ledger crops and 43 2010 HL ledger crops inspected against their source pages. OL repaired Figure2 rays, Q1(i) equation, Figure3 wires/labels, Figure6 caption, Figure12 circuit, Q8 table edges and Figure16 apparatus; corrected Figure13/16 alt descriptions. HL repaired the Q2 gravitational formula crop, Q4 table right edge, Figure8 X/caption and the full diffraction arcs. All revised crops re-viewed. Q3(d) formula and Figure13 were rechecked and retained. Both sittings still 0/0/0 (HL150/86; OL128/75). These are pending ledgers only; full card text/mark review remains owed. Latest crop repairs are newer than snapshot7740d5e.

PR6 preparation checkpoint: all180 ledger crops inspected (2013HL49/42 unique, OL30/26;2012HL46/33, OL55/37). Repaired cropped lens rays/captions, mirror virtual image, missing capacitor plate, graph/table edges, electroscope stand and neighbouring text slivers. Every changed crop re-viewed against source; allfour sittings still0/0/0. Two genuine scoring repairs: 2013OLQ12(b) and2012OLQ12(c) tables now use six separate3-mark `cells` rows, lifted from schemePDF rectangles, not a single18-mark `ask`. They require the pending pc_all.py cells extension in PR6. The original180-crop sheets and source renders live in codex-20261214; sheets predate final repairs, revised PNGs individually inspected. No new deck writes yet.
Check orchestration: stopped old batch_end session8146 while it waited for the second Atlas check, then queued session67480 resume-pr586-checks.sh under ONE heavy lock, including remaining rebuild, pictures, verify, baseline and the subject test suite. Log pr586-final-checks.log. This corrects the inherited batch_end script leaving picture builds outside the lock. Future batch_end now wraps pictures in heavy.sh and only reruns the Atlas check if WRITE reports failure; full logs retained.


Continuation checkpoint (Codex, final 2010 text review): PR586 latest pushed head is 5dcccaac231ec044ddbf8c213ea1114558adc1f7, containing only the four mirror-stem repairs, radon Figure10 repair and crop-hole support. Old 537f5c CI passed but does not accept the new head. Current one watcher session1486 writes pr586-fix-watch.log. Final rebuild/checks session67480 and 20 replacement photos session18480 remain queued under heavy.sh; logs pr586-final-checks.log and capture-pr586-fixes.log. Do not start duplicate watchers or rerun successful checks. Real index is empty; pc_all/pc_scheme future changes remain unstaged. Snapshot 2abdbc7ff984a74e3238b2fa54e8580f0fa9c1f9 (419 named files, includes latest2011 crops and2010 review changes) is on wip/codex-pc-ledgers-20261214, NEVER MERGE AS-IS.

All original 2010–2013 ledger crops have now been reviewed, including2011HL73/46unique andOL67/46unique. 2011OL repaired Fig2 right575, periscope scheme right523.5, Fig8 rect357,620,522,723 with three neighbouring-text holes. 2011HL repaired Fig2 conductor top405, Q3 table left82, Q3(a)-4 prism top346. Newly introduced2010 crops were also inspected: OL Fig15, underlined Q10/Q12c sentences, titration working; HL Fig15 electrolysis. Final printed QUESTION cuts are still unbuilt/unreviewed for all2010–2013.

New pending scoring work:2011OLQ3-6 comparison table now has two alternative any-four menus (14 and10 source options), lifted from table cells with literal headers; commas within one table cell remain one option. pc_all supports table selectors in anyN rows. Coalesced alternative routes on eight2010–2013 cards now retain their original separately priced criterion parts through the existing UI (14 merged routes); no UI changes. 2010OLQ5-4 retains the two printed law lines as two steps (6+3), not three loose alternatives. 2010OLQ10(iii) independently claimable pipette steps split on printed commas. Q12a three priced asks are now separate; both calculations carry reaction,17g and H/O data. Q10 formulas lifted correctly with new region rows. Final check:2010OL130cards939marks75/75,0/0/0.

Full2010HL question/stem/answer review is now complete. Repaired Q2 weight formula route; replaced seven non-drawing ask rows with source-extracted formulas/configuration; added table context to Boyle graph verification; corrected fraction subscripts in Q9 titration; separated Q6d alpha/range, Q8b excited state/emission/flame test, Q9a/b/d, Q10a/e and Q12a/b separately priced asks. Q10d restores tightly. Q10e mass calculation now has current,time,Ag and faraday data. Q12b shape+angle stays jointly priced8 with both printed romans present. All ids remain pending (none live). Final check:168cards928marks86/86,0/0/0, saved check-2010-hl-finalreview.txt. Source renders scheme17/20/22/27 and paper8 inspected.

Reader pass12 pending: pc_scheme.region_text(single_line=True) reads explicit ONE-line formula regions in x order after reconstructing fractions; it recognises the source PDF’s three-stroke radical beside a fraction. Default path unchanged. pc_all new row kind region lifts PDF rectangles (never typed answers), supports source notes/routes; rp now honours an explicit route (only2010HLusesit). Existing cells path unchanged. Sitting-specific2010HL repairs derive tariffs from actual priced cells: Q8biii heading4x3 but only3 lines of3, matching paper24; Q6d definition heading3 but two lines of3, matching paper9 with range. Both discrepancies remain explained on cards. Meaningful source checks of weight, mirror formula, pendulum root, transformer ratio, parallel resistance and2010OLtitration succeeded. New full shipped-deck reproduction with both seeds is STILL OWED after pass12; earlier reproduction is not acceptance for these changes.

Helpers codex-20261214/finish-2010-ol.py and finish-2010-hl-review.py regenerate their appended review blocks using paper segment selectors. Edit helpers and rerun, not their generated ledger blocks. New source-math audit found many non-drawing ask rows still in2011–2013 ledgers (rg ask). MUST replace them with actual source rows/regions before PR6/7; the lane expressly allows ask rows only for drawings. Full2011–2013 text review remains owed: prior helper claims and 0/0/0 counts are insufficient. Further source fixes may be needed. No new deck writes performed.

PR586 final rebuild finished: six Atlas tests passed; showcase/landing rebuilt unchanged; pictures779, flagged332,left0; receipts merged. Reconcile wrote expected baseline then exited120 because647 planned asks remain open; set-e therefore never reached subject suite. Standalone subject suite is now queued under heavy.sh, log pr586-subject-suite.log. Only three named generated files committed as8d220c0814: four mirror cards added to printedWords, picture receipt, coverage contentHash and verification receipt. pc_all/pc_scheme future work stayed unstaged. Photographs18480 should capture this head; no app-content change beyond the earlier five repaired examples.

### Codex checkpoint — 14 December, 21:10 UTC

PR586 head8d220c0814: 20 replacement phone/laptop/light/dark captures completed and personally inspected; all pass. Photo review receipt in codex-20261214/photo-review-fixes/REVIEW.md. PR body updated via gh (connector mutation returned403). Final local suite353 passed,37 failures all missing other-subject assets in sparse tree, no Physics and Chemistry failure. One existing GitHub watcher still running; no merge yet.

Future batch only, not in586: completed full text/row review2013HL149cards/928marks/95parts and2013OL128cards/939marks/68parts, both zero problems/uncovered/totals. Local single_line region mode splits font spans by glyph baseline, preserves fraction exponents and reconstructs inspected radical strokes. Ledger-local inspected Cambria glyph maps recover blank-ToUnicode formulas. Formula placeholders replaced;2013HL indicator+justify kept together, missing context restored;2013OL mirror calculation/diagram alternatives selectable, merged image properties and mercury disadvantages separated, missing circuit/mass-fraction/titration formulas recovered. Source oddities retained with notes (2013HL gas substitution298;2013OL mercury low-temperature reason). New helpers finish-2013-hl-review.py and finish-2013-ol-review.py are reproducible source-coordinate edits. All2010text review remains complete. 2012HL review underway;2012OL and2011HL/OL full text review still owed. Fresh shipped reproduction after these reader extensions required before release. All2010–13 printed question cuts still owed.

### Codex checkpoint — 14 December, 21:25 UTC

2012 HL (154 cards, 928 marks, 93/93) and OL (131 cards, 939 marks, 81/81) full text/source formula reviews completed, 0/0/0. All original crop sheets viewed; printed cuts still owed. Source formula regions restore full fractions/radicals and the scheme’s alternatives. A scoped Symbol-font glyph split in explicit single-line regions repairs parentheses around an intervening different-font variable. Fresh both-seed shipped reproduction and all eight ledger checks are queued through heavy.sh (session 51183). Snapshot 85c295eaa05d402fcfbb8b42ca753ec696f95a7b is pushed and UNCHECKED, never merge as-is. 2011 HL full card text read; formula/context repairs identified and being applied. 2011 OL full reading still owed.

PR586 on 8d220c0814: all CI passed, 20 final captures reviewed, no local failing test names this subject. Ordinary merge refused as behind base; main 69195c79c3 incorporated at 21:25. Both generated auto-merged files must be rebuilt from main’s seed, compared by subject, committed if changed, then new-head CI. Do not stage pc_all.py/pc_scheme.py or future ledgers into this PR.

### Codex checkpoint — 14 December, 21:35 UTC

All eight 2010–2013 sittings now source-reviewed and check 0/0/0: 2010 HL168/OL130, 2011 HL166/OL140, 2012 HL154/OL131, 2013 HL149/OL128. Higher928 marks and Ordinary939 each. All new 2011 crops viewed, including iron/boron nuclides and the separately priced thermometer symbols. Reader pass13 exposes the two inspected 2011OLQ4 symbol tariffs; source-gated, not an invented division. Both final shipped reproductions TOTAL DIFF0 under seeds0/1; all eight current logs clean. Snapshot c576d5e0769678e54b0fa62400ab56d80f68126b pushed; never merge as-is. Future pc_all/pc_scheme remain unstaged. Printed cuts and app captures still owed.

2011 published oddities retained with notes: HigherQ6(c)(ii) prints total parallel current6A though asks each lamp; OrdinaryQ5(b) transformer prints voltage labels for a turns answer. Raw source and formula working retained. Final helpers are codex-20261214/finish-2011-{hl,ol}-review.py.

PR586 main integration df09e4a22402: both generated auto-merged files rebuilt from origin/main seeds and compared exactly equal to merge result; Atlas6 tests pass and coverage2979/3626 unchanged. Awaiting prioritised #585 before starting the next CI cycle where possible, to avoid a known immediately stale branch.

Prepared the deferred census audit without editing shared files: all paper pages2–11 read, 95 census leaves after four exact inline-marker fragments (initial91 misses Q2i/ii and Q3i/ii), zero continuity flags in the in-memory trial. Provisional105 was corrected to follow LEDGER-NOTES-R6’s inline-group convention; all separately marked asks still get cards. Details codex-20261214/deferred/CENSUS-REVIEW.md; initial authoring diagnostics deferred-2022-initial.txt. Deferred still has no authored cards and releases after2010/2011.


## Codex continuation checkpoint — 2026-12-14 22:01 UTC

PR #586 head 790c6581f1 includes main’s #585 catalogue removal; canonical showcase rebuild was identical to the merged output. Latest-head CI watcher is in codex-20261214/pr586-watch-latest-790c6581f1.log (the old pr586-watch-790c6581f1.log captured stale previous-head results and is not evidence). Serving-review failed on a live History-module network timeout (ETIMEDOUT/ENETUNREACH); both Physics and Chemistry levels passed its serving capture. Only that failed job was retried after the workflow completed. Required web/analyse checks remain running. No merge yet.

All eight 2010–2013 ledgers are source-reviewed and check clean. Snapshot cc71b844fdf2e6a04674d4e42d5697e85668cf26 is pushed to wip/codex-pc-ledgers-20261214; never merge that unchecked snapshot. PR6 has 562 prospective cards and 28 hand-cut proposals: all 28 pass ink boundaries and all final render sheets were inspected. PR7 has 604 prospective cards; 21 original cut stacks were all inspected, and corrected proposals pass boundaries. Proposed render review is next. Real written runtime/cut sets must be compared before accepting prospective review, particularly 2010 OL Q10(iv), whose new full chemical-reaction stem removes the old sourceMaterial dependency.

Source context repairs: 2013 HL Q4(c)-2/-3 retain pressure data without unrelated prior asks; 2010 OL Q10(iv) includes the printed reaction identifying the acid; Q12(b)(iii)–(v) retain the complete sulfur-dioxide introductory sentence. All changes remain in the future ledgers only.

Deferred work is isolated in codex-20261214/deferred. Correct census is 95 (four inline marker fragments; inline one-sentence roman lists remain whole by LEDGER-NOTES-R6). trial.py uses the deferred PDF explicitly for scheme leaves and refuses --write. Its ledger now covers source-reviewed Q1–Q3; Q4 onward, crop review, and partial-credit control support remain. The ledger’s permittedMarks options are prospective and currently ignored by pc_all: add guarded support only in the deferred release, then reproduce all shipped sittings. No deferred changes have been made to production reader/census.


## Physics and Chemistry low-disk checkpoint — 2026-12-14 22:04 UTC

Current free disk 5.3 GiB; battery 66% unplugged. Handoff and LANE-COMMON require holding below 8 GiB. Stopped the queued deferred scheme-page render (session39630, PID64609); no files had been rendered by it. PR7 proposal drawing had already finished and all five sheets were then inspected. No local heavy job from this lane remains active. Existing lightweight remote-CI watcher40648 remains active for PR586; its log is pr586-watch-latest-790c6581f1.log. No merge or deployment was claimed.

PR586 HEAD790c6581f1 incorporates main4fc4f649db (#585); canonical showcase rebuild identical. Required verify-web/analyse pending as of checkpoint; functions/browser/design-parent checks passed. Serving-review network-failed on History, with PC checks passing, and only the failed job was retried (new job152060004500). Existing accepted photographs still apply; no PC or Mark Bank UI changes in the main update. When latest checks pass, ordinary squash merge with match-head, verify its main deployment once, and post MERGED line. Do not use stale pr586-watch-790c6581f1.log (old-head success).

2010–2013: all eight source/formula/text ledgers clean and fully reviewed. PR6 prospective562cards/28cuts, PR7 prospective604cards/21cuts. All49 hand-cut proposals pass boundaries and visual review; receipts in pr6-cuts/REVIEW.md and pr7-cuts/REVIEW.md. After586 merges and disk recovers: fresh branch from main, write2013/2012, batch_end, compare actual cards/cuts with drafts and apply only matching reviewed proposals, tests/filing/pins/residue/photos,merge; then2011/2010. Preserve untracked later files and unstaged reader work; no broad add, clean, reset or stash.

Deferred: OUT-only draft in deferred/pc_2022_hl_deferred.py, loaded by trial.py (refuses --write); own-paper census95. Latest check-q1-q3.txt:99cards803marks88/95covered,13 PROBLEM, 7 UNCOVERED, 8 TOTAL, 1 UNSPLIT; Q1–Q3 no totals/problems now. Q2(iii) formulaW=mg6 restored explicitly; Q3Snellfraction is clean sini/sinr. Remaining source review Q4 onward, all deferred crops, census/reconcile/deferred-id production wiring and partial-credit control support. Prospective permittedMarks options on Q1(c)/Q1(i) are NOT currently emitted by production pc_all; add guarded support in the deferred release and reproduce shipped sittings. Never release this incomplete draft. Source scheme pages3,5–10 viewed;11–29 still need rendering after disk recovers. Paperpages2–11 already viewed.

After deferred: separate live-fix PR for75heldreaderchanges,39wrongcuts,organicfilingfault, with before/after record and immutable IDs/concepts/marks. This remains part of Alex’s requested continuation.

Final hold update — 2026-12-14 22:05 UTC: free disk fell further to 4.5 GiB; at least 4 GiB must be freed to regain the 8 GiB gate. Unchecked backup d389f8fd277aaea89a289c46f7f605bacbc09ed7 pushed to wip/codex-pc-ledgers-20261214, including 28 checkpoint/proposal/draft files and 11 deferred crop files. Real git index remains empty. PR586 latest-head verify-web/analyse and serving retry remain pending; functions/browser/design-parent checks passed. Only watcher40648 remains active.


## Restarted on Alex's instruction — 2026-12-14 23:37 UTC

Alex asked all nine existing terminals to resume. Disk ~19 GiB, battery47%, so the prior low-disk hold is cleared. All eight other terminals were directly resumed and their Working states/acknowledgements verified; Maths now does Arabic's ten third readings and growth does Mandarin's forty answer/marks verdicts under coordinator assignments. No new terminal/session was created.

PC PR586 all checks passed on790c6581f1. Origin main then included Mandarin #587 at2625af090b. Integrated that current main without conflicts into f4a270f9626c8659ee8a078ae00c354482f2878d. All future reader/ledger files remain separate. Canonical regeneration of the three auto-merged generated files (sizes/showcase/coverage) is queued via heavy.sh, with exact equality to the merge and reviewed PC deck-byte preservation assertions. Log codex-20261214/pr586-restart-rebuild.log. Do not push this integration until that succeeds. Deferred source pages11–29 render was requeued; all prior review receipts remain valid subject to actual generated comparison.


## Current-main rebuild collected — 2026-12-14 23:47 UTC

51056 and64954 both completed0. Three canonical generated files equal automatic merge; both PC deck bytes equal reviewed790. Pushedf4a270f962; latest-commit check-runs confirmed in progress before starting sole watcher14920, logcodex-20261214/pr586-watch-f4a270f962.log. New fresh resources6.1GiB free/40%AC: hold new heavy jobs. Deferredscheme11–29 now rendered; continuing light source review.


## Deferred full draft prepared — 2026-12-15 00:00 UTC

PR586f4a270f962 pushed; sole watcher14920 continues. Latest observed functions/browser/design-parent/serving PASS, web/analyse pending. No new main integration or merge. Disk recovered from6.1 to13 then16GiB on AC; topSTATUS fresh checks supersede transient hold. No deletion.

Deferred OUT-only ledger now144cards964marks,95/95covered,0PROBLEM/UNCOVERED/TOTAL/UNSPLIT in text-only inspection. Scheme11–29 and paper4–11 personally inspected. ActualPDF has32pages; printed page30 incorrectly says30of29 and containsQ12(d), so render30–32 queued64281. Page30 text/coordinates read but visual acceptance still owed. New reviewed source edits: Q4–6 separatelypriced asks, Q7duplicate-wording credit, Q8configuration/counts jointlypriced12, actual flame-test table rows/routes, Q9separateasks, Q10titratonformula/balancing controls, Q11own W/X/Y/Z figures and reaction routes, Q12separateasks. Q12(b) original automatic7-mark joint is actually3x6+4x1=22 across7components (two separate crystal-structure lines); preserved asonejointanyNcard. No release file changed.

Reproducible deferred helpers run IN ORDER: extend-q4-q6.py, extend-q7-q9.py, extend-q10-q12.py, extend-q12d.py, finish-controls.py. Each replaces its appended section and later sections, so rerun downstream helpers after an earlier edit. All in codex-20261214/deferred/. load_trial.py generates deferred-controls.patch and loads a patched module IN MEMORY ONLY: accepts validated source permittedMarks only for2022deferred; coalesced alternative routes preserve criterion parts and partial awards. text_only.py disables all rendering and refuses release writes, savingtext-only-cards.json. Production pc_all/pc_scheme remain exactly the pending2010–13 reader changes already reviewed. DO NOT applydeferred-controls.patch before its release; full shipped reproduction still owed once applied.

Ledger crop render/check job61714 queued viaheavy.sh with execution-time8GiBguard, scriptdeferred/render_draft.py. Writes draftcards/figures+new-crop-review sheets inOUT; compares existing hashes and does not ask to rereview unchanged11Q1–3figures. Inspect EVERYnew/changedcrop before acceptance. Includesfullscorecontrolproposal inits144cards. Preparedprepare-deferred-draft-cuts.py (NOT RUN) builds prospective printed cuts fromthe completed144-card draft using deferredPaperEntry, neverJune. Run after61714succeeds; reviewallcuts/proposals asPR6/7. Productioncensus/deferredID/reconcilewiring, shippedrepro, actualcardwrites/generatedoutputs/testsuite/photosremainowed.

Source oddities preserved and noted: Q4triplepointprintswater,gas,steam and−273.16°C; Q9electrolysisaltrouteprints4320after1930C; Q12hydrogenbondrowprintsδ²−. Ground/excited-state drawingnoteallows6forboth; eachseparatelypriced3cardkeepsitsownpartandclarifyingnote. Remaining cross-card partial handling to inspect: Q10(b)(i)/(ii) indicator-reversal pair3award, Q3prismalternative3, and all final controls inapp.

Livefix PREPARATION ONLY: organic-filing-candidates-pr586.json lists66current8-4cardsfiledChemicalEquations. DonotblindlymovealltoOrganic: methane bonding/forces, ethyne bond electron counts andBF3/CH4angles belongBonding;2021OLQ11d-2energy belongsThermochemistry;2018HLQ7i-2acidrain belongsOxides. Fullsource/defaultcandidates review owed. preview-ungated.py runs only in memory (LIVE_YEARS empty), disablesfigurewrites and recordsbefore/after/immutablechecks; itsoutputs areunreviewedandmustnotbeappliedwholesale.


## PR586 merged / next batch — 2026-12-15 00:17 UTC

PR586 latest f4a270f962 all checks PASS (web29m16, functions2m1, analyse17m37, serving/browser/design/CodeQL also PASS), ordinary match-head squash succeeded as c355aa7df87b6046bb1643b7bebbc0a6dca05fba at00:16:43Z. Watcher14920 completed0. STATUS MERGED line posted with deployment explicitly pending. Fetching main63416; next fresh branch for2013/2012. Need select this exact main commit's Verify and deploy run and one lightweight watcher.

Deferred crop page30 and full33figure reviews completed (see deferred/Q4-Q12-REVIEW.md). Five W/X/Y/Z/circuit crop corrections reviewed. Five context refinements applied OUT-only and refresh_text succeeded. Prospective cut build16377 completed0:144cards12cutcards24pieces,0left/doubt/nothing_left/net_unknown. Original12cut stack rendering queued4932 viaheavy; inspect all then make hand proposals. Neither deferred reader patch nor release census/IDs/deck is applied.

Livefix source-page render18218 completed44pages. Extension to actual remaining paper pages queued26623 (skips existing). source-review-decisions.json now records66of77 reviewed preview changes against original source images: several additions rejected as unrelated; explicit refined context/data/formula repairs recorded. This remains OUT-only, not production edits. Missing reaction/dilution data identified beyond the ungated preview. Finish11unreviewedchanges once later pages rendered, then full bad-cut and filing work in separate release after deferred.

Disk26GiB free, battery76%AC charging; no deletion. Real index empty and only pending2010–13 pc_all/pc_scheme edits remain tracked unstaged. Snapshot51ea is still the latest pushed unchecked backup; subsequent crop/context fixes and review decisions need another backup later.


## PR6 generation / deferred and live reviews — 2026-12-15 00:32 UTC

Worktree now claude/pc-2012-2013-20261215 from c355aa7df8 (#586 merged). Sole main-deploy watcher39956 tracks Verify and deploy49427554308; not yet confirmed live. No new PR opened.

PR6 allfourwrites clean:562added,4209authored, old3647cards byte-identical. Initial builder dropped2012OLQ3(ii) because two solution figures had identical bytes under different keys. Repaired each to keep only its own i/r answer label; both final images inspected. The first r-label hole clipped a ray and was narrowed toactual glyph ink (411,465.8,416.8,472.6); finalray intact. Onlytwo catalogue entries changed, no card text/marks. Bothactualdecklevels now4209cards,zero dropped. Helperfinish-2012-ol-review.py reproducible. Draftexpectedfigure metadata updated for these twoacceptedchanges only. Eight explicitly reviewed new organic-preparation/structure asks added to FILING_READ; no oldfilingchanged.

Generation resume96508 queued viaheavy.sh: pr6-generate.py --resume-runtime, logpr6-generate-resume.log. It resumesafterwriter/deck, comparesactualruntime andautomaticcuts withrevieweddrafts, thenapplies28choicesandcanonicalbuild/filing/Atlas/showcase/landing/pictures/receipt/baseline. Runtime normalizations (md5->srcHash; omittedpresentationNote) handledexplicitly; sourcewords/imagebytes stillcompared. Needcollect,fixnamedfailureswithoutrepeatingcompletedphases. Completionmarkerpr6-generation-complete.jsonrequired beforepreparedcapture-pr6.sh orpr6-checks.py. PC6/PC6DARK now14samplesincludingboth2012OLangles; 56device/theme captures owed. Suiteexcludesalready-runAtlasModelChecks. Tests/pins/residue/parity/newheadCI/merge/deployremain.

Deferred all12automaticcutstacksviewedandcorrected. All12finalproposals inonecontactsheet personallyinspected; boundarycheck16556completed0 with0faults. Thecheckerwasfixedtorespect reviewedholes at horizontaledges, consistentwithitsverticaledges; imagesunchanged. Receiptdeferred-cuts/REVIEW.md. Full144carddraft95/95 stillOUTonly. Q3(vii) nowusesexistingalonepartialroute: three3-mark rowsforthe180°path, separate3-mark-only90°route fromscheme10. OUTload_trial.pyaddsdeferred-onlyaloneemission/validation; all144cards964marksand33figurebytesunchanged afterrefresh. Newdeferred-wiring.patchpreparedfor5filesbutNOTAPPLIED; regenagainstfuturereleaseHEADandtestbeforeapply. Q10(b)(i)/(ii)reversepair3marksneedscoordinatordecision, exactsource/proposedjointshapeinSCORING-QUESTION.mdandSTATUS. Do notclaimscoresolved.

All77livepreviewchangesnowpersonallysource-reviewed against2025/2026paperimages; per-carddecisionsinlive-fixes/source-review-decisions.json,receiptSOURCE-REVIEW.md. 21retain,31refine,17acceptwithcutreview,7accept,1filingreview. Wholesaleungatingrejected. Fullbadcutinventory/organicfilingandactualrepairrelease/appcapturesstillowed. No livecardeditapplied. Source-pageextensionsall60complete.

Latestresources25GiB/89%AC. No deletion. Snapshotbackupnext; preservealluntrackedlaterledgers/crops.


## PR6 app review and filing — 2026-12-15 00:48 UTC

Canonical job8048 completed0: 4209 cards, 562 new, all actual cards/cuts equal reviewed drafts, 3316/3626 June parts, 0 excluded/orphans. Release audit passes old3647 cards/filings, old779 cut stacks, other subjects' baselines/misses unchanged. New183 figure bindings hash-checked. Atlas misses now0 cards/48 questions. Page-choices formatting restored to main's two-space style. No PR6 commit/PR yet.

Active9740 captures PC6/PC6DARK (14 samples each,56 device/theme jobs), light complete and dark running. Reviewed first13 light pairs except final q3-ii (check REVIEW receipts); app review found two defect types: 2012HLQ8d-2/d-3 stem repeats prior Identify instruction; remove only that instruction, keep exact source fragment describing diagram. 2012OLQ4b-3 common observation3 visually sits under last route; schemePDF9 re-viewed, it applies to both. Repeat the same criterion in each exclusive smoke/pollen route, each totals12. Helpers changed but release card writes NOT YET done. Scripts pr6-photo-corrections.py and capture-pr6-fixes.sh prepared; PC6FIX/PC6FIXDARK3 samples each. Replacement12 images must be inspected. All original source marks/figures preserved.

Queued97281 pr6-checks.py still waits after original photos. Before tests it now runs pr6-final-filing.py, then pr6-photo-corrections.py (both already under its heavy lock). Filing: all562 asks read,45 further explicit decisions added to FILING_READ (plus8organic earlier); old3647 untouched. 20 StudyClix discrepancies reviewed in PR6-TOPIC-REVIEW.md; writer guarded to those exact new pins and allother subjects unchanged. Final filing script checks old photo-input hashes BEFORE card fixes. Corrections script guards exactly3changedcards/fields,4206unchanged, figures/cuts exact; rebuilds deck/pictures/baseline and takes12replacement shots, then suite/types/lint. If a phase fails, resume precisely, do not repeat successful phases or overwrite backup evidence. Final review/audit/receipt and updated PR body still owed.

PR7 preparation found38invalid syllabus topic IDs in2010 draft (9-3/9-4/9-2/10-2), plus2010OL explicit source-ledger misfilings for light/circuits/radioactivity/atomic questions. Corrected ONLY OUT helper source; queued39643 pr7-refresh-topic-draft.py regenerates two untracked2010ledgers and refreshes draft topics with an exact-all-other-fields guard. No release deck/crop write. It saves authored-before-topic-review.json, requires604cards/fourclean censuses. Original 21cut geometry review stays valid if onlytopicschange. preview-pr7-filing.py is OUT-only current-function run; it found missing topics before refresh. Need rerun preview AFTER39643 then finish all604filing review;2011non-x readings completed but explicit proposals not yet saved.

Sole PR586 deployment watcher39956 remains on49427554308/c355; last observed Test ongoing. No deployment-success claim. No new SEC access/restart prompts/deletion.


## QUESTIONS FOR ALEX — Physics and Chemistry — 2026-12-15 01:00 UTC

2012 Ordinary Q7(k) asks for increasing metal activity. The scheme prints potassium, zinc, silver for 6 marks, but its note gives that same order as reversed for 5. Proposed default: keep the printed answer and note, document the conflict, and do not invent a correction. Exact source page13 and hash: physics-chemistry/codex-20261214/SCORING-QUESTION-2012-OL.md. The four actual app views have been inspected. This is separate from the already referred deferred indicator-pair exception; that join remains unapplied. Continuing other work.


## LIVE CONFIRMED — #586 — Codex Physics and Chemistry — 2026-12-15 01:09 UTC

Main c355aa7df87b6046bb1643b7bebbc0a6dca05fba completed Verify and deploy run49427554308 successfully, including web/Android verification, backend and Firebase Hosting. Sole watcher39956 collected exit0. The 573 new2014/2015 cards are now live:3,647 cards covering2,979/3,626 June parts. No rerun or second watcher. Continuing2012/2013 release review;2010/2011 draft topic refresh completed604cards/fourclean censuses, all other fields exact.



## PR6 scoring/context continuation — 2026-12-15 01:20 UTC

Collected63431 and51497 exit0;91701 guard correctly failed before mutation on initial local failures. Initial suite356pass/38fail: one real seven-row cap failure pc-2013-hl-q9-e, plus37missing other-subject assets. App typecheck/lint passed; test types report13missing Firebase functions modules in sparse tree, no own error. Do not waive own cap. Source scheme23 visually re-viewed: acid-only6, erroneous deduction–3, incorrect volume–1, missing three significant figures–1. Source-gated reader/ledger repair now prepared, using existing criterion/parts controls; new actual-score tests. Eight own-context stem fixes plus this one scoring shape are the only allowed card deltas; all4200others exact. New36actualapp captures owed, including own photon crop. pr6-context-refinements.py queued again under heavy.sh, logpr6-context-resume.log, with structured final failure classifier, both-seed shipped reproduction, and source hash gates. No PR6commit/PR/push yet. First12replacement photos personally accepted; original48remainaccepted. Full CI still required for sparse asset/dependency limitations.

PR7 preparation now604cards,69topic-onlyrepairs complete/0missingfilings,75explicit reviewed filing choices (two latest2010organic structures added). pr7-generate.py/apply-pr7-filings.py/capture-pr7.sh prepared, NOTRUN; review before execution. Seventeen prior-instruction stems identified for future context repair. Deferred still144OUT-only cards,95/95, pending Alex indicator-join exception.

Live-cut render51497 completed all146stacks in32sheets; actual cut review now owed.20originalpaperpages viewed for44unnecessary-picture candidates, not applied.44list needs reconsideration of2026HLQ10bvi/vii before removing those. FormulaeBooklet live flag isFALSE; do not claim booklet available. OUT live-fixes text plan51changes,5stillneed precise source regions. Latest unchecked pushedbackup0655b01 predates these fixes; backup refresh owed. No terminal prompts,SEC requests,or deletions.


## PR6 final-context checkpoint — 2026-12-15 01:31 UTC

54313 applied allfourwriters/deck/pictures, exact9cardchanges (eight stems,2013HLQ9e rows),4200others exact, one photon question crop changed as planned and personally inspected complete. Stopped correctly on changed picture output: onlypc-2013-hl-q8-b-5 dropped its obsolete hand-cut melting-ice illustration after own-context repair. Original2013Higherpaper7 personally inspected; explanation complete without decorative ice, so removed ONLYthat obsolete choice (27active newchoices remain);806otherstacks exact. Source-bounded cut review and beforecut backup saved. Do not reruncompletedfourwriters.

Resume91636queued viaheavy.sh withpr6-context-after-cut-review.py/logpr6-context-final.log. Beforecaptures it makes one source-review refinement: volume-comparison criterion offers0/6/9, no3because scheme explicitly awards6for acid-name-alone. Only2013HLwriter/deck rerun for that actual new change; existing calculationsretain3+3+3, minus1 volume/significant-figure controls. Thenpictureverify/receipt/reconcile,36captures, structuredsubjecttests, test types/new-test lint, both-seed shippedrepro, marker. Functionsdependencies linked to alreadyinstalledcanonicalmain functions/node_modules (noinstall/diskgrowth), resolving the earlier13missing-moduletypecheckerrors. Capture/testsuccess NOTYETCLAIMED.

44522 PR7contextdraftrefreshcompleted0:17reviewedstemchanges,587othersandallcrops exact, allfourcensuses clean. Outputsread,sourcepunctuationpreserved (several retainedquestionmarks). NoPR7releasewrite. Deferredproposalrebasedto currentreader in memory, writeguardverified; queued7471comparesall144textdraftcardsexact before/after, no rendering/releasewrites.

All146livecutstacks/32sheets personally inspected; exacthashes/cardids/findingssavedlive-cut-review/original-stack-review.json. No replacement is accepted yet.42whole-picturecandidatesremain afterwithdrawing2026HLQ10bvi/vii removals; keep purificationcontext. Additional partial-stack problemsrecorded: missinggraphs/tables, duplicatedimages, unrelatedwordbanks/photo, brokenlead-ins, examinstructions/sectionmarks. ExistingbookletflagFALSEremains unresolvedforcitedexternalvalues. NoSECrequestsorotherterminalprompts.


## Resumed checkpoint — 2026-12-15 01:42 UTC

91636 completed picture verification and stopped only on stale origin/main receipt comparison. merge_receipt.py now preserves the actual checked-out HEAD receipt and asserts all other subject files against it.95315 resumed from receipt/reconcile and is taking36 PC6CTX views, then tests/types/newtestlint/bothseed repro. No duplicate writer or picturebuild run.

7471 deferred trial was successful but comparison used a stale six-change reference; all144 trial cards compared exactly to authoritative reviewed draft. Only stale OUT prism rows refreshed, no image/release changes. controls-rebase-reviewed.json records this.

Liveplan now57 proposed source repairs; metadata/topic differences mean it is not merely57stem edits. Last combined tool had created a backup then failed its guard before changes, so no whole-plan application occurred. Only10 text captions belonging to the13critical picture proposals now updated OUT-only; immutable scoring and source metadata unchanged. Missing queued helper restored before84868 execution. Await actual ink/visual review; no replacement acceptance claimed.

Pushed uncheckedbackup0edea899b2b163b256b6ef6db14f39a9d37c6114 still predates these latter receipts. Merge hold acknowledged inSTATUS; do not integrate main or enable merge until coordinator’s reserved queue clears. Alex indicator exception now directly pending in async question. Expected appStorage formulaebooklet HEAD403, savedreceipt; no SEC requests.


## PR6 committed and pushed, queue hold — 2026-12-15 01:53 UTC

Head103c86a7d0501249499d13c1cc920c8292aba39e, branchclaude/pc-2012-2013-20261215.220releasefiles, Codexauthor; realindexclean. All96retainedappviews accepted inpr6-photo-review/final-acceptance.json.95315collected0:399tests362pass37reviewedOTHERsubjectmissingassets,0unexpected; types/lintpass; BOTHnewshippedreproseedsTOTALDIFF0. Auditpassed3647oldcards/filings779cutstacks preserved,183newfigures27handcuts4209total. pr6-prepare-commit.py alreadyranandstaged; DO NOT rerunitsHEAD3647guard aftercommit. Sourcebasec355savedreceipts.

NoPRcreated/watcherrunning yet. Coordinatorheldqueue591→594→592→590→595→596; nextslotrequestedwithpushedhead. Delaycurrent-mainintegration/PRcreation/fullCIuntilslot; thenordinarycanonicalregeneration/latestchecks/merge/deploy. PRbodypreparedpr6-pull-request-body.md. No liveclaim.

PR7expandedcaptureplanPC7/PC7DARK29samples=116views,coveringall17contextrefinements;75explicitfilings58differautomatic. Productiongenerationstillnotrun. DeferredAlexindicator-exceptionasyncpending,unapplied.

Livecritical84868collected1:13proposalsrendered3sheets,oneinkfaultpc-2026-hl-q9-bpiece3rightedge. Allpersonalrenderreviewstillowed. Followup51795collected0:28proposalsrendered6sheets,0inkfaults; personalreviewstillowed. TheseareOUTonly,noacceptanceorproductionchange. Extra5addedbeforefirstrender:3hand-rule/coil+2organic-context. criticalA–Dtableborderwaswidened437..541ptbeforefirstreview.

Picture-removalproposalnow41,not42:2026OLq3aiiirefractiondiagramretainedbecauseitshows30degistothenormal. prepare-picture-removal-plan.pykeepssourceexactneededfragmentsandimmutableIDs/rows/marks; noapply. Live57textplansremainproposals,questionText/sourceMaterial/topicchangesareexplicitnotallstem-only. Only10criticalcaptionsupdatedinOUTauthored.

66livefilingfirstreadcomplete(60organic,5bonding,1thermo),blindpacketprepared; coordinatorreservedexistinggrowthbutnotdispatchedduetoactive-writerrestriction. Do notduplicateprompt. Coordinatorlocatedlocalbooklet /Users/alexlinehan/Documents/Nextstepuni-Filled-Dark-Artwork-20260926/examiner-reports/reference/sec-formulae-and-tables-2014.pdf SHA25606d778df0c572a406698dfbdfd6e075bdef83118364c2717fd015854203ae3a3,97pages. Currentfeatureflagfalse;HEAD403wasnotabsenceproof. Boundedbookletsourceverificationandavailabilityworkowed; noSECrequest.


## Live source repair preparation — 2026-12-15 02:12 UTC

PR6 remains pushed103c86a, release slot reserved after596. Coordinator accepted reservation01:58. Music591 merged9077882357;594 took its next slot02:04. No preemptive refresh, PR creation or newCI. PR586 live confirmation unchanged.

All61 replacement live cut proposals now personally visually accepted with0 ink faults in live-cut-review/accepted-proposals.json and proposals-source-acceptance.json. These include critical13, followup28, remaining-basic6 and final-cleanups14.64923 completed0. All seven final cleanup sheets inspected; sheet06's tall capacitor also inspected from its full-height crop. These are SOURCE GEOMETRY acceptance only; production/app acceptance owed. All146 original stacks reviewed.41 unnecessary-picture removals prepared; refraction2026OLq3aiii retained because image establishes angle to normal. Two original q8ai/ii geometries retain verified existing content but require booklet access.

Booklet physical80/81/82 (printed79/80/81) all personally viewed. Li3/group1/period2/IE520/EN0.98; Cl17/group17/period3/IE1251/EN3.16. Source hash06d778df... ae3a3. Concrete shared-owner access packet FORMULAE-ACCESS-REQUEST.md and formulae-required-data-review.json postedSTATUS; feature stillfalse, no upload/SEC request. Four affected2026OLQ8cards ai,aii,avi,bi require actualstudentaccess.

Live text plan now66 reviewed proposals; with41 picture-removal proposals,101distinct source/card decisions. Four titration proposals corrected to include25cm3/0.2Mlead once, not twice; contexthelper fixed. Final five own-context stem refinements added with exactPDFbounds/text/hash. No productionlive change.

71724 source-lift trial completed1:98of101 lifted exactly; remaining two malformed equations and electrode-polarity contamination identified. Prepared two exact source-figure alternatives for2025OLq2aiv and2026HLq12diii, with ownquestionsunchanged. Heptaneoriginalpaper15 andkineticoriginalpaper3 personallyviewed. Narrowpc_all glyph-cleanup patch OUT-only applies onlyexplicit2025OLQ9bii questionlift, notglobalLIVE_YEARS; future patchmust rebase onto postPR7reader.18273 currentlyruns twofigureproposals then full101source-lift/640cardinmemorytrial underheavy, logslive-formula-figures.log/live-ledger-trial-second.log. Collectonce; no releasewrites. Actualformulaimageacceptance and trialdifferences owed.

Deferred indicatorjoin stillpendingAlex's asyncdecision; source/crops remainOUT-only144/95. PR7 prepared604/116futureviews, notgenerated. Independent66organicsecondreading awaitsassignedexistingreviewer; no duplicateprompt. Resources22GiB100percentAC. No deletions/installs/SEC requests.


## Isolated live preview prepared — 2026-12-15 02:21 UTC

88993 full in-memorytrial completed0:all101sourceproposals lift exactly,640actualcards equal expected,539untouched livecards exact,allfourcensuses clean. Twoformulaimages personallyaccepted:2025OLq2aiv properhalf-mv²;2026HLq12diii fullformationdata/combustionreaction withonlypriorcalculationinstructionmasked. live-source-trial-accepted.json binds minimalfour-ledgerpatch+reader-live-repairs.patch. Readeradds onlyexplicit2025OLQ9biiglyphcleanup, opt-in keepStem forsourcewordbanks/formulae, validatedpicturePageforrepeatedgenericquestions. LIVE_YEARS remainsunchanged. PatchesmustberebasedafterPR7/deferredbeforeordinaryrelease.

To continueactualappreviewwhilePR6releaseholdpersists, created isolatedsparseworktree /Users/alexlinehan/nsu-design-work/pc-live-preview-20261215 onwip/pc-live-preview-20261215 from103c86a. NEVERMERGEthispreviewbranch. OriginalPR6worktree/headuntouched. Sharednode_modules/corpus andeightoriginalpaper/schemePDFsymlinks, nodownload/install. Resourceguardleft19.9GiB. Fourcanonicalwriters/deck/pictures/verifycompleted69083exit0; initiallymissingignoredPDFpathsresolvedwithread-onlysymlinks, nocheckswerewaived. Actual4209authoredexactlyexpected101repairs,4108unchanged; bothnewPNGhashesexactlyaccepted. All61actualhandcuts equalreviewedregions; all41removalstacksgone;0unexpectedcutchanges,806→774stacks. verifyreceiptpreservedallothersagainstpreviewHEADviaexistingcwdhelper.

Active25001 runsrequiredpreservation/curriculum/decktests inpreview;resultlive-fixes/preview-generation/required-tests.json. Previewnotcommitted/capturedyet; inspectanyfailuresagainstknownsparseassetlimitations, thencommitconcretelocalreviewstatewithCodexidentity. Fullsource/test/currentmainreleaseacceptance stillowed. Registeredbuildpcfix port5781; noViteserverstarted. Prepared137-cardPCLIVEPREVIEW/PCLIVEPREVIEWDARKexcludingfourbookletaccesscases;18chunks≤8cards. capture-isolated-preview.sh requiresgeneration-complete+review-commitmarkers. queue-preview-captures.py putsonechunkintotheFIFOheavyqueueatatime, allowingotherlanesbetweenchunks. NOTSTARTED. FuturefullPCLIVE141cards564viewsincludesbookletcases.

Latestuncheckedbackup6482b4aa697b7e3d455cd0416df050148342516d pushed81569exit0, predateslatest101acceptance/minimalpatches/isolatedpreview. Collect25001,createpreviewcommit,queuechunkedcapturesandinspectactualappimages. KeepPR6reservationbehind594→592→590→595→596; do notintegratemainorstartduplicateCI. DeferredAlexjoinexceptionandgrowth66secondreadingstillpending.


## Actual preview app capture started — 2026-12-15 02:24 UTC

25001 collected1:266requiredtestsPASS,2knownOTHERsubject sparseassetfailures. Bothreport774missingreferencesandthesame25shownoffendersasPR6; independentlyverifiedALLPCcataloguefilesexistandMD5match. required-test-review.jsonrecordsboundedclaim; nofullCIwaiver. Previewcommit859a766cc5b6fc80fb96faa244fa20ece1d09d5a (Codex) includes16explicitfiles, noother-subjectsourcechanges. Notpushedyet. NEVERmergepreviewbranch. OriginalPR6head103unchanged.

Active69836:queue-preview-captures.py,18FIFOgroups≤8cards. pcfixserver5781managedpergroup. Group0currentlylightshots; actualfullpairPCLIVEPREVIEW-pc-2025-hl-q1-e.jpg personallyinspectedandacceptedbothdevices/light. Receiptapp-review/pairs.json. Helperreview-preview-pairs.pycreatesonlycompletecleanlogpairs, exactsourcePNG/log/commit hashes; it DOESNOTautoaccept. Continueinspecteachreadyimageonepertoolcall, updateonlypersonallyviewedpairs. Checknot-DONElogexactending; the runningouterprocessloadedbeforeadditionalpostgroupguardswereadded, butpairhelperalwaysenforcescleanDONEandflags.

AppcaptureworkcancontinuewhilewaitingforPR6slot; no releasebranchchangesorremoteCIstarted. Nextbackupshouldincludelatestacceptedsourcepatches/previewcheckpoint, orpushwippreviewonlyforbackup; snapshotsnevermerge.


## Preview review checkpoint — 2026-12-15 02:27 UTC

The isolated preview commit 859a766cc5b6fc80fb96faa244fa20ece1d09d5a has been pushed on wip/pc-live-preview-20261215; session15443 completed successfully. It is an unchecked preview backup, not a release or a PR. Never merge that branch. PR6 remains on103c86a in the original worktree.

Actual app review has accepted five light-theme laptop/phone pairs:2025HL Q1(e), Q11(a)(iii), (iv), (v), (vi). Their exact PNG hashes and observations are in live-fixes/app-review/pairs.json. Q10(b)(iv) needs a tighter own-question crop because the source question line is too small on the phone; the complete cell diagrams and question are present. This is recorded as a revision, not acceptance. Its proposed source refinement is live-cut-review/app-refinements-proposed.json: retain the first full context/diagram region, narrow the own ask to paper12 x83..324/y488..506; section24marks stays excluded. Heavy job28461 is queued to render that proposal, log live-app-refinement-render.log. Its render/ink inspection and future replacement app captures are still owed. Do not edit the active preview while69836 captures its immutable head.

69836 continues18 FIFO groups for137 cards, each group eight cards maximum, both devices/themes. Review pairs are produced by live-fixes/review-preview-pairs.py only after clean exact DONE logs. Continue personally inspecting every ready image and recording only observed acceptances. The four booklet-access cases remain excluded pending shared support. No latest-head CI watcher has been started for PR6 while its slot is blocked.


## Continued review checkpoint — 2026-12-15 02:47 UTC

PR6 remains103c86a, pushed and held. Shared594 merged e11ea8164fc01888ff6f1436b579b57397195e5c at02:38 and passed the slot to592. Remaining592→590→595→596→PC PR6. No preemptive refresh or duplicateCI. Coordinator owns bounded booklet attachment on codex/booklet-reference-access-20261215; code local/tests+views queued, not accepted yet. Read coordinator BOOKLET-ACCESS-WORK.md before future four-card integration. No SEC request.

Preview69836 continues immutable859a, one completed8-card group,17remaining. Sixteen light/dark laptop-phone pairs personally viewed: TEN pairs accepted (five original cards in both themes), FOUR pairs require crop refinements (Q10biv andQ11biii), TWO Q11bii pairs reopened after inspecting original question PNG: bottom box borders touch/cross original476pt crop edge. Earlier light acceptance explicitly withdrawn pending expanded83,436,504,482 source image and freshappcaptures. Official question modal itself opens correct2025HLpaper13, initialviewportupperpage.

28461 collected0. Q10biv source refinement sheet personally viewed, complete context/cells retained and ownask enlarged; ink check stillpending. New52972queued throughheavy runs boundary checks forQ10biv andQ11biii proposals, renders complete part(ii)reference+ownpart(iii), and expandedQ11bii questionfigure. Q11biii originalcrop deliberatelyremovedDraw but leaves sentencefragment; newproposal retains complete sourcepart(ii) as reference because ownask saysfrom(ii), scoring staysfourmarks. Sources/receipts in live-cut-review/app-refinements-q11-proposed.json and app-refinements-q11-review. Do not mutate active preview while captures run. fix-findings.json andpairs.json accurate, noautoacceptance.

Deferred144cards personally read forfiling. explicit-filing-decisions.json records all144 choices; topic-repair-proposals.json identifies19wrong curriculum nodes (kinetic theory→gaslaws, chargedconductor→distributionofcharge, Ohmlaw→resistance, organic/bonding etc). Pending1057runs apply-reviewed-topics.py underheavy: in-memory sourceledgerdelta, exact144cardcomparison except19topics, cached33figurehashes,95partcensus, automaticvsreviewedfiling. Only publishes OUTsource/cardfiles afterguards. Collectlogdeferred-topics.log; not yetclaimedapplied. Userindicator-exceptionquestion remainsunanswered/unapplied.

Prepared5meaningful future scorer tests in deferred/physicsChemistry2022Deferred.test.ts: all16prismclaimstates, all128compoundmenucombinations, watt0/3/5/6,isotope5+1,conjugatepaircharge deductions. They importactualfuturedeck andSessionScreen, so copyintotest/ andrunwithdeferredrelease; currentlynotrun. PreparedPCDEFERRED/PCDEFERREDDARK52cards208views, all28figurecards(33figures),12sourcecutcards andhighriskcontrols. RefreshindicatorIDsifAlexdecisionchanges them; actualcaptureowed. Captureplan sourcehashpredatestopic-onlyrepair, noquestion/row/figurechange expected.

Independent66organicsecondreading file stillabsent; reservedexistinggrowth, no duplicateprompt. Resources19GiB100percentAC. Main/previewsourcebranchesunchanged; no cleanup/deletion/install. Snapshothelper nowincludesfuture.ts test and nestedquestionfigurereceipt.


## Further live app findings — 2026-12-15 02:56 UTC

Latestuncheckedbackup a07a1a072aaea4b557e404a0c0244e45af776f2f pushed71107exit0; predates thisnewgraph/contextwork. Existing69836nowcapturesgroup1(zero-based), lightdone/darkinprogress. No activepreviewmutation. All25ready pairs personallyviewed;14accepted,11needsource/contextwork (includingQ11bii reopens). Liveacceptancesnew:2025HLQ12ci both themes, Q5ai light, Q5aiv light. Official-pagechecks also personallyverifiedQ12ci phone openscorrectpaper14withQ12c visible; Q11bii laptopcorrectpaper13upperviewport. Exactimages/hashes recorded official-page-checks.json.

New actualfindings:Q3bi ownask/note too smallphone though fullgraphpresent; sourceproposal separates completegraph/context, tightask andanswerbooknote. Q4aiv originalUNREPLACEDtable ends193.32pt beforebottomline194.10..195.06, and istoosmall. Q4aiv/v bothrefer tostudentgraphbutneedcompleteprecedinggraphdrawinginstruction (NOTa specifiedaxisinstruction; paperasksasuitablepressure/volumegraph). Q5av/vi similarlyneedtheprintedPlotRversusVinstruction. Completecircuits/tables/marks retained. Appcontextproposaladds4exactsourceinstructions, noquestion/row/markchanges; source-lifttrial owed. app-refinements-graphs-proposed.json has6source stacks (Q3bi,Q4aiii/iv/v,Q5av/vi), job78961queued underheavychecks/renders; collectlive-app-graphs.log thenvieweverysheet. Q5avi actualpairviewedandrecordedcontextrevision; its owntextpresent.

Q11bi andQ11biv questionfigurePNGbytes verifiedidentical toclippedQ11bii (MD5cf1ea3bdb6a537f6538ea4f6c4e69cfd). Extend same source-figure rectangle forALLTHREE, preservingpercardlabels/words/marks. Pending52972scriptupdatedbeforelaunch toverifythesesiblinghashesandrecordscope; inspectactualreceipt oncompletionin caseoflaunchrace. Sourcecropgeometry83,436,504,482, original85,436,502,476. Onlyoneboundedsourceimage neededbecausebytes/sourcegeometryidentical, butthreefuturewholecardreviewsowed.

Futurefull PCLIVE/PCLIVEDARK samplesnow144cards576views: original141plusQ4aiii,Q11bi,Q11biv. Currentimmutable137-cardpreviewrununchanged; fourbookletcasesstillheld. follow-up-app-targets.json listsadditional3. Current25pairs sourceacceptancedoesnotapplytofuturechangedcards.

Newbind-preview-evidence.py completed:137actualgenerateddeckpayloads withresolvedcutstacks/printedWords/figurehashes and920UI-filehashes in app-review/preview-content-bindings.json SHA25f8a48bf5e3d671356fc3251565a243568b7d31a66f8bdf8303aade5e91dd6e. ThisisprovenanceONLY, noautomaticacceptance. Compareagainstfinalrelease; anyrelevantdifference requiresinspection/recapture. Avoidunnecessaryrepeatofunchangedacceptedviews.

Activejobs remain69836captures,52972Q11source/inkrefinements,1057deferredtopictrial,78961graphrefinements. Allthreeboundedjoblogs werestillemptyatlastcheck; no duplicate runs. PR6holdunchangedafter594merged, next592slot; no newremotepolls/CI. Userindicator decision andorganicsecondreadstillpending.


## Bounded jobs collected and source refinements accepted — 2026-12-15 03:00 UTC

1057exit0: deferred topic/source trial passed.144cards964marks95/95parts; exactly19topicIdchanges, allothercardfields exact; all33figurebytes/metadata exact. All144filingchoices exercised through currentcanonicalfiling;10headings differautomatic, all10ownquestions/rows reviewed. SourceLEDGER andauthoritativecards updated inOUT only, plus19topic-onlysync todeferred-cuts/authored.json. Proof topic-repair-complete.json (ledgerSHA58676fc335492249a4e49c27105c9d6dfbf25002a53328e9d9cafa2e45919565;cardsSHA0b6d538a2aa36d31522530b7f6d1f77f8671e277fe2406c084282a33fd90fcc8). Captureplan sourcehash refreshed with provenance; noextraCI/tests rerun. Do NOT rerunapply-reviewed-topics.py orprepare-filing-review.py unchanged afterthissuccess. Explicitfilingreasons refined for7of10differences; headingsunchanged. Future5scorertests and52card208viewplan stillunrun. TargetedfutureUIinteractions added forprism3/9vs9/9,compound18/19/22,watts0/3/5/6andpendingindicatorpair.

52972exit0: Q10biv/Q11biiisourcecuts andexpandedreactionquestionfigure passedboundarychecks. Q11biiisheet andexpandedfigureactuallyviewed;completepriorDrawsentence/fullownfunctional-groupask andcompletebottomrectangleborders accepted. Receipt correctlycoversALLTHREEbyte-identicalQ11bi/ii/ivfigures. Q10sourceviewwaspreviouslyacceptedandnowinkcheckpassed.78961exit0: all6graphrefinementstacks passedinkchecks; bothsheet01and02personallyinspected, allcompleteaxes/tableborders/data/fullgraphinstructions/ownasks accepted. app-refinements-source-accepted.json consolidates8source-stack refinements;3questionfigurebounds separatelyaccepted. These remainSOURCEacceptance only, replacementappcaptures owed. Original61accepted-proposals.json deliberatelyunchanged becausecurrentpreviewcaptures859a.

New85825runs trial-app-refinements.py throughheavy, loglive-app-refinement-trial.log. Itloadsimmutablepreviewreader/ledgers read-only, lifts4newgraphreferencecontexts exactly, applies3expandedqfigurebounds in-memory, andrequiresall1732025HLcards exact exceptthe4expectedstems pluscleanprintedcensus. Noimage/productionwrite allowed. Collectitonce; iffailedinspectapp-refinement-trial.json. Futureminimalledgeroverridesmustberebasedontoactualrelease, notoverwritepostPR7/deferredreader.

All32readyquestion-viewpairs nowpersonallyinspected:16acceptedpairs(8cardsbothdevices/themes),16pairsneedthepreparedrefinements(8cards). Q5av/vi darklastviewed/recorded. Thisisquestion-presentation review ofchangedcontext/crops, notaclaimofreleaseornewscoringacceptance. 69836hasfinishedfirst2groupsandcontinuesremaining16FIFOgroups;immutable859aunchanged. Newfullfuturecapturetarget144cards576viewsincludes3additionalsiblings/graphcard; current137rununchanged. NoCUAactivity,SECrequests,deletionsorinstalls. Latestpusheduncheckedbackupa07a1a0predatesthiscompletion; snapshotupdatedsourceproofsnext.

## Independent filing gate corrected — 2026-12-15 03:14 UTC

PR6 remains at pushed head103c86a7d0 but is **not yet merge-ready**: the first-read filing choices lack required independent readings under CARD-STANDARD §9. Read-only evidence audit found308 PR6 cards needing a second reading (254 uniquely agreed),328 PR7 (276 agreed),and144 deferred (no deferred Atlas mapping). Concrete blind packets and exact current-card/source hashes: `physics-chemistry/codex-20261214/independent-filings/REVIEW-REQUEST.md`. Please assign eligible existing terminal(s), PR6 first, without a new helper or ownership change. No second-reading result claimed. The separate live66 comparison still has23 third readings pending; do not duplicate that task. PC will not open/merge PR6 until this gate and the existing release order clear. Source, scoring, photo and successful test evidence are preserved; no redundant CI started.

Live66secondreadingcoordinatorhasha28b09d validatedallIDs/sourcehashes;43agree23differ. Comparison and PassCpacket inlive-fixes/organic-readings-comparison.json,organic-third-reading-input.json (SHAbf7c89ef62a1ec10d728b0131e5e3381a49808b4d533282fe798c2bb2d7548a2). Coordinator/ownerineligibleforthird. Packets prepared,notdispatched;sharedSTATUSrequest. Firstreads distinguish recordedownerdecisionsfromindependentapproval. Do not claimPR6readyuntilreceived/settled.

## Live app follow-up and reading packets — 2026-12-15 03:16 UTC

85825collected0: canonicalin-memory173card2025HLtrialpasses172parts;4exactgraphstemadditions+3Q11reactionfigurebounds,allotherfields exact,activepreview859aunchanged. Receiptlive-fixes/app-refinement-trial.json. 74021queuedthroughheavy:2spectrumsourcecrops+onephotonsduplicated/unrelatedstemremovaltrial,loglive-app-spectrum-review.log. Current48pairsallpersonallyviewed:26accepted,22revision/reopened(24cardsboth themes/devicepairs=96questionviews). Allgroup2viewsdone;group3onwardremain.69836continuesimmutable137cardcapturequeue.97560uncheckedbackupqueuedincludesnewindependentfilingpackets;collectno duplicate.

Coordinator03:13claimedPR6blind308reading;MathsPR7blind328reserved,growthlive23thirdreserved,deferred144unassigned. Originaldispatchtoolreads showedcompleted/notLoaded, but eachnewgrowth/Mathspacketdeliveryfailedactivewritercode-32600 once;noack/noresult,noadditionalretryorCUAbypass. RecordingsArabicreservationunchanged. PR6holdnotmergereadyuntilreadingssettled;releasequeueupdated.

## Capture resume — 2026-12-15 03:24 UTC

69836collectedexit1aftergroup3light16/16success. Bashwrapperstoppedbetweenlight/darkwithpartialpath/Caches/...afterin-placebattery-guardedit;appHEAD/dataunchanged. All112existingcapturelogsverifiedstrictDONE,emptyflags,859ahead;retainandletcanonicalcaptureskipthem. Queuer now freezes wrapperbytes to SHA-namedimmutablefilebeforelaunchandchecks bashsyntax. Resume frommissingdarkgroup3, notduplicatecompletedcaptures.97560backupcollected0,pushed8a316ea0a442124a6e8e6cc4aae658533a8d93ef(467projectfiles356helper/reviewfiles),nevermerge.

## PR6 independent comparison — 2026-12-15 03:28 UTC

Validated all308 coordinator readings against exact IDs, unchanged input/first/evidence hashes and every listed source-image hash.282 agree;26 require an eligible third reader before PR6 release. Packet: `physics-chemistry/codex-20261214/independent-filings/PR6-THIRD-READING.md`, inputSHA268783560fa6a1ecaa5fe4f4b4c1716f282ce90adf08348261ed6ff656590de6. Please assign an eligible existing active lane when its current work permits; PC owner/coordinator are ineligible. Existing growth/Maths reserved-packet sends were also rejected by the original dispatching terminal, active-writer code-32600; no delivery or bypass. This26-card request is unassigned, not running. Separate live23thirds and PR7second328 remain under their existing claims. No source/release mutation or duplicateCI.

compare-independent-filings.pypr6exit3meansvalidcomparisonawaitingthird,notfailure. First/evidencehashesnowfrozeninaudit-summary. OutputsecondSHA5df2777a4c0ea6774edb620de08fe47c4ca592618652661def0caa95c30098a0. All308validated;282r2agreements+26third. Original254unique-evidenceasksunchanged. No resultsappliedyet;needr2/r3persistedinwriter/reproduciblefilingswhenfullysettled.

## Live follow-up checkpoint — 2026-12-15 03:29 UTC

98872collected0 andcoilsourceimagepersonallyaccepted: twoexactown-asksegmentsafterwordthe,preservedfullcoils/context,0inkfaults. Consolidatedapp-refinements-source-accepted.json now11stacks(original8+2spectrum+1coil). Fivecardstemchanges(4graphadditions+photonsremoval),3reactionfigureboundsallcanonicalin-memoryaccepted. Activepreviewunchanged. Receiptapp-refinements-preparation-receipt.json; apprecapturestillowedfor15uniquelyaffectedcards(3newfollowuptargets+12original).

70083activecapturequeue,resumedafter69836wrapperfailure. ImmutableSHA-namedwrapper; group3light16skipped,missingdarkcapturescontinue.15254queuedread-onlybooklet-cutterdiagnostic;84062queuedcanonicalbooklet-authoringtrial. Sharedbookletcommit6c0533acceptedlocally355checks32views; noPR/deploy; sourceownercheckingcuttercompatibilitybeforefourcardattachments. Do not editsharedbookletcode;coordinatorownsit. Latestbackup8a316ea0a442124a6e8e6cc4aae658533a8d93efpushed,butpredateslatercoilsreceiptsandbooklethelpers.

## Booklet integration diagnostic — 2026-12-15 03:33 UTC

Read-only integration diagnostic15254passed and shows a concrete compatibility issue: all4registered booklet sources are resolved by the picture cutter as2026OrdinaryexamPDFLC023GLP000EV.pdf, then reported `page out of range` at source1 for pages80–82. Existing source0 question crops are exactly preserved in ordinary/table-fault modes; no card loss or UI failure claimed. Packet: `physics-chemistry/codex-20261214/live-fixes/BOOKLET-CUTTER-FINDING.md`; diagnosticSHAa8a433a206497704ac3843000bb6813a5405fa21266413eb27b10f8a51e35c57. Please extend shared booklet support to keep reference documents out of exam-question cutting/fallback, with focused actual-cutter regression. PC has not edited shared code or applied attachments. Existing32reader-view acceptance remains usable if rendered inputs/code stay exact.

15254collected0.84062canonical4cardattachmenttrialstillqueued/running. Currentcapture70083continues,group3completeawaitingcollect;64pairsready,63personallyrecorded,darkQ9civnext.

## App review through group3 complete — 2026-12-15 03:34 UTC

All64readyquestionpairs personallyinspected/recorded:40accepted,24revision/reopened(12originalcards). Actualphone/laptop/light/darkquestionviews128,32cards.3extraappfollowuptargetsbringrevisedcardset15. CorrectQ9civofficialpaper11personallyviewedphone,hashinapp-review/official-page-checks.json.70083nowqueuedgroup4(zero-based),preservesallcompletedcaptures; noactivepreviewmutation. Sourcecompositionexpected640cardsstill101changed539unchanged;combined63handcuts(original61plusQ4aiii/iv),41removals. Filesapp-refined-expected-live-cards.json/app-refined-page-choices.json,receiptapp-refinement-composition.json. Bookletattachmentsnotyetincludedinthiscomposition;3reactionPNGboundsarecataloguedseparately.

## Booklet subject authoring trial accepted — 2026-12-15 03:37 UTC

84062collected0: all148current2026OLcards/149parts reproduceexactlywithonly4additionalSourceMaterialsattachments; IDs/rows/marks/otherfieldsunchanged,noactualwriter/previewmutation. reader-booklet-attachment.patch isonlyboundedsubject-readerinsertion;rebaseontopostPR7/deferredreader,neverreplacewholefile. Receiptbooklet-authoring-trial.json. Sharedcutterfailurestillpendingcoordinator; wholecard4device/themeviewsandreleaseowed. Composedfutureexpected640cardsatlive-final-expected-cards.json now104changedfromoriginal;receiptlive-final-source-composition.json. Thisisexpected-sourceprepareddata,notappacceptance. 38868uncheckedbackupqueued;70083capturegroup4(zero-based)continues.

## App review and independent-writer preparation — 2026-12-15 03:54 UTC

75 ready question-view pairs personally inspected:48 accepted,27 revision/reopened. New actual light findings:2025OLQ10(c)(iii) lacks its inline table (flattened prose);Q10(c)(iv) still carries irrelevant tall pipette/table/27-mark section crop;Q12(a)(i) has a tiny own Identify ask. Titration source proof88457 queued, oxygen crop plus picture-removal canonical trial55581 queued. Do not edit their scripts while running. Active capture70083 remains immutable859a, group4dark; all earlier DONE captures retained. New proposed source work remains separate from original11 accepted refinements. Expected future after acceptance:64 final choices,42removals,13 app-refinement stacks; these counts are NOT yet source accepted. Existing144 target cards already include these3, so no additional sample targets. Actual official2025OLQ10biv page12 personally inspected and hash-bound.

Read skill/design references again: approved Mark Bank frame retained, no UI/style change. Discovered source scoring notes on2025OLQ10(c)(iii)/(iv): formula-only4 if noothermarks, and salt-separation partial3. Currently notes only, controls investigation remains separate from context-only104-card source expectation. Original scheme18 render included in88457; inspect before proposing score changes. IDs/concepts/totalmarks remain fixed.

Composed original+accepted app+booklet source ledger inputs into live-fixes/live-final-ledgers.patch (106 minimal ledger entries;104 expected authored changes), SHAa7f68d8fc68684f28f05dd904b324b61a27713cd9458650a2f3a3ccabbf94cce. Replaces old live-repair-ledgers.patch, never apply both. This version predates the3 newly observed app fixes/scoring investigation; must incorporate after source proof. No source/release mutation. reader-live-repairs and reader-booklet-attachment remain tiny separate insertions rebased onto final reader; shared booklet cutter fix still owed.

settled_filing_support.py and prepare-settled-filing-integration.py prepared OUT only for persistent r2/r3 methods, one/two headings, source-hash validation and canonical expected deltas. Preparation correctly refuses PR6 while third decisions absent (exit2); no patch or production writes. Trial28607 queued through heavy with actual282 agreed readings,26 still held; prove all4209heading choices and3927 unrelated filings exact. Collect writer-trial.log once. PR7/deferred preparation intentionally strict about independently read card hashes. No new reader delivery/slot claim. Main PR6 tracked tree remains clean.38868 backup remains queued; captures and these proof jobs are serialized.


## Continued source and app review — 2026-12-15 04:14 UTC

Collected prior jobs:38868 exit0 pushed unchecked backup44cb8215f07f9561798d4b29c7f41bea50e1f868 (467 project files,389 helpers);28607 exit0 proved282 agreed independent filings persist as r2 while all4209 headings and3927 unrelated filings remain exact. No production filing changes. PR6 still awaits26 eligible thirds; no new result/assignment observed. PR7 Maths328/live growth23 delivery issue unchanged; deferred144 unassigned. Shared booklet cutter correction pending. Latest Arabic compact state04:06 has590 verify-web pending under its existing watcher/finisher; release hold unchanged.

88457 and55581 exit0, original source sheets personally accepted: Q10ciii complete titration table/reaction/givens/own ask, Q12ai complete oxygen apparatus and enlarged own ask. The source ledger trial confirms Q10civ sourceMaterial-only removal,147 cards147 parts,146 others exact. Consolidated app-refinement source acceptance13 stacks; final prepared64 cut choices42 picture removals plus3 reaction-figure bounds. Source-only final expectation640 cards104 changed536 unchanged SHA1fe069d8ff562654ddc1b66c9dc23f37374bc083f3bb6170a66dd19c87e8a334. Current minimal106-entry ledger patch SHA68804b0b9d32d22dfafe0deabd15efbdd78f6f6e01b65d12cd19c1ff156e65c9 supersedes earlier source patch. These compositions predate the new long-jump/table findings below and the proposed two scoring changes; do not treat as final release acceptance.

Original2025OL scheme18 and actual revealed controls personally inspected: Q10ciii formula-only4 if no other credit; Q10civ partial3 within total6. Active77443 trial-live-titration-scoring.py through heavy, loglive-titration-scoring.log; collect without duplicate. Keeps IDs/totals and printed numeric inconsistency, adds source note and guarded published controls. Future physicsChemistry2025TitrationAwards.test.ts prepared, not run; imports actual future deck. Rebase tiny controls patch onto post-deferred reader preserving earlier source gates. No active-preview mutation.

70083 completed capture group5 (zero-based), continues remaining FIFO groups. All96 ready laptop/phone pairs personally inspected and recorded:58 accepted,38 revision/reopened,192 question views. New findings:2025OLQ12bi matching table/own ask too small on phone; Q2bi/ii/iii previous context repair shortened two source sentences and omitted labelled jump diagram. All three original asks/marks remain unchanged. Original paper3 personally rechecked; full exact sentences/diagram will be restored. Proposed four source stacks plus3 context/source-attachment repairs queued25445 via heavy, loglive-app-athlete-table.log; currently no source/app acceptance. These3 card removals must be withdrawn only after successful source trial. Existing144 future sample targets already cover all four, no sample additions. Source refinement counts/composition must update after success. No release/source worktree mutation.

Snapshot helper now includes titration/oxygen/athlete-table receipt folders and writer-trial metadata, excluding image files. Latest backup44cb predates new accepted receipts/score trial and this checkpoint. Next backup after meaningful proof completion.


## App and scoring checkpoint — 2026-12-15 04:24 UTC

77443 collected exit0: canonical titration scoring trial147 cards147 parts, exactly2 controlled changes and145 others exact; identities/totals unchanged. Actual scorer preflight48353 queued using canonical in-memory rows on the real existing card identities and real SessionScreen scoring functions; full canonical deck compilation and actual control views remain owed. Preflight lives OUT/scoring-preflight, no release/preview mutation. Future release test remains unchanged and unrun against final deck.

70083 continues group6 (zero-based), currently late light capture, then dark. All103 ready question pairs personally reviewed:61 accepted,42 revision/reopened. New source refinements: Q3aiii full plane-mirror lead-in too small; Q3cii mirror/axis context and own virtual-image ask too small; Q4biii needs the exact earlier pressure-y-axis/volume-x-axis plotting instruction and a tighter full table/context. Original paper4/5 personally viewed. Three source stacks and one context-only trial queued13974, loglive-app-mirror.log. Existing app-refinement acceptance13/64choices/42removals remains the last accepted composition; pending4 athlete/table +3 mirror/graph source proposals are not yet accepted. Future compositions must include successful new context trials and withdraw Q2bi/ii/iii removals.

Original full Q12bi solution-table image personally viewed: existing options D and F omit their letters and wrapped description text. Seven exact source-cell options prepared, tariff6+5+2+2+2+2+2 and total21 unchanged. Trial46823 queued, loglive-matching-table-rows.log. No new marks invented. Q5aiv actual view has dangling The image shows… despite removed picture. Original paper6 personally inspected: its standalone complete0.40N force sentence and distance-doubling ask contain all data; prepare removing only the unnecessary full image-reference sentence. Trial55504 queued, loglive-point-charge-context.log; picture status and all rows/marks unchanged.

Broader read-only note inventory found74 live2025/26 candidate cards with partial/max/award conditions. This is NOT a confirmed74-defect count: some conditions may already be represented by existing rows. live-scoring-candidate-audit.json records exact current hashes/notes. Evidence-only original source-unit/page rendering44215 queued, loglive-scoring-source-review.log; excludes authoring writes, source/scoring approval still owed. Include newly observed Q4biii max3-without-graph in this source/control audit. Preserve all exact IDs/totals and condition scope; never grant a whole-answer partial award separately on each row. Known two titration repairs retain their existing source receipt.

Active jobs:70083 immutable captures;25445 athlete/table source+three-context trial;48353 actual scorer preflight;46823 matching descriptions;13974 mirrors/pressure graph;44215 scoring-source evidence;55504 force-only context. Collect each once, no duplicate runs or edits to queued scripts. Notes/helpers/receipts are OUT only. Resource check04:14:19GiB free,100%AC. Snapshot helper includes new receipt/preflight/source-evidence folders, excludes images/node_modules; next backup queued after this batch to capture durable receipts, never merge backup.

Latest shared state: Arabic590 merged effa1741e582f2beee789e56f1cbf26993796ef0 at04:18; its existing main watcher owns deploy. Remaining595→596→PC PR6 (still26thirds). No new independent filing files or booklet-cutter fix seen; no duplicate prompt/CI.


### 04:26 UTC continuation

All111 ready question pairs personally inspected and recorded:64 accepted,47 revision/reopened. Group6 only dark Q5bi still capturing. Q5bi actual light view carries all four words and blanks but flattens the original word bank/dotted statement into prose behind a source-page button. Original paper6 personally inspected; exact inline word-bank/statement source crop queued43132 via heavy, loglive-app-ohms.log; no authored-card/scoring delta. Three late dark findings match light and are recorded. Snapshot73053 was queued before43132: it will back up the proposal/root helper but may predate its receipt. Do not edit the queued snapshot script; add app-refinements-ohms-review receipt folder after73053 completes.


## Batch collected and source composition refreshed — 2026-12-15 04:39 UTC

25445,13974,43132,55504,44215 and73053 collected exit0. All five new source sheets personally viewed:4 athlete/table stacks,3 mirror/pressure stacks and1 Ohm’s-law word-bank stack, all0boundary faults, exact complete words/figures/borders. Consolidatedsource acceptance now21 app-refinement stacks. Source-only canonical trials confirm three full long-jump stems/attachments, one prior plotting instruction and one complete irrelevant image-reference sentence removal; all other fields/marks and unrelated cards exact. Current expected640 source-only cards now102 changed538 unchanged (three rejected shortenings return exactly to original), SHAe071b13cdbe6e353365c98c3952f8c6154351fe478fc7a50b8f12483c00248b3. Combined68handcut choices39removals (withdraw3long-jumpremovals),3reaction-figurebounds,4bookletattachments. Minimal107-entry ledger patch SHAa3d58594b61899f088e1f5ab5d70dbbc1318c24e715ef7392fa274ee2aace138; supersedes earlier patch. No rows/scoring changes in this composition. Fullcombinedgeneration and all revisedappviews owed.

44215 prepared77 exact source units on29 original scheme pages,0missing, hash-bound in live-fixes/scoring-source-review/evidence.json. This includes74 candidate partial/max/award cards plus table and long-jump scheme checks. No new74-card source/control approval yet. Review originals and actual row semantics before changing any condition.

46823 failed its guarded comparison: five originally correct rows were inadvertently relifted, and multiline region-text sorting displaced BF3/molecule and helium plus clipped three. No release writes. Retained first diagnostic; proposal now preserves the five existing correct source lines and lifts D/F only as separate exact letter/each printed line/answer cells. Corrected trial67333 queued.48353 failed before any test assertion because Vitest could not resolve external-root setup.ts. Corrected73004 uses the existing real project config and a guarded exact temporary test, removes only that created file afterwards; canonical trial rows on real card identities, real scorer, no production data change. Both results pending; do not claim passed.

73053 pushed unchecked backupe945f344a1684f139a56eb8235aeb3f07d9ce886 (467projectfiles426helpers); never merge. It predates the latest acceptance/composition/failure fixes. Snapshot helper now includes Ohms receipt folder after completed backup. Active70083 immutablecapture group7(zero-based), latest114 ready pairs all personally inspected:65accepted49revision/reopened. NewQ5bv finding: full circuit/own ask readable, shared intro too small; bounded source refinement still to prepare, inspect vi/vii first-region geometry before extending. DarkQ5bi repeats word-bank issue, already source-accepted but app view pending. No new capture sample targets.


### 06:12 UTC continuation — canonical/source checks and isolated composition

Collected80945: all11 actual-scorer alternative tests passed, including mutually exclusive full/partial routes,32formula-credit combinations and12C-label deductions. Collected51135: one2025OLQ2cii precaution partial3 canonical trial accepted, all639othercards/identities/totals exact andfourcensuses clean. Focused actual-scorer precaution test72496 is queued, do not duplicate. Original-scheme condition inventory31631 found78alreadyreviewed/pendingunits, oneprecautioncandidate, nounmatched. Fourconfirmedwholecardcaps now include2026HLQ3biv cap4; existing shared-owner packet updated, no response/dispatch/helper. Final control inventory82targets, union212cards/848device-theme states; reuse exact-bound unchanged evidence, do notblindrecapture allsource pages.

Collected77464 and45660 exit0. Allsix2026context stacks andtwothermometer/graphstacks personally source-inspected and accepted. Three2026contextcanonicaldelta: restoreQ3bi tableattachment, includeQ3biv fullpriorgraphinstruction, replaceQ12diii maskedfigure withcompleteoriginalprinted stack. All169other2026HLcards/scoring exact. Current accepted app-source refinements40; original61compose74cuts,38finalremovals (Q3bi removalwithdrawn), twoactivefigurebound changes. The oldmaskedQ12diii imageproof is superseded, not finalacceptance. Source-only expected640remain102changed538same withbooklet,108minimalledgerentries. Patch4990ee769d76d33f1420ac08df8fa782fef5f07da1deac16d133a407c74859f0, expectedcards14637c7c0f7d573b2b8af8f451659fc02699dc99ba67d8ffc1856391ab5abed0. Allscoring remains separate in thissource-only expectation.

192actualquestionviewpairs personally inspected/recorded:90accepted,102revision/reopened;384deviceviews. Newlyseen2026HLQ5bv missing priorgraphinstruction;Q5ciii tinyphoneprint;Q6bii/iii tinytableprose withQ6biii extraneous examheader andmissingplotinstruction;Q6bv/vi missinginlineTl208equation;Q6civ/v tinytext andv33subtotal. Originalpaperpages6/7/8personally inspected. Eight exactsource proposals andtwo exactgraphstem additions queued30983; no acceptanceyet. Activeimmutable70083capturequeue remains859a, lastreportedgroup12completed/group13queued.

Preparedcombinedliveauthoring trial79048 throughheavy: composes acceptedsource overrides,63scalar+9alternative+1precaution+2titrationcontrols (75distinctcards), matchingtabletext; precisely whitelists75rowawards/ninealone routes while preserving2013Q9 anddeferredguards. It compares all640livecards plus1492013HL and144deferred againstpreservedexpectedcards, withproductionwriter disabled. Noresultyet. Doesnotinclude pendingthermal/nuclear proposals orpendingsharedcaps; neverapplycombinedreaderwholesale overfuturePR7/deferredreader. Allapp/compileddeck/releasegates stillowed.

06:09resource21.7GiBfree100percentAC. Allfourindependentfilingresultfiles absent;bookletaccessnote unchanged03:17 (cutterfindingstillpending),releasequeue unchanged04:41,PCyieldtoEnglishafter595/596stands. NoPR6mainrefresh/PR/CI. NoSECcalls,helperagents,otherterminalpromptsoractivepreviewmutation. Latestcompletebackupstill ef912a7e388ebfe5aa32a72b7ec3fbac6bb46d72; subsequentcheckpointbackupneeded.


06:14 UTC: Prepared physicsChemistryLiveAwards.test.ts against final compiled CARDS, with no row overlay or filesystem-plan imports:63scalar checks,9route checks,2formula-combination checks,1C-label deduction,1matching-table check over128selections plus duplicate/invalid selections. This is NOT run against the current pre-fix deck and is not a pass claim. Existing two2025titration tests stay separate. Final-awards-test-preparation.json binds expected sourceplans.


### 06:23 UTC continuation — combined trial passed

79048 exit0: combined authoring trial933cards passesexactly, including640live with75distinctcontrolrepairs+matchingtext+accepted40-stacksourcecomposition,1492013HL unchanged,144deferred unchanged, allsixcensuses clean. Productionwriteguard/indexpreserved. Artifacts combined-live-repairs-trial/cards/ledger-overrides.json,pc_all-combined-live-trial.py,reader-combined-live-trial.patch. This proves composition only, not fullfiguregeneration/finalcompileddeck/app/filing/caps/booklet/releaseapproval. No repeatneeded unlessacceptedinputschange.72496actualprecaution scorer1/1passed.

30983 first8-stackthermal/nuclear/circuit sourcecheck stoppedontiny standalonepartlabels/oneword, before authoring. Preservedfirstattemptproposal/log. Corrected14tinyfragments byjoining adjacent same-original-line regions, queued52194; nofinalacceptanceyet. Prepared12furtherinterference/titration/gascrops andthreeHLstemrepairs, queued51359. OriginalHL8/11,OL2/12/14personallyseen. Newcontextrepairs:Q6dvfullprecedingwavelengthask;Q9cii fullaverage-volumeinstruction;Q9cv restoreDescribehowtodanglingdilutionfragment. No scoringchange.

85359 prepared224pairs; all224nowpersonallyinspected/recorded:98accepted126revision/reopened,448deviceviews. Light/darkgroup12/13findings agree. Remainingactualcapturegroups14–17 still70083; active859a immutable. 67564pusheduncheckedbackup308232a4b3511a012ca08647cab58cc95d86e9e1,467projectfiles519helpers,nevermerge. It predatescorrectedthermalproposal/new12cropbatch/latest32pairreviews; do notclaimlatestbackupcomplete.


### 2026-12-15 06:46 UTC — source/app continuation

19378 collected0, prepared240pairs;51359 collected1:12cropstacks boundaryclean but two long concatenated ledgerstems failed original-source lift. Firstattemptproposal/trial/logpreserved. Corrected only segmentation at existing originalledger passageboundaries, identical joinedtext;36270collected0:172cards183parts,threeexactstemrepairs169othersexact/scoringunchanged. All12sourcesheets personallyinspected andaccepted.

52194thermal8batch previouslycollected0; sixsourcesheets nowallpersonallyinspected andaccepted.4724glassblocksourceproofcollected0;onesheetpersonallyinspected,fullray/normal/A/B/C/30°/19.5°context andownask,noinkcut. Acceptedapp-source refinements61total; these21lateststacksnotyetincomposed40-stackexpectedcards/patch. Original61proposalsimmutable.

43287collected0(lognamedlive-app-pairs-0648.logdespiteactualstart06:38):256pairsready,all256personallyinspected/recorded:118accepted138revision/reopened,512deviceviews. Latest16pairsof2026OLQ5/Q6 foundfivecardsneedingrepair:Q5aivmissingfullprior3-hourinstruction;Q5bi flattenedwordbank;Q5bii/iii tinyowntext;Q6ci tinymatchingprose/bank. Originalpaper6/8personallyseen. Fourprecisesourcecrops andtwoauthoreddeltasqueued70179throughheavy,loglive-app-electrical-gas-table.log. Q5bi pictureTrue/page6withdrawsoneoriginalremovalwhenaccepted; Q5aivaddsfulloriginalprioriiiask.148cards149parts,146othersexact expected,NO resultyet. Do not claimtheseaccepted.

Preparedcompose-next-source-refinements.pywithfrozen40-stackbaseline/source-composition-40-baseline. It nowrequires65acceptedstacksincludingpendingelectrical/gas,6newstemchanges/1restoredattachment; notrun. compose-final-ledger-overrides.pyextendedwithtyped2026HL/OLtrialinputsandboundexpectedcount,notrun. Existingcomposed40-stackdata/933cardcombinedpassunchanged. Reruncombinedtrialonlyafteracceptedinputsarecomposed. Snapshothelperincludesnewreceiptdirectories/frozenbaseline; latestpushedbackupstill308232a4b3511a012ca08647cab58cc95d86e9e1,doesnotinclude thischeckpoint.

70083stillimmutable859a;16groupscompleted,remaining17/18captures. Noactivepreviewmutation/newgeneratorrun. Nextpreviewmayincorporateacceptedsource+75controlsforactualcompileddeck/UIchecks onlyaftercurrentcapturesfinish; booklet4andwholecapsremainheldforsharedowner. Existingfinalcompiled76tests+2titrationpreparedbutnotrun.

Lastcompactsharedgatecheck06:35:allfourindependentfilingfilesabsent,bookletworkunchanged03:17,releasequeueunchanged04:41;PCyieldtoEnglishafter595/596stands.21.5GiBfree100percentAC. NoSECcalls,agents,terminalprompts,mainrefresh,CIduplicationorPR6releaseclaim.

06:50 UTC: Prepared generate-next-isolated-preview.py, notexecuted. Requires all18oldcapturemarkers/all274personallyreviewedpairs, latestacceptedcombinedtrialSHA andmatching sourcecomposition. Isolated859abranchonly; builds75controlrepairs+acceptedsource whileomittingfourpendingbookletbindings, regenerates4sittings/PNG/deck/cuts, comparesall4209cardsandunrelatedcuts/UI, checks76+2finalcompiledtests. Exactreaderpatchisforthispreviewonly,neverapplywholeoverfuturepostPR7/deferredrelease. AddedgeneratedReaderSha256/trialScriptSha256bindingtothenextnecessarycombinedtrial; existing933passnotrerun. Lastcompactgatecheck06:50unchanged,nostartedreviewfilesorbooklet/capfix.


### 2026-12-15 07:13 UTC — complete first preview review and next build

All 274 laptop/phone pairs personally inspected and hash-bound (548 question views): 132 accepted, 142 requiring revision or reopened. The final two reaction crops passed source-boundary checks and personal source-sheet inspection. Accepted app source refinements now 67, composing 82 hand-cut choices and 37 removals. Source-only expected changes remain 100 without booklet / 103 with booklet; 109 minimal ledger entries. No scoring changes in that source-only composition.

59725 collected exit0, but its radiation-context proposal is withdrawn as a no-op: before and expected cards were identical and all four actual views contain the full alpha sentence. Original diagnostics preserved; corrected receipt reports zero actual changes. Not included in composition.

50462 collected exit0: updated combined canonical trial passes all 933 cards, including 75 controlled live scoring repairs, all 149 preserved 2013HL cards and all 144 current deferred cards, with six clean censuses. Original 40-stack combined proof preserved separately. Job17283 is now generating the next isolated preview through heavy.sh; writers/deck completed, pictures in progress at last compact read. Collect without rerunning. Final compiled76+2 tests and actual revised source/control views remain owed. Do not edit the running generator or its bound inputs. Preview branch remains NEVER MERGE.

Prepared prepare-next-app-plan.py and capture-next-preview-group.py: bind actual committed deck/cuts/PNG/UI, capture changed questions and newly restored source pages, press every scalar award through visible controls, assert selected state and displayed score. Complex route/table interactions remain separate. Helpers are syntax checked but not yet run. No automatic visual acceptance from matching hashes.

Last compact external-gate check: PR6 26 third readings, PR7 328 second readings, deferred144 second readings and organic23 thirds all still absent. Booklet cutter/shared caps response absent; release queue unchanged04:41, PC yielded to English after595/596. No PR6 main refresh, new CI watcher, SEC requests, helper agents or duplicate terminal prompts. Resource check20.9GiB free,100percent AC. Latest completed unchecked backup remains308232a; next checkpoint backup still needed.


### 2026-12-15 07:22 UTC — compiled preview saved, actual controls starting

17283 first preview build completed writers/deck/cuts but tests stopped before execution on unsupported --minWorkers. 85121 resumed only tests with --maxWorkers=1:77/78 passed; matching-table test caught card2025OLQ12bi dropped because complete D/F strings were missing from generated scheme provenance. The source-read region options were correct, but pc_all._rows appended joined options only for years<=2022. No test expectations were weakened.

11977 collected0: narrow guarded addition for only2025OLQ12(b)(i) row1 exports all seven source-read options to scheme proof;933-card combined trial still exact, all six censuses clean. Previous67-stack trial/code preserved atcombined-67-first-proof. 39425 recovery collected0, generated undernext-preview-generation-v2 with explicit hash-bound starting state. Rebuilt affected2025OLwriter/deck/cuts and tests, retained three unaffected writer proofs. All4209 authored IDs present in actual compiled decks,zero drops;78/78 compiled tests pass. SharedUI920filehashes unchanged.82handcut geometries exact including holes and valid sourceIndex-1 for unattached printed question;37removals absent;unrelatedcut/choice changes zero.

Preview commit 90ab70798de64a201668c7244c4f01b0b77de357 pushed onwip/pc-live-preview-20261215;21explicitfiles,trackedtreeclean,NEVER MERGE. This is actual-app review only,not finalrelease. MainPR6 branch103c remains untouched. Booklet4bindings omitted pending sharedcutter;wholecaps andfiling gates remainheld.

Prepared/frozen app-plan has141capture cards in18groups:138neednewquestionviews,64scalarcases and12route/deduction/matching cases,66exact question/rendering/asset reuse candidates backedby earlierpersonalobservations.25new/changed original-page dialogs are included;unchanged dialogs not reopened. capture-next-preview-group.py andnext_preview_interactions.py use visible controls/read-onlyDOMassertions, all4device/theme states,partial/full/reset and exclusive routes. Pilotgroup0 queued as95747 throughheavy;collect once. No app/control acceptance yet. Do not edit plan/runner/module whilequeued.

Snapshot helper expanded to include new receipts and prior failure proof. Next uncheckedbackup toqueue;308232a stilllastcompleted until its successor succeeds.


2026-12-15 07:27 UTC:14252collected0,pusheduncheckedbackup8b01e1b27a532c0585c6bcdfcfb04a6cb5a1d52b (467projectfiles,616helpers).95747pilotcollected1 before any successfulviewmarker: the runner looked for the StudySession aria-livefooter, while this realcard screen uses #mark-bank-grade-guidance and initially says No marks selected yet. This was a harness assertion error,not a productscorefailure. Originalimages/log/plan/cases preserved in next-preview-generation-v2 initial-guidance-diagnostic artifacts. Corrected checks read visiblegradingtext, explicitly choosezero, verify allawards andreset; routedcases explicitlyzero afterclearingfullroute. No app/code/testexpectation changes.68748correctedgroup0pilotqueued;do not edit its plan/runner/helper.

Preparedqueue-next-preview-captures.py (requires successfulpilot marker;notrun) and review-next-preview-pairs.py (prepares actualpairimages,neverautoaccepts;notrun). Exactreuseprovenance checked66earlieracceptedquestions: all132pairs/264rawviews unchanged,14previewassetversionschecked,0faults;UI920hashesunchanged. Receiptquestion-reuse-provenance.json. This retains priorpersonalobservations only forunchangedquestionpresentation; newcontrols stillneed actualviews. Latestuncheckedbackup8b01predates these correctedcapturehelpers.


2026-12-15T07:44:31.907823+00:00: Alex explicitly approved the linked6-mark2022deferredQ10(b)(i)/(ii)indicatorcard exception: “Approve the linked 6-mark card”. Authorization recorded in deferred/linked-indicator-alex-approval.json. Implement exact correct3+3/reversed3 non-additive scoring; other gates remain.


### 2026-12-15T07:50:15.314590+00:00 continuation — capture recovery and approved linked indicator

68748 collected exit1 after28 successful original-probe views(7cards×4). LastQ4(a)(iii) called openshot but the probe only recognized the ordinary source button, missing the actual embedded Enlarge printed pages button. No app defect/no lost source: preserve diagnostic images/log. Shared probe and frozen plan left unchanged.9878 focused stable-readiness pilot collected0: all five question/page/revealed/award1/award6PNGfiles byte-identical to already personally inspected original captures, actual0–6/reset assertions pass. Accepted focused comparison stored. Separate probe-stable-source-controls.mjs adds embedded trigger selector only.

47783 now runs queue-stable-preview-captures.py through one FIFOheavy group at a time; it verifies and skips all28 successful original views, completes missingQ4views, then remaininggroups. Guarded runnercapture-stable-preview-group.py outputsapp-stable-captures. Do not edit active runner/probe/helper/plan/preview. Old slow/fast queue drivers neverstarted. Current preview90ab unchangedNEVERMERGE.

All26readyactualpairs personally reviewed:20accepted,6furthercroprevisions(two themes each forQ10biv,Q11biii,Q3bi). Originalpage13phone raw also inspected; light/darkrawsourcepixels same betweeni/iv. Some paired previews appear blank in image forwarding but raw originals contain all diagrams/text; do not report a missingdiagram without raw verification.62033collected0: cathode source proof0inkfaults,personallyaccepted complete narrowerintro/separatecellA/B andownask. Itsappacceptance remainsowed. Two additionalchain/graphsourceproposalsqueued1155; noresultyet. Keep allpost-preview amendments separate from frozen67compositionuntil90abcapturescomplete.

Alex answered “Approve the linked 6-mark card.” Authorizationrecorddeferred/linked-indicator-alex-approval.json. Prepared canonicalreader+ledger candidate underdeferred/linked-indicator, queued93171, noresultyet. Narrow post-generation authoringmethod combines unreleasedQ10bi/ii intoidq10-b-i-ii, exactsharedintro+bothromans,correct3+3route,reversedpair3alone. Expect143cards,964marks,95parts,142othersidentical. Existing144checkpoints/filingpacket preserved; independentfiling/captureplansneed follow-on binding oncecanonicaltrialpasses. No productionreader/cardwrites.

Last externalgatecheck07:44:PR6thirds26,PR7seconds328,deferredseconds144,organicthirds23allabsent;booklet/caps/releasequeue unchanged. PCyieldtoEnglishafter595/596stands. Resource20GiBfree100percentAC. NoSECcalls,helperagents,otherterminalprompts,mainrefresh/newCI. Latestpusheduncheckedbackup8b01predates these helpers/approval/reviews; nextbackupowed.


### 2026-12-15T08:08:19.193363+00:00 — linked candidate and continued source/control review

93886 collected exit0: Alex-approved linked indicator canonical candidate passes143cards/95parts/964marks, all142other cards byte-exact and all33existing figure bytes retained. Candidate artifacts are underdeferred/linked-indicator. Original144-card snapshots remain unchanged because earlier933-card proof receipts bind them.37833actual-scorer preflight remains queued; amended blind-filing/capture/checkpoint helpers are prepared and must run only after it passes. Final compiled-deck/UI/release gates remain owed.

71587 corrected chain/graph source proofs passed, both personally accepted; original failed cut-boundary diagnostic retained. Together withcells,3post-preview source refinements accepted. FiveBoyle/Ohm proofs46321, four spectrum/photons/coils proofs23676 andonecanonical photon-context trial63124 are queued; none duplicated. Photon change must pair complete original narrow-source crops with restored exact context and redundant wide figure removal; no source-only acceptance yet.

47783 remains the sole immutable90ab capture continuation. Groups0/1 complete; group2 nearing completion. All50currently indexed pairs personally recorded:26accepted24requiring further text-size refinement. Four2025OLQ1a light question/reveal/partial3/full6pairs accepted; allother new control views stillneedpersonal review.57924 queued paired-image preparation for newly completed captures. No active runner/probe/helper/plan/preview edit.

08:05resource19GiBfree100percentAC. Filing results remain absent. Releasequeue now also recordsArabic2016request07:50, after the existing595/596/English/PC sequence; PCyieldunchanged. No main refresh,CIwatcher,SECcalls,helperagents or terminalprompts. Snapshot helper includes new spectrum/photons/coils receipts; uncheckedbackup8b01stillpredates this work.


### 2026-12-15T08:16:33.277546+00:00 — linked scorer/filing checkpoint and108actualpairs

37833 collected exit0: all3actual-scorer linked indicator tests pass, including8claim combinations and non-additive reversed-pair3. Prepared amended blind deferred143packet underindependent-filings/deferred-linked, inputSHA3da4b5b2e4ed40dbe06bac8aa1f482510840fced4bbb2dac0fe107ef640d07c7; all142other payloads unchanged,143independentsecondreadings owed. Futurework now followsdeferred/CURRENT-CHECKPOINT.json. Linked samples51cards/204views prepared, notcaptured. Original144snapshots/samples/933proofbindings preserved. SharedSTATUS amendmentposted, no dispatch/helper.

46321 collected0: allfiveBoyle/Ohm source stacks personallyaccepted with0boundaryfaults. Post-preview accepted8total.23676 collected1: coil diagramrightedge clips ink; originalproposal/log preserved. Expandedonlythatdiagramrightedge to410pt, allother card/cropinputsunchanged; corrected16832queued.63124 collected0:173canonical2025HLcards, onlyQ6bv exact photon context restored/removeredundantwidefigure;172others/scoringexact. Its sourceProposalSha is retained againstfirstdiagnosticproposal; boundaryamendmentreceiptprovesphoton cutgeometryunchanged, do notreruncanonical forcoil-onlychange.

57924collected0:108actualpaired imagesready, all108personallyseen/recorded:78accepted30furtherrefinement (including6lenscontrolpairs withcontrolsaccepted/sourceaskreopened). New52acceptedcontrolpairs showcorrect0/3/6/unset/partial/fullpresentation. LensQ1h complete raysandconvex/converginganswer retained, own printedasksmallonphone; question-reuse-exceptions.json explicitlywithdraws priorquestionreuseforfutureacceptance withoutalteringhistoricalreceipt. Narroworiginallenssourceproposalqueued.

47783 frozen90absolecapturedriver remainsactive;groups0–2complete/group3inprogress. No activepreview/runner/probe/helper/plan changes. PR6/PR7/deferred/organicindependentfilinggates andsharedcaps/bookletcutter unchanged. Nextuncheckedbackupqueuedafterthischeckpoint;8b01remainslastpusheduntilsuccess.


## RELEASE-FIRST STOP — 2026-12-15T08:26:13.430552+00:00

Alex redirected this terminal via RELEASE-FIRST-20261215.md. No further PC captures, crops, reviews or ledgers. Capture driver93453 terminated and worker4833 interrupted so its finally block stops pcfix; completed groups0–3 retained, group4 partial. Session47783 exited and must be collected. Do not restart the preview during this release-first task. Preview branchwip/pc-live-preview-20261215 remains90ab70798de64a201668c7244c4f01b0b77de357, already pushed and nevermerge.

Current review:172indexed pairs,108fully personally recorded (78accepted,30refinement/control-only);64awaitreview. LightQ10ciiiquestion was viewed just before the stop and still has small phone text, but no follow-up edits/review are authorised now. All13post-preview source proofs accepted, separatecandidateprepared underlive-fixes/post-preview-candidate:83handcuts,37removalsunchanged,onephoton authored delta,639otherlivecardsexact. Earlier composition assertions incorrectly assumed933live-outputcards and aphotonpicture-removalentry; inspectedactual640liveoutput/retainedsourceattachment, diagnostics preserved and corrected composition succeeds. No activepreview/generation/releasechange.

Linked indicator copy spacing polished through32728:143cards/95parts/964marks, all3scorer tests pass again, only explanatorynote spacing changed. CurrentamendedblindinputSHA25edfc096c95092ee27358f21a97adb2379a9df74c701ed9164cf653faa729ce; CURRENT-CHECKPOINT.json points to new143candidate/51samples. All143independentsecondreadings owed. Old144snapshots and first143candidate/packet explicitly preserved. Lastcompletedbackup924e0d00827271643fdaef28933609d8e6ea7aea; finalstopbackup follows thisnote.

NEXT: Act as release terminal. Inspect595(Mandarin2022),596(no-award handling) and Englishbranchcodex/shared-fixes-english-printed-census-20261215. Combine as ONE PR if possible without hand-editing any card; bring main in once, regenerate affectedoutputs once, one latest-headCIwatcher, ordinaryprotectedmerge/deploy. If integration does not combine cleanly, release595alone first. No owneracknowledgement required. PC2012/13 remainsheldfor26thirdreadings; Arabic2016remainsheldforfive-cardcheck. No SEC requests. Stop at98percentweeklyusage aftersave/push/next-stepnote. Follow newrelease-firstrule; do not resume earlierbatchloop.
