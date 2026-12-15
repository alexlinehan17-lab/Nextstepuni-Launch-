#!/usr/bin/env python3
"""Author every Arabic ask the papers print and the schemes answer.

    python3 scripts/markbank/authoring/ara_all.py --report
    python3 scripts/markbank/authoring/ara_all.py --exclusions   # rewrite them
    python3 scripts/markbank/authoring/ara_all.py > scripts/markbank/authored/arabic.json

Census-driven: the ten sittings print 370 leaf asks — 37 each, at both levels,
summing to the 400 marks each cover states — and this walks that census rather
than choosing what to card.

WHAT ONE CARD IS
----------------
One printed ask. Its question comes from the PAPER (ara_paper.py) and its
marking points from the SCHEME (ara_scheme.py). Both are read through
ara_text.py, which is what makes an Arabic page readable at all.

HOW THE TWO ARE JOINED (Law 4)
------------------------------
On the question NUMBER and the printed PART LETTER, never on wording — the
scheme does not reprint the question it is answering. The join is safe because
two counts that do not depend on each other agree first, which is the bar
Italian set: every question the scheme totals is priced the same by the paper,
and the part letters under a grammar question are the paper's letters in the
paper's order. Where the SEC letters a part twice over — 2025 Ordinary letters
Q13's fourth and fifth parts both (د) — the paper wins and the correction is
listed in ara_scheme.SCHEME_MISPRINTS, never inferred.

WHAT IS CARDED AND WHAT IS EXCLUDED
-----------------------------------
Twenty-five of the 37 asks a sitting prints state an answer:

  * Q1-4, the reading comprehension. The scheme names the option it accepts;
    the option's own words are lifted from the paper, which is where they are
    printed.
  * Q10-13, five grammar sub-asks each, at three marks apiece.
  * Q14, the parsing ask, whose 20 marks the scheme splits 8/4/4/4 over its
    own four marking points.

The other twelve are a Communication-and-Content grid — Q5 and Q6, the nine
literature alternatives of Q7-9, and the composition Q15 — over a list the
scheme heads "تجدر الإشارة إلى:" and states is not exhaustive. That is the
same written-production exclusion the six carded modern languages carry, and
--exclusions writes it with the grid's own printed rows as evidence.

THE ANSWER LANGUAGE IS PART OF THE ASK
--------------------------------------
Arabic is not bilingual the way French and German are: the paper is set in
Arabic, and its scheme answers in Arabic. Every card says so — a card that
does not say which language is wanted marks a right answer wrong — and every
card that carries Arabic says which way it is to be read.

REFUSALS
--------
Every one is a named bucket, counted and exampled by --report, and every
refusal that lands on a census leaf becomes an exclusions entry carrying the
scheme evidence for it.
"""
import argparse
import collections
import json
import os
import re
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(DIR)))

from ara_paper import (AraPaper, LETTERS, MARKS, PART_HEAD, QHEAD,  # noqa: E402
                       arabic_int)
from ara_scheme import AraScheme, INDICATIVE                   # noqa: E402
from ara_grid import AraGrid, row_id                           # noqa: E402
import ara_text                                                # noqa: E402
import ara_crops                                               # noqa: E402

SUBJECT = 'arabic'
CROPS = (json.load(open(ara_crops.MANIFEST, encoding='utf-8'))
         if os.path.exists(ara_crops.MANIFEST) else {})
YEARS = (2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026)
# The ten sittings carded on 10 September 2026: their 250 cards are live and
# are rebuilt here byte for byte (Q1-4, Q10-14), their grid asks excluded
# until this lane cards them.
LIVE = frozenset((y, l) for y in (2021, 2022, 2023, 2024, 2025)
                 for l in ('hl', 'ol'))
# Sittings the Arabic lane (29 Nov 2026) has carded WHOLE, newest first: every
# printed ask a card, the grid asks (Q5, Q6, Q7-9's nine alternatives, Q15)
# as rubric cards on the scheme's own three rows. Grows one sitting a commit.
LANE_SITTINGS = (
    (2016, 'hl'),
    (2016, 'ol'),
    (2026, 'hl'),
    (2026, 'ol'),
    (2025, 'hl'),
    (2025, 'ol'),
    (2024, 'hl'),
    (2024, 'ol'),
    (2023, 'hl'),
    (2023, 'ol'),
    (2022, 'hl'),
    (2022, 'ol'),
    (2021, 'hl'),
    (2021, 'ol'),
    (2020, 'hl'),
    (2019, 'hl'),
    (2019, 'ol'),
    (2018, 'hl'),
    (2018, 'ol'),
    (2017, 'hl'),
    (2017, 'ol'),
) + tuple(
    # A review build may name more ("2026-hl,2026-ol"); never committed so.
    (int(y), l) for y, l in (x.split('-') for x in
                             os.environ.get('ARABIC_LANE_SITTINGS', '').split(',') if x))
LEVELS = ('hl', 'ol')
LEVEL_WORD = {'hl': 'higher', 'ol': 'ordinary'}
LEVEL_TITLE = {'hl': 'Higher', 'ol': 'Ordinary'}

# From curriculum.ts, which already publishes the Arabic strands for the
# syllabus these ten sittings were set on. Nothing here invents an id.
COMPREHENSION = 'arabic-3-2'      # Scanning and Extracting Specific Information
GRAMMAR = 'arabic-5-0'            # Grammatical Structures
SENTENCE = 'arabic-5-4'           # Sentence & Paragraph Construction

# Which of the paper's fifteen questions state an answer, and where each is
# filed. Q13 asks for a sentence of the candidate's own for each construction
# named, which is sentence construction rather than a grammar drill.
CARDED = {1: COMPREHENSION, 2: COMPREHENSION, 3: COMPREHENSION,
          4: COMPREHENSION, 10: GRAMMAR, 11: GRAMMAR, 12: GRAMMAR,
          13: SENTENCE, 14: GRAMMAR}
GRID_QUESTIONS = (5, 6, 7, 8, 9, 15)
# Live Q14 cards read off the parsing table instead (ara_grid.parsing_rows), approved under the
# standing ruling of 20 Nov 2026 on wrong live answer text: ara-2023-hl-q14's live reader paired the
# second "4 marks" with the second LINE of ذهبوا's parsing (arabic/livecard-2023hl-q14-proposed.md in
# the lanes folder; id, conceptId and marks unchanged, rows 8/4/4/4).
PARSING_TABLE_FIXED = frozenset({(2023, 'hl')})
# A scheme whose literature labels do not follow its own paper's numbering. The 2020 Higher paper
# prints Q7(أ)/(ب), Q8(أ)/(ب), Q9(أ)/(ب); its scheme labels the six grids as the 2019 paper
# numbered them, "Seven", "eight", "Nine أ" to "Nine د", in the paper's order. Pairing by number
# would put one question's answer on another's card, so each grid is paired with its question by
# reading both (8 Dec 2026): "Seven" lists the verses' commands and prohibitions (Q7(أ)); "eight"
# how they build a just society (Q7(ب)); "Nine أ" the poem's meaning (Q8(أ), lines 5-9); "Nine ب"
# its three sections (Q8(ب)); "Nine ج" the hero's character (Q9(أ)); "Nine د" al-Zein and the
# village women (Q9(ب)). Keyed (paper question, letter) -> the scheme block's (question, letter).
LITERATURE_PAIRED_BY_READING = {
    (2020, 'hl'): {(7, 'a'): (7, None), (7, 'b'): (8, None), (8, 'a'): (9, 'a'),
                   (8, 'b'): (9, 'b'), (9, 'a'): (9, 'c'), (9, 'b'): (9, 'd')},
}
# A grammar question whose scheme rows do not follow its paper's parts, paired by reading both
# (14 Dec 2026). 2019 Higher Q12: the paper letters five parts (أ) (ب) (ت) (ج) (ه); the scheme
# (p12) prints six rows lettered أ ب ب ج د هـ against five "3 marks" and "15 marks Total". Read
# against the questions: أ "من أكبر" is the phrase in the accusative (part 1); ب "المنتجات" the noun
# whose accusative is a kasra (part 2); the second ب "بعد" the adverb of time (part 3, the paper's
# (ت)); ج '"ها" في "يقارنها"' the pronoun in the accusative (part 4, the paper's (ج)); هـ "ذلك" the
# indeclinable noun in the accusative (part 5). The row د "ها في يجمعها" is a second pronoun answer;
# the passage has no "يجمعها", and the paper sets no sixth part: it is quoted on part 4's card.
# Keyed (year, level, question) -> (the scheme row index for each paper part, {part index: [rows quoted there]}).
GRAMMAR_PAIRED_BY_READING = {
    (2019, 'hl', 12): ((0, 1, 2, 3, 5), {3: (4,)}),
}
# Asks whose question text the text layer cannot give as printed, held until a reviewed fix.
# Empty since 8 Dec 2026: the Ordinary Q10 asks it held (three endings of one word, which the
# text layer drops) show their printed line instead (ara_crops.CHOICE_LINES).
HELD_FOR_REVIEW = {}
# Where a grid ask is filed, by the part and section of the paper it is set in
# (the current paper, 2021-2026): Q5 and Q6 are the directed written answers
# on the reading passage; Q7, Q8 and Q9 are the Qur'an, poetry and modern
# literature sections; Q15 is the composition.
GRID_TOPIC = {5: 'arabic-3-6', 6: 'arabic-3-6', 7: 'arabic-6-0',
              8: 'arabic-6-1', 9: 'arabic-6-2', 15: 'arabic-4-0'}


def grid_topic(year, q, letter):
    """The older paper (to 2019) sets its literature otherwise: Q7 and Q8 are both on the
    Qur'an extract, Q9(أ)/(ب) on the classical verse and Q9(ج)/(د) on the modern prose (the
    paper's section heads, and the Topic Atlas's rows 7-12 for those papers)."""
    if year <= 2019 and q in (7, 8, 9):
        return 'arabic-6-0' if q in (7, 8) else 'arabic-6-1' if letter in ('a', 'b') else 'arabic-6-2'
    return GRID_TOPIC[q]
# Held on 29 Nov 2026 while the marking-grid panel set Arabic list lines left
# to right; the coordinator approved the panel's dir="auto" (pull request from
# claude/rubric-list-dir-auto-20261129, merged before these cards ship), so no
# grid ask is held now.
GRID_HELD = ()
GRID_IDS = {'Communication and Content': 'communication',
            'Knowledge and Application of Language': 'knowledge',
            'Accuracy of Language': 'accuracy'}
GRID_PRACTICE = (
    'Write your answer in Arabic, then place it on the scheme’s three '
    'printed rows: Communication and Content, Knowledge and Application of '
    'Language, Accuracy of Language.')
INDICATIVE_PRACTICE = (
    'The points the scheme lists under “تجدر الإشارة إلى” (“it should be '
    'noted”) are its examples of what an answer may cover. They are not a '
    'checklist and earn no marks of their own.')

ANSWER_LANGUAGE = (
    'The paper is set in Arabic and the scheme answers in Arabic; this ask is '
    'answered in Arabic. Arabic reads right to left.')

# The most rows one card may show. The parsing ask states four marking points;
# nothing else here states more than one.
MAX_ROWS = 8

# Source-specific, visually checked restorations and exact reader boundaries.
# Neither changes a tariff nor guesses a missing answer from its wording.
_SERVING_REVIEW = os.path.join(ROOT, 'scripts/markbank/serving-audit/release-union/boundaries-20261201')
_GRID_TEXT_REPAIRS = json.load(open(os.path.join(_SERVING_REVIEW, 'arabic-glyph-repairs.json'), encoding='utf-8'))
_SOURCE_BOUNDARIES = json.load(open(os.path.join(_SERVING_REVIEW, 'arabic-source-boundaries.json'), encoding='utf-8'))['cards']


def apply_reviewed_source_repairs(card):
    repair = _GRID_TEXT_REPAIRS.get(card['id'])
    if repair:
        # Where the repair sits: a scheme list line (the default, the serving review's entries),
        # the question text (a word in the paper's question), or an answer row's verbatim text
        # (8 Dec 2026). Each entry names the rendered page it was read from and the PDF's hash.
        field = repair.get('field', 'taskRequirements')
        if field == 'taskRequirements':
            lines = card['rubric']['taskRequirements']
            if lines.count(repair['before']) != 1:
                raise ValueError(f"{card['id']}: reviewed scheme line changed")
            card['rubric']['taskRequirements'] = [repair['after'] if line == repair['before'] else line for line in lines]
        elif field == 'questionText':
            if card['questionText'].count(repair['before']) != 1:
                raise ValueError(f"{card['id']}: reviewed question text changed")
            card['questionText'] = card['questionText'].replace(repair['before'], repair['after'])
        elif field == 'rows':
            hits = [row for row in card['rows'] if row.get('verbatim') == repair['before']]
            if len(hits) != 1:
                raise ValueError(f"{card['id']}: reviewed answer row changed")
            hits[0]['verbatim'] = repair['after']
        else:
            raise ValueError(f"{card['id']}: unknown repair field {field}")
        # What the student is told about the line, where the page itself is at fault: the 2020
        # Higher scheme prints a box with a question mark in place of a letter (pp8, 12), and the
        # card shows the box as printed and says so (14 Dec 2026).
        if repair.get('note'):
            if field == 'rows':
                hits[0]['contextNote'] = f"{hits[0].get('contextNote', '')} {repair['note']}".strip()
            elif field == 'taskRequirements':
                # The app's own words: build-deck traces markingGuideNote against the scheme,
                # so a note about the print goes with the practice notes, which it does not.
                card['rubric']['practiceNotes'] = [*(card['rubric'].get('practiceNotes') or []),
                                                   repair['note']]
            else:
                raise ValueError(f"{card['id']}: a note needs a scheme line or an answer row")
    boundary = _SOURCE_BOUNDARIES.get(card['id'])
    if boundary:
        if not card.get('sourceMaterial'):
            raise ValueError(f"{card['id']}: source binding disappeared")
        card['sourceMaterial'] = {**card['sourceMaterial'], 'pages': boundary['pages'], 'regions': boundary['regions']}
    return card


def card_id(year, level, question, letter=None):
    parts = ['ara', str(year), level, f'q{question}']
    if letter:
        parts.append(letter)
    return '-'.join(parts)


def question_ref(year, level, question, letter=None):
    ref = f'{year} {level.upper()} Q{question}'
    if letter:
        ref += f'({letter})'
    return ref


def concept_id(text, fallback):
    """A short, stable slug. Arabic does not transliterate here, so the concept
    is keyed on the ask's address; conceptId is an internal grouping key and
    never printed."""
    return fallback


def source_material(P, year, level):
    """The comprehension passage, in the QUESTION paper where it is printed."""
    pages = sorted(set(P.part_pages.get(1, [])))
    if not pages:
        return None
    return {
        'kind': 'source-text',
        'label': 'الجزء الأول — PART 1',
        'title': 'Part 1 reading passage — answer in Arabic',
        'pages': pages,
        'attribution': (f'SEC Arabic {year} {LEVEL_TITLE[level]} Level '
                        f'examination paper — © State Examinations Commission.'),
        'presentationNote': (
            'Read the printed passage exactly as the examination set it, then '
            'answer. The passage and the question are printed in Arabic and '
            'read right to left.'),
    }


class Author:
    def __init__(self):
        self.cards = []
        self.refusals = collections.defaultdict(list)
        self.excluded = []
        self.covered = set()
        self.leaves = 0

    def refuse(self, bucket, ref, evidence):
        self.refusals[bucket].append((ref, evidence))

    # ------------------------------------------------------------------ walk
    def run(self):
        for year in YEARS:
            for level in LEVELS:
                if (year, level) not in LIVE and (year, level) not in LANE_SITTINGS:
                    continue
                try:
                    P = AraPaper(year, level)
                    S = AraScheme(year, level)
                except FileNotFoundError:
                    continue
                self.sitting(P, S, year, level)
        self.cards = [apply_reviewed_source_repairs(card) for card in self.cards]
        # No card ships a damaged word: a glyph neither its font nor the corpus map names stays
        # U+FFFD (ara_text._glyphs), and only a reviewed repair above (a rendered page inspected,
        # the PDF's hash recorded) may name it. Until then the ask stays open (8 Dec 2026: 2020 HL
        # Q13(e), whose scheme page itself prints an empty box where the answer's last letter should
        # be; the Qur'an verses of 2022 OL Q7(a) and 2023 OL Q7(a) are shown as print). Every card,
        # not only the grid's: a live card that came back damaged fails the preservation test.
        held = [c for c in self.cards if '\ufffd' in json.dumps(c, ensure_ascii=False)]
        for c in [c for c in self.cards if c['id'] in HELD_FOR_REVIEW]:
            self.refuse(HELD_FOR_REVIEW[c['id']], c['questionRef'],
                        f"{c['questionRef']}: the question text as the text layer gives it")
            self.covered.discard(c['questionRef'])
        self.cards = [c for c in self.cards if c['id'] not in HELD_FOR_REVIEW]
        for c in held:
            self.refuse('a glyph neither its font nor the corpus names (U+FFFD), and no '
                        'reviewed repair yet: held', c['questionRef'],
                        f"{c['questionRef']}: damaged word in the card text")
            self.covered.discard(c['questionRef'])
        self.cards = [c for c in self.cards if c not in held]

    def sitting(self, P, S, year, level):
        leaves = P.leaves
        self.leaves += len(leaves)
        by_q = collections.defaultdict(list)
        for a in leaves:
            by_q[a.question].append(a)
        src = source_material(P, year, level)
        grid = AraGrid(year, level) if (year, level) in LANE_SITTINGS else None
        for q, asks in sorted(by_q.items()):
            if q in GRID_QUESTIONS:
                if grid is not None and q not in GRID_HELD:
                    self.grid_cards(P, grid, year, level, asks, q, src)
                elif (year, level) in LIVE:
                    self.exclude_grid(S, year, level, asks, q)
                else:
                    for ask in asks:
                        self.refuse('held: the grid panel shows an Arabic '
                                    'scheme list left to right (coordinator)',
                                    question_ref(year, level, q, ask.letter),
                                    f'{year} {level.upper()} scheme Q{q}')
                continue
            topic = CARDED.get(q)
            if topic is None:
                self.refuse('the paper sets a question this reader does not '
                            'place', question_ref(year, level, q),
                            f'{year} {level.upper()} paper: Q{q}')
                continue
            letters = [a.letter for a in asks if a.letter]
            pairs = S.aligned(q, letters)
            extra = {}
            by_reading = GRAMMAR_PAIRED_BY_READING.get((year, level, q))
            if by_reading:
                rows = [r for r in S.by_question().get(q, []) if r.text or r.letter]
                order, quoted = by_reading
                if len(order) == len(letters) and max(order) < len(rows):
                    pairs = [(letter, rows[i]) for letter, i in zip(letters, order)]
                    extra = {letters[k]: [rows[i] for i in idx] for k, idx in quoted.items()}
            if pairs and grid is not None and any(r.marks is None for _l, r in pairs):
                self._marks_in_order(grid, q, pairs, P.question_marks.get(q))
            if not pairs:
                self.refuse('the scheme does not state one answer per printed '
                            'part', question_ref(year, level, q),
                            f'{year} {level.upper()} scheme: the paper prints '
                            f'{len(asks)} part(s) and the scheme states '
                            f'{len(S.by_question().get(q, []))} row(s)')
                continue
            if q in (1, 2, 3, 4):
                self.comprehension(P, S, year, level, asks[0], pairs, topic, src)
            elif q == 14 and ((year, level) not in LIVE or (year, level) in PARSING_TABLE_FIXED):
                self.parsing_table(P, year, level, asks[0], topic)
            elif q == 14:
                self.parsing(P, S, year, level, asks[0], topic)
            else:
                self.grammar(P, S, year, level, asks, pairs, topic, extra)

    @staticmethod
    def _marks_in_order(grid, q, pairs, tariff):
        """A part whose mark the row reader could not pair takes it from the marks column itself.

        The older schemes set each "3 marks" a line below the answer it belongs to (2019 Higher
        p11: Q10's five answers stand 15 points above their marks), so a row pairs with the mark
        of the part before it and the last mark is left over. The marks cell is read on its own
        (ara_grid): where it prints exactly one mark for each part, in order, adding up to the
        total it prints and to the paper's tariff, each part takes its own. Nothing is divided:
        every figure is one the scheme prints."""
        block = next((b for b in grid.blocks if b.question == q), None)
        if block is None:
            return
        plain = [int(m.group(1)) for m in block._numbers() if not m.group(2)]
        # The paper's own tariff must agree where the paper prints one (2019 Higher prints none
        # under Q12: p9 runs from its last part straight to Q13).
        if (len(plain) == len(pairs) and sum(plain) == block.total()
                and tariff in (None, block.total())
                and all(r.marks in (None, m) for (_l, r), m in zip(pairs, plain))):
            for (_l, r), m in zip(pairs, plain):
                r.marks = m

    # ------------------------------------------------------------- the cards
    def comprehension(self, P, S, year, level, ask, pairs, topic, src):
        ref = question_ref(year, level, ask.question)
        if not ask.options:
            self.refuse('the paper prints no options for a multiple choice',
                        ref, f'{year} {level.upper()} paper p{ask.page}')
            return
        row = pairs[0][1]
        letter = row.letter
        if letter is None:
            self.refuse('the scheme names no option for a multiple choice',
                        ref, f'{year} {level.upper()} scheme p{row.page}: '
                             f'{row.text[:80]!r}')
            return
        chosen = [t for l, t in ask.options
                  if ara_text._normalise(l) == row.arabic_letter]
        shown = row.arabic_letter
        if not chosen:
            # The same letter written another way: 2026 Higher's key prints
            # its Q3 answer "(ا)", a bare alef, where the paper letters the
            # option "(أ)". Both are the first letter (LETTERS: a); the card
            # shows the paper's letter beside the paper's words and quotes
            # the scheme's own in its note.
            same = [(l, t) for l, t in ask.options
                    if LETTERS.get(ara_text._normalise(l)) == row.letter]
            if len(same) == 1:
                shown, chosen = ara_text._normalise(same[0][0]), [same[0][1]]
        if not chosen:
            self.refuse('the option the scheme names is not one the paper '
                        'prints', ref,
                        f'{year} {level.upper()} scheme p{row.page} names '
                        f'({row.arabic_letter}); the paper prints '
                        f'{[l for l, _ in ask.options]}')
            return
        marks = row.marks or ask.marks
        if marks is None:
            self.refuse('the scheme prints no tariff this reads for the ask',
                        ref, f'{year} {level.upper()} scheme p{row.page}')
            return
        stem = ask.text.strip()
        options = '\n'.join(f'({l}) {t}'.strip() for l, t in ask.options)
        answer = chosen[0].strip().rstrip('.') or row.text
        note = ANSWER_LANGUAGE
        if row.text and row.text.strip('. ') not in ('', row.arabic_letter):
            note += (' The scheme states the answer as '
                     f'"({row.arabic_letter}) {row.text}".')
        else:
            note += (f' The scheme states the answer as the option letter '
                     f'({row.arabic_letter}); the words are the paper’s own.')
        self.cards.append({
            'id': card_id(year, level, ask.question),
            'subjectId': SUBJECT,
            'level': LEVEL_WORD[level],
            'year': year,
            'section': str(ask.part),
            'topicId': topic,
            'conceptId': concept_id(stem, f'ara-comprehension-{ask.question}'),
            'questionRef': ref,
            'questionText': f'{stem}\n{options}',
            'tariffModel': {'kind': 'fixed'},
            'totalMarks': marks,
            'rows': [{'id': 'r-1', 'kind': 'point',
                      'verbatim': f'({shown}) {answer}',
                      'marks': marks, 'contextNote': note}],
            'notes': (f'The scheme prices this ask at {marks} marks. The paper '
                      f'prints it on page {ask.page} of the question booklet.'),
            **({'sourceMaterial': src} if src else {}),
        })
        self.covered.add(ref)

    def grammar(self, P, S, year, level, asks, pairs, topic, extra=None):
        stem = next((a.text for a in P.asks
                     if a.question == asks[0].question and a.letter is None), '')
        # The "Accept" cell beside the question (2014-2021 layout), which names its part by its
        # letter where it is about one part: 2017 Ordinary Q11, "أ. يُقبل أي اسم ذُكر في النص."
        accept = ' '.join(S.accept.get(asks[0].question, []))
        am = re.match(r'^(أ|ا|ب|ج|د|هـ|ه)\s*[.)\-]\s*(.+)$', accept)
        accept_for, accept = (LETTERS[am.group(1)], am.group(2)) if am else (None, accept)
        # A vowelling ask names an UNDERLINED word, which typed text cannot
        # show: the card keeps its text and gains the printed line as a crop
        # (ara_crops.py; coordinator ruling 29 Nov 2026).
        underlined = any(u in stem for u in ara_crops.UNDERLINED)
        notes = ' '.join(S.notes.get(asks[0].question, []))
        by_letter = {a.letter: a for a in asks}
        for letter, row in pairs:
            ask = by_letter.get(letter)
            if ask is None:
                continue
            ref = question_ref(year, level, ask.question, letter)
            # An Ordinary Q10 part whose three choices differ only in their endings: the card
            # shows the printed line, and its words leave the choices out (Alex, 8 Dec 2026).
            choices = (year, level, ask.question, letter) in ara_crops.CHOICE_LINES
            line_key = (ara_crops.choices_key if choices else ara_crops.key_for)(
                year, level, ask.question, letter)
            if choices and line_key not in CROPS:
                self.refuse('the printed choices of a choice ask are not cropped yet', ref,
                            f'{line_key} is not in figures-arabic.json')
                continue
            words = ara_crops.choices_elided(ask.text) if choices else ask.text
            marks = row.marks
            if marks is None:
                self.refuse('the scheme prints no tariff this reads for the ask',
                            ref, f'{year} {level.upper()} scheme p{row.page}: '
                                 f'{row.text[:60]!r}')
                continue
            note = ANSWER_LANGUAGE
            if notes:
                note += f' The scheme states: "{notes}"'
            if accept and accept_for in (None, letter):
                note += (' The scheme’s “Accept” column prints'
                         + (' for this part' if accept_for else '') + f': "{accept}"')
            for other in (extra or {}).get(letter, []):
                note += (f' The scheme prints {len(S.by_question().get(ask.question, []))} rows for the '
                         f'{len(pairs)} parts the paper sets; under this answer it also prints '
                         f'"{other.arabic_letter}- {other.text}".')
            self.cards.append({
                'id': card_id(year, level, ask.question, letter),
                'subjectId': SUBJECT,
                'level': LEVEL_WORD[level],
                'year': year,
                'section': str(ask.part),
                'topicId': topic,
                'conceptId': concept_id(
                    ask.text, f'ara-grammar-{ask.question}-{letter}'),
                'questionRef': ref,
                'questionText': (f'{stem}\n({ask.arabic_letter}) {words}'
                                 if stem else
                                 f'({ask.arabic_letter}) {words}'),
                **({'questionFigureKey': line_key,
                    'questionFigureIncludesPrompt': False}
                   if (underlined or choices) and line_key in CROPS
                   else {}),
                'tariffModel': {'kind': 'fixed'},
                'totalMarks': marks,
                'rows': [{'id': 'r-1', 'kind': 'point',
                          'verbatim': row.text, 'marks': marks,
                          'contextNote': note}],
                'notes': (f'The scheme prices this part at {marks} marks, one '
                          f'of the {len(pairs)} the question is split into. '
                          f'The paper prints it on page {ask.page} of the '
                          f'question booklet.'),
            })
            # Keep each explicitly priced vowel/justification component independently claimable.
            # Labels are literal words from the source note; the full Arabic answer stays intact.
            component_sources = [
                (('2 marks for the correct vowel, and 1 mark for the justification',),
                 ('correct vowel', 'justification')),
                (('2 marks allocated for each ending accent and 1 mark for the justification',),
                 ('ending accent', 'justification')),
                (('2 marks for the vowel, and 1 mark for the justification',),
                 ('vowel', 'justification')),
                (('2 marks for the correct vowel ending.', '1 mark for grammatical justification'),
                 ('correct vowel ending', 'grammatical justification')),
            ]
            source_note = re.sub(r'\s+', ' ', notes)
            component_matches = [labels for phrases, labels in component_sources
                                 if all(phrase in source_note for phrase in phrases)]
            assert len(component_matches) <= 1, (ref, notes)
            if (year, level, ask.question) == (2023, 'ol', 11):
                # The scheme puts its vowel note under extraction Q11 (printed p12).
                # Keep the quoted conflict and the priced answer; do not move it to Q12.
                assert not underlined and 'استخرج' in stem and component_matches, ref
                self.cards[-1]['rows'][0]['contextNote'] += (
                    ' The paper asks for words or grammatical forms from the quotation, '
                    'not a vowel ending and its justification. The scheme prints the quoted '
                    'allocation note under Question 11, alongside three marks for each '
                    'extraction answer. This card keeps that three-mark award without '
                    'inventing separate vowel or justification marks.')
                component_matches = []
            if component_matches:
                assert underlined, (ref, 'A vowel allocation must belong to a vowel ask')
                criterion = self.cards[-1]['rows'][0]
                assert marks == 3 and criterion['kind'] == 'point', (ref, criterion)
                ending_label, reason_label = component_matches[0]
                criterion.update(kind='criterion', permittedMarks=[0, 1, 2, 3],
                                 parts=[{'id': 'vowel', 'verbatim': ending_label,
                                         'marks': 2, 'permittedMarks': [0, 2]},
                                        {'id': 'justification', 'verbatim': reason_label,
                                         'marks': 1, 'permittedMarks': [0, 1]}])
            self.covered.add(ref)

    def parsing(self, P, S, year, level, ask, topic):
        ref = question_ref(year, level, ask.question)
        # The parsing cell prints, in order: the sentence being parsed, then
        # one priced marking point per word of it. The sentence is the QUESTION
        # and is already in the stem, so it is not a marking point; and a
        # marking point that runs to a second line arrives as a row with no
        # tariff of its own, which belongs to the point above it.
        rows = []
        for r in S.by_question().get(14, []):
            if not r.text:
                continue
            if r.text.startswith('"') or r.text.startswith('الكلمة'):
                continue
            if r.marks is None and rows:
                rows[-1].text = f'{rows[-1].text} {r.text}'.strip()
                continue
            if r.marks is None:
                continue
            rows.append(r)
        if not rows:
            self.refuse('the scheme prints no priced marking point for the '
                        'parsing ask', ref,
                        f'{year} {level.upper()} scheme')
            return
        rows = rows[:MAX_ROWS]
        total = ask.marks or sum(r.marks for r in rows)
        if sum(r.marks for r in rows) != total:
            self.refuse('the parsing ask’s marking points do not sum to its '
                        'tariff', ref,
                        f'{year} {level.upper()}: rows sum to '
                        f'{sum(r.marks for r in rows)}, the paper prices it '
                        f'{total}')
            return
        self.cards.append({
            'id': card_id(year, level, 14),
            'subjectId': SUBJECT,
            'level': LEVEL_WORD[level],
            'year': year,
            'section': str(ask.part),
            'topicId': topic,
            'conceptId': f'ara-parsing-{year}-{level}',
            'questionRef': ref,
            'questionText': ask.text,
            'tariffModel': {'kind': 'fixed'},
            'totalMarks': total,
            'rows': [{'id': f'r-{i}', 'kind': 'point', 'verbatim': r.text,
                      'marks': r.marks,
                      'contextNote': ANSWER_LANGUAGE if i == 1 else ''}
                     for i, r in enumerate(rows, 1)],
            'notes': (f'The scheme splits this ask’s {total} marks over '
                      f'{len(rows)} marking points, at '
                      f'{"/".join(str(r.marks) for r in rows)}. The paper '
                      f'prints it on page {ask.page} of the question booklet.'),
        })
        self.covered.add(ref)

    def parsing_table(self, P, year, level, ask, topic):
        """Q14 read off the parsing table's own cells (ara_grid.parsing_rows):
        a row is opened by the word column, so a parsing that wraps onto a
        second line stays with its word whatever line its mark is set on. The
        row is the word then its parsing, as the live cards print them, and,
        as on those, without the line's closing full stop."""
        ref = question_ref(year, level, ask.question)
        grid = AraGrid(year, level)
        rows = grid.parsing_rows()
        total = ask.marks
        english = ''
        if rows:
            points = [(f'{w} {p}'.strip().rstrip(' .'), m) for w, p, m in rows]
        else:
            # The older table (2017-2020): header rows, a clause with no word, a word under the
            # rules, a mark for each parsing line (ara_grid.parsing_points). A point that ends
            # where its sentence runs on to the next loses the comma as it loses a full stop.
            older = grid.parsing_points()
            points, english = older if older else ([], '')
            points = [(t.strip().rstrip(' .،'), m) for t, m in points]
        if not points or total is None or sum(m for _t, m in points) != total:
            self.refuse('the parsing table does not give one mark per word '
                        'adding up to the tariff', ref,
                        f'{year} {level.upper()} scheme: {rows!r}')
            return
        note = ANSWER_LANGUAGE + (f' The scheme states: "{english}"' if english else '')
        # A card holds six required rows at most (types/markBank MAX_ROWS). A sentence the scheme
        # marks at more points than that (2018 Higher p13: eight; 2018 Ordinary p9: seven) keeps
        # every point, grouped under the word of the table row it is printed in.
        groups = None
        if len(points) > 6:
            of = getattr(grid, 'parsing_point_rows', None)
            words = getattr(grid, 'parsing_words', None)
            if rows or not of or len(of) != len(points) or any(not words[i] for i in of):
                self.refuse('a parsing table of more than six marking points whose points '
                            'cannot be grouped by its words', ref,
                            f'{year} {level.upper()} scheme: {points!r}')
                return
            groups = []
            for n, i in enumerate(of, 1):
                if not groups or groups[-1][0] != i:
                    groups.append((i, []))
                groups[-1][1].append(n)
            if len(groups) < 2 or any(len(ns) > 5 for _i, ns in groups):
                self.refuse('a parsing table of more than six marking points whose points '
                            'cannot be grouped by its words', ref,
                            f'{year} {level.upper()} scheme: {points!r}')
                return
        self.cards.append({
            'id': card_id(year, level, 14),
            'subjectId': SUBJECT,
            'level': LEVEL_WORD[level],
            'year': year,
            'section': str(ask.part),
            'topicId': topic,
            'conceptId': f'ara-parsing-{year}-{level}',
            'questionRef': ref,
            'questionText': ask.text,
            'tariffModel': {'kind': 'fixed'},
            'totalMarks': total,
            'rows': [{'id': f'r-{i}', 'kind': 'point', 'verbatim': t,
                      'marks': m,
                      'contextNote': note if i == 1 else ''}
                     for i, (t, m) in enumerate(points, 1)],
            'notes': (f'The scheme splits this ask’s {total} marks over '
                      f'{len(points)} marking points, at '
                      f'{"/".join(str(m) for _t, m in points)}. The paper '
                      f'prints it on page {ask.page} of the question booklet.'),
        })
        if groups:
            self.cards[-1]['taskGroups'] = [
                {'sourceCardId': f'{card_id(year, level, 14)}-w{g}',
                 'label': words[i],
                 'marks': sum(points[n - 1][1] for n in ns),
                 'rowIds': [f'r-{n}' for n in ns]}
                for g, (i, ns) in enumerate(groups, 1)]
        self.covered.add(ref)

    # ------------------------------------------------------ the grid asks
    @staticmethod
    def _ask_words(ask):
        """The ask as the paper prints it, up to the tariff that closes it."""
        text = ask.text
        m = MARKS.search(text)
        return (text[:m.start()] if m else text).strip()

    @staticmethod
    def _part2_rubric(P):
        """Part 2's printed instruction: the lines between its head and its
        first section head ("هناك ٩ أسئلة ... اختر ٤ أسئلة فقط وأجب عنها")."""
        out, started = [], False
        for _pno, text in P.lines:
            m = PART_HEAD.search(text)
            if m:
                if started:
                    break
                started = m.group(1) == 'الثاني'
                continue
            if not started:
                continue
            if text.startswith('القسم') or QHEAD.match(text):
                break
            out.append(text.strip())
        return ' '.join(out)

    @staticmethod
    def _older_word_count(P, ask):
        """The printed length instruction shared by two older literature asks.

        It stands above the pair, on their own page. Keep its exact wording;
        the source reader still supplies the passage and the paper's choices.
        """
        if P.era != 'older' or re.search(r'[0-9٠-٩۰-۹]+\s*كلمة', ask.text):
            return ''
        lines = [text for pno, text in P.lines if pno == ask.page
                 and 'كلمة' in text and 'السؤالين' in text]
        return lines[0] if len(lines) == 1 else ''

    @staticmethod
    def _section_pages(P, ask):
        """The pages a literature alternative is answered from: its section
        head's page to its own. The text it is set on is printed there."""
        head = None
        for pno, text in P.lines:
            if pno > ask.page:
                break
            if text.startswith('القسم'):
                head = pno
        return list(range(head or ask.page, ask.page + 1))

    @staticmethod
    def _composition(P, ask):
        """Q15 line by line: its head, then each printed title on its own
        line, a title's wrapped line joined back to it; and the pages it is
        answered from (its own and the picture page its sixth title names)."""
        head, titles, pages, on = [], [], [], False
        for pno, text in P.lines:
            if pno < ask.page:
                continue
            if 'There is no examination material' in text:
                break
            if pno not in pages:
                pages.append(pno)
            qm = QHEAD.match(text)
            if not on:
                if qm and arabic_int(qm.group(1)) == 15:
                    on = True
                    head.append(qm.group(2).strip())     # the number is the address
                continue
            if re.match(r'^\s*(Leaving Certificate|Arabic\s*[-–]|Source:|www\.)', text) \
                    or re.fullmatch(r'\s*\d{1,2}\s*', text) or not any(
                        ara_text.is_arabic(c) for c in text):
                continue
            if qm or re.match(r'^\s*(?:[١-٦]\s*[().]|\(\s*[أابجدهـو]+\s*\))', text):
                titles.append(text.strip())
            elif titles:
                titles[-1] = f'{titles[-1]} {text.strip()}'
            else:
                head.append(text.strip())
        return ' '.join(head), titles, pages

    def grid_cards(self, P, G, year, level, asks, q, src):
        blocks = {b.key: b for b in G.grid_blocks()}
        for ask in asks:
            ref = question_ref(year, level, q, ask.letter)
            paired = LITERATURE_PAIRED_BY_READING.get((year, level), {})
            block = blocks.get(paired.get((q, ask.letter), (q, ask.letter)))
            tariff = ask.marks if ask.marks is not None else P.question_marks.get(q)
            criteria = block.criteria() if block else None
            # A cell that is a picture in the scheme's own file (ara_crops.SCHEME_PICTURES): the
            # three row names were read on the picture, the marks column beside it is type.
            picture = ara_crops.SCHEME_PICTURES.get((year, level, q, ask.letter))
            picture_key = ara_crops.scheme_key(year, level, q, ask.letter)
            if picture and block and not criteria and not block.answer:
                plain = [int(m.group(1)) for m in block._numbers() if not m.group(2)]
                if len(plain) == len(picture['rows']):
                    criteria = list(zip(picture['rows'], plain))
                if picture_key not in CROPS:
                    self.refuse('the scheme sets this ask’s cell as a picture, with no crop of it yet',
                                ref, f'{picture_key} is not in figures-arabic.json')
                    continue
            else:
                picture = None
            source_error = None
            if (year, level, q, ask.letter) == (2016, 'ol', 9, 'c') and block and criteria:
                if [m for _n, m in criteria] == [3, 7, 5] and block.total() == 35:
                    criteria = [(criteria[0][0], 35 - 7 - 5), *criteria[1:]]
                    source_error = ('The scheme prints 3 marks for Communication and Content, '
                                    '7 for Knowledge and Application of Language, and 5 for Accuracy '
                                    'of language, but gives 35 marks in total (page 8). '
                                    'Communication and Content is scored out of 23: 35 − 7 − 5.')
            if (block is None or not criteria or tariff is None
                    or block.total() != tariff or block.tariff() != tariff
                    or sum(m for _n, m in criteria) != tariff
                    or [row_id(n) for n, _m in criteria] != list(GRID_IDS.values())):
                self.refuse('the scheme’s grid for this ask does not read as '
                            'three printed rows adding up to the paper’s tariff',
                            ref, f'{year} {level.upper()} scheme: '
                                 f'{criteria!r} / {tariff!r}')
                continue
            # Q15's lead line ("For any answered essay title, the marks are
            # allocated as follows:") is set in the MARKS cell, where the
            # scheme's text layer welds the question label "Fifteen" into it,
            # so it cannot be traced to the scheme as one line; its three rows
            # and their marks are the allocation it introduces, and they show.
            lines = block.indicative() + [
                t for t in block.english_notes()
                if not t.startswith('For any answered essay title')]
            # The rows by the names this scheme prints (some sittings print one in other capitals,
            # or rename the second for the poetry question: ara_grid.ROW_IDS).
            names = [n for n, _m in criteria]
            last_name = names[2].rstrip('.')
            practice = [GRID_PRACTICE if names == list(GRID_IDS) else
                        'Write your answer in Arabic, then place it on the scheme’s three '
                        f'printed rows: {names[0]}, {names[1]}, {last_name}.']
            if source_error:
                practice.append(source_error)
            if picture:
                practice.append('The scheme sets its list for this question as a picture in its own '
                                'file, so it is shown as printed, with the marking scheme.')
                practice.append(INDICATIVE_PRACTICE)
            if block.indicative():
                practice.append(INDICATIVE_PRACTICE)
            card = {
                'id': card_id(year, level, q, ask.letter),
                'kind': 'rubric',
                'subjectId': SUBJECT,
                'level': LEVEL_WORD[level],
                'year': year,
                'section': str(ask.part),
                'topicId': grid_topic(year, q, ask.letter),
                'conceptId': (f'ara-literature-{q}-{ask.letter}' if ask.letter
                              else 'ara-composition' if q == 15
                              else f'ara-literature-{q}' if q in (7, 8, 9)
                              else f'ara-directed-writing-{q}'),
                'questionRef': ref,
            }
            if q == 15:
                head, titles, pages = self._composition(P, ask)
                card['questionText'] = '\n'.join([head, *titles])
            else:
                card['questionText'] = self._ask_words(ask)
                if ask.part == 2:
                    card['stem'] = self._part2_rubric(P)
                    shared_length = self._older_word_count(P, ask)
                    picture_has_length = ara_crops.PRINTED_QUESTIONS.get(
                        (year, level, q, ask.letter), {}).get('lead_in', False)
                    if shared_length and not picture_has_length:
                        card['stem'] = '\n'.join(filter(None, (card['stem'], shared_length)))
            # A quoted vowelled Qur'an verse the text layer cannot carry (its marks come apart and
            # out of order, a ligature is left unnamed): the card shows the SEC's print of the whole
            # question in place of its words (Alex, 8 Dec 2026: "Show the three arabic Qur'an verses
            # as a picture of the printed paper"; ara_crops.PRINTED_QUESTIONS). Its words, for the
            # library and the Topic Atlas, are the paper's with the verse left out ("…").
            printed = ara_crops.question_key(year, level, q, ask.letter)
            if (year, level, q, ask.letter) in ara_crops.PRINTED_QUESTIONS:
                if printed not in CROPS:
                    self.refuse('a quoted Qur\u2019an verse with no crop of its printed question yet',
                                ref, f'{printed} is not in figures-arabic.json')
                    continue
                card['questionText'] = ara_crops.verse_elided(self._ask_words(ask))
                card['questionFigureKey'] = printed
                card['questionFigureIncludesPrompt'] = True
            card['totalMarks'] = tariff
            card['rubric'] = {
                'system': 'french',
                'taskRequirements': lines,
                'criteria': [{'id': row_id(name), 'label': name,
                              'maxMarks': marks,
                              'permittedMarks': list(range(marks + 1)),
                              'guidance': []} for name, marks in criteria],
                'markingGuideNote': '',
                'practiceNotes': practice,
            }
            card['schemePages'] = list(block.pages)
            if picture:
                card['figureKey'] = picture_key
            attribution = (f'SEC Arabic {year} {LEVEL_TITLE[level]} Level '
                           f'examination paper — © State Examinations Commission.')
            if q in (5, 6):
                if src:
                    card['sourceMaterial'] = src
            elif q == 15:
                card['sourceMaterial'] = {
                    'kind': 'source-text',
                    'label': 'الجزء الرابع — PART 4',
                    'title': 'Question 15 — answer in Arabic',
                    'pages': pages,
                    'attribution': attribution,
                    'presentationNote': (
                        'The composition titles exactly as the examination '
                        'printed them, with the picture the sixth title is '
                        'written from. Arabic reads right to left.'),
                }
            else:
                card['sourceMaterial'] = {
                    'kind': 'source-text',
                    'label': 'الجزء الثاني — PART 2',
                    'title': f'Question {q} — answer in Arabic',
                    'pages': self._section_pages(P, ask),
                    'attribution': attribution,
                    'presentationNote': (
                        'Read the printed text exactly as the examination set '
                        'it, then answer. It is printed in Arabic and reads '
                        'right to left.'),
                }
            self.cards.append(card)
            self.covered.add(ref)

    # -------------------------------------------------------- the exclusions
    def exclude_grid(self, S, year, level, asks, q):
        for ask in asks:
            ref = question_ref(year, level, q, ask.letter)
            self.excluded.append({
                'ref': ref,
                'reason': ('the scheme marks this ask with a '
                           'Communication-and-Content grid over a list it '
                           'states is not exhaustive'),
                'evidence': (
                    f'{year} {LEVEL_TITLE[level]} scheme, Question {q}: the '
                    f'marking cell prints the three grid rows — Communication '
                    f'and Content, Knowledge and Application of Language, '
                    f'Accuracy of Language — against the tariff, over a list '
                    f'headed "{INDICATIVE} إلى:" ("it should be noted"), and '
                    f'adds "(Responses require appropriate development or '
                    f'elaboration beyond mere textual transcription)". Nothing '
                    f'in that cell states an answer a card could lift.'),
            })


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--exclusions', action='store_true')
    args = ap.parse_args()
    A = Author()
    A.run()
    if args.exclusions:
        path = os.path.join(DIR, 'exclusions', f'{SUBJECT}.json')
        with open(path, 'w') as fh:
            json.dump(A.excluded, fh, ensure_ascii=False, indent=1)
        print(f'{len(A.excluded)} exclusion(s) -> {path}', file=sys.stderr)
        return 0
    if args.report:
        print(f'{A.leaves} leaf asks in the ten papers')
        print(f'{len(A.cards)} card(s) over {len(A.covered)} covered ask(s)')
        print(f'{len(A.excluded)} excluded (the Communication-and-Content grid)')
        open_n = A.leaves - len(A.covered) - len(A.excluded)
        print(f'{open_n} open')
        for bucket, hits in sorted(A.refusals.items(),
                                   key=lambda kv: -len(kv[1])):
            print(f'\n  {len(hits):>4}  {bucket}')
            for ref, evidence in hits[:3]:
                print(f'          {ref}: {evidence}')
        return 0
    json.dump(A.cards, sys.stdout, ensure_ascii=False, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main())
