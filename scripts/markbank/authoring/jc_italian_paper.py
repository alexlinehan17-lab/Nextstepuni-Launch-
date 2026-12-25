#!/usr/bin/env python3
"""
Junior Cycle Italian: read a question paper into the asks it prints (the census).

    python3 scripts/markbank/authoring/jc_italian_paper.py 2026 [--json]

One Common Level paper a sitting (SEC code 013, JC013CLP000EV), 360 marks in
three sections, each opened by a grey banner "Section A | Listening | 140
marks": A Listening (Questions 1-8), B Reading (Questions 9-15), C Writing
(Questions 16-18). The paper prints no marks against a question, only against
its section; a question's total is the scheme's.

The denominator is the paper. Every printed ask is a leaf:
  - a lettered part, (a) to (h), under a numbered "Question N": the letter at
    the left (x 56-57; x 62 in a table's rows, 2026 Q3; x 72 and 78-80 in a
    matching table's rows, 2026 Q11 and Q9), its words after it on the same
    line or beside it on the same row. The letter is usually bold on a line of
    its own; 2026 sets some in the line of their question ("(c) What does
    Francesca plan to do on holiday?", Q8's three), which is read the same;
  - a roman, (i) to (iv), under a letter: at x 75-101, beside its letter on
    the letter's row ("(a)" and "(i)" side by side, 2026 Q7, Q14, Q15) or on
    a line below; or set with its letter on one line, "(a) (i)" (2026 Q6).
    A letter with romans is not itself an ask: its romans are;
  - the numbered question itself when it prints no lettered part (2026 Q1, a
    matching of pictures to conversations; Q13's text conversation is lettered
    on its second page; Q16, a presentation under eight headings).
Answer-grid labels ("(a)" over an answer box, Q9 and Q11) and the "(paragraph
1)" pointers at the right of a part are not asks.

A part the paper answers for the candidate is printed matter, not an ask (2026
Q11 "One answer is given": the grid prints 8 beside (f)). The reader keys it
like any part and marks it `example`, read from the page: its answer-grid label
carries a printed answer on its row. The census (paper_census.py
PRINTED_EXAMPLES) and the card builder stand it down.

Section A is Listening: those asks are answered from a recording. The census
counts them like every other printed ask; they wait, open, for recordings.

Wingdings: the paper prints its tick as Wingdings 0xFC ("Tick (\u2713) the correct
box"). The text layer carries it as U+F0FC; it is read as U+2713, which is what
the page shows. The 2024 paper sets the same tick in Wingdings 2 at 0x50 ("P"),
carried as U+F050 in a Wingdings2 font (looked at: p3 and p17, "Tick (\u2713)"); it
is read as U+2713 too, and only in that font. Any OTHER Wingdings glyph stops
the reader. The emoji in a
text conversation (2026 Q13, Q14: U+2639, U+1F60A, set in Segoe UI Emoji) are
real characters in the text layer and are read as they are.

Checked by eye against the rendered 2026 paper: 18 questions, 360 marks
(140 + 140 + 80).
"""
import json
import os
import re
import sys

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SUBJECT = 'jc-italian'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
WINGDINGS = {0xF0FC: '✓'}
WINGDINGS2 = {0xF050: '✓'}
WHITE = 0xFFFFFF

SECTION = re.compile(r'^Section ([ABC])$')
SECTION_MARKS = re.compile(r'^(\d+) marks$')
SECTION_ONE_LINE = re.compile(r'^Section ([ABC]) (.+?) (\d+) marks$')   # 2024 p9: the banner on one line
QUESTION = re.compile(r'^Question (\d{1,2})$')
LABEL = re.compile(r'^\(([a-h])\)\s*(.*)$')
ROMAN = re.compile(r'^\((i|ii|iii|iv|v|vi|vii)\)\s*(.*)$')   # 2024 Q17(a) runs to (vii)
LETTER_ROMAN = re.compile(r'^\(([a-h])\)\s*\((i|ii|iii|iv|v|vi|vii)\)\s*(.*)$')   # 2026 Q6 "(a) (i) Why can't Angela ..."
GRID_LABEL = re.compile(r'^\([a-h]\)$')   # a bare letter: an answer grid's label
GIVEN = re.compile(r'^(\d{1,2}|[A-H])$')   # a printed answer in an answer grid's box
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
MARGIN = 80      # a question head and a section banner sit at x 57
RIGHT = 410      # "(paragraph 1)" pointers beside a part sit at x 417-453, an answer grid's labels at x 447
LABEL_MARGIN = 110  # letters sit at x 56-80 and romans at x 75-101; an answer grid's labels sit further in (Q9 x 155+, Q11 x 446)
FOOTER_Y = 775


def paper_path(year, level=LEVEL, kind='papers'):
    tail = 'paper.pdf' if kind == 'papers' else 'pdf'
    sep = '-' if kind == 'papers' else '.'
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/{kind}/{year}-{LEVEL_TOKEN[level]}{sep}{tail}')


def fileid(year, level=LEVEL):
    return 'JC013CLP000EV'


class Line:
    __slots__ = ('page', 'x0', 'y0', 'x1', 'y1', 'text', 'bold', 'written')

    def __init__(self, page, bbox, text, bold, written=()):
        self.page = page
        self.x0, self.y0, self.x1, self.y1 = bbox
        self.text = text
        self.bold = bold
        self.written = written   # bold words printed inside a gap of underscores: the paper's own answer

    def __repr__(self):
        return f'<p{self.page} y{round(self.y0)} x{round(self.x0)} {self.text[:40]!r}>'


def span_text(span):
    out = []
    for ch in span['chars']:
        code = ord(ch['c'])
        if 'Wingdings2' in span['font'].replace(' ', ''):
            if code not in WINGDINGS2:
                raise SystemExit(f'unread Wingdings 2 glyph U+{code:04X} at {[round(v) for v in ch["bbox"]]}')
            out.append(WINGDINGS2[code])
        elif 'Wingdings' in span['font']:
            if code not in WINGDINGS:
                raise SystemExit(f'unread Wingdings glyph U+{code:04X} at {[round(v) for v in ch["bbox"]]}')
            out.append(WINGDINGS[code])
        else:
            out.append(ch['c'])
    return ''.join(out)


_OPEN, _RAW = {}, {}


def open_pdf(path):
    if path not in _OPEN:  # documents stay open for the run: PyMuPDF crashes when one is collected mid-use
        _OPEN[path] = fitz.open(path)
    return _OPEN[path]


def page_lines(doc, pno):
    key = (doc.name, pno)
    if key not in _RAW:
        _RAW[key] = doc[pno - 1].get_text('rawdict')
    out = []
    for block in _RAW[key]['blocks']:
        if block['type'] != 0:
            continue
        for line in block['lines']:
            if line['bbox'][1] > FOOTER_Y:
                continue
            # A span printed in white is not on the page a student sees: 2023's
            # "Question 13" carries a white "o" after its number (p14).
            shown = [s for s in line['spans'] if s['color'] != WHITE]
            spans = [s for s in shown if ''.join(c['c'] for c in s['chars']).strip()]
            text = re.sub(r'\s+', ' ', ''.join(span_text(s) for s in shown)).strip()
            if text:
                bold = all(s['flags'] & 16 or 'Bold' in s['font'] for s in spans)
                # A gap the paper fills in itself, its answer in bold between the underscores (2022 Q18(a):
                # "Oggi è martedì, Valerio va _____" "a scuola" "________."): that part is the printed example.
                written = tuple(span_text(m).strip() for a, m, b in zip(spans, spans[1:], spans[2:])
                                if (m['flags'] & 16 or 'Bold' in m['font']) and '_' not in span_text(m)
                                and span_text(a).rstrip().endswith('_') and span_text(b).lstrip().startswith('_'))
                out.append(Line(pno, line['bbox'], text, bold, written))
    out.sort(key=lambda l: (round(l.y0), l.x0))
    return out


def cover_total(year, level=LEVEL):
    doc = open_pdf(paper_path(year, level))
    m = COVER_TOTAL.search(re.sub(r'\s+', ' ', doc[0].get_text()))
    return int(m.group(1)) if m else None


def add_part(q, letter, pno, y, words, year):
    if any(p['label'] == letter for p in q['parts']):
        raise AssertionError(f'{SUBJECT} {year}: Question {q["n"]} prints ({letter}) twice')
    q['parts'].append({'label': letter, 'page': pno, 'y': y, 'first': words, 'romans': []})


def add_roman(q, roman, pno, y, words, year):
    part = q['parts'][-1]
    if any(r['roman'] == roman for r in part['romans']):
        raise AssertionError(f'{SUBJECT} {year}: Question {q["n"]}({part["label"]}) prints ({roman}) twice')
    part['romans'].append({'roman': roman, 'page': pno, 'y': y, 'first': words})


def key(leaf):
    """The census key paper_census.py gives a leaf: (n, letter, roman)."""
    return (leaf['q'], leaf['label'], leaf['roman'])


def census(year, level=LEVEL):
    """Sections with their printed marks, and questions with their parts, in print order."""
    doc = open_pdf(paper_path(year, level))
    sections, questions, section, q = {}, [], None, None
    for pno in range(3, doc.page_count + 1):   # page 1 is the cover, page 2 the instructions
        lines = page_lines(doc, pno)
        for i, line in enumerate(lines):
            same_row = [l for l in lines if l is not line and abs(l.y0 - line.y0) < 4]
            m = SECTION_ONE_LINE.match(line.text)
            if m and line.bold and line.x0 < MARGIN:
                section = m.group(1)
                sections[section] = {'marks': int(m.group(3)), 'page': pno, 'name': m.group(2)}
                continue
            m = SECTION.match(line.text)
            if m and line.bold and line.x0 < MARGIN:
                section = m.group(1)
                marks = [int(SECTION_MARKS.match(l.text).group(1)) for l in same_row if SECTION_MARKS.match(l.text)]
                sections[section] = {'marks': marks[0] if marks else None, 'page': pno,
                                     'name': ' '.join(l.text for l in same_row if not SECTION_MARKS.match(l.text))}
                continue
            m = QUESTION.match(line.text)
            if m and line.bold and line.x0 < MARGIN:
                # An unlettered question is one ask: its text is the first printed line under the head.
                below = [l.text for l in lines[i + 1:] if l.y0 > line.y0 + 4]
                q = {'n': int(m.group(1)), 'section': section, 'page': pno, 'y': line.y0, 'parts': [],
                     'examples': [], 'first': below[0] if below else ''}
                if questions and q['n'] != questions[-1]['n'] + 1:
                    raise AssertionError(f'{SUBJECT} {year}: Question {q["n"]} follows Question {questions[-1]["n"]}')
                questions.append(q)
                continue
            if not q:
                continue
            # A row of bare letters is an answer grid laid out across the page, wherever it starts (2025 Q12's
            # grid opens at x 82, under the parts it answers; Q9's at x 119).
            across = GRID_LABEL.match(line.text) and sum(1 for l in same_row if GRID_LABEL.match(l.text)) >= 2
            # A lettered part set beside a picture, its question on its own line, is a part wherever it sits
            # (2022 Q12: "(a) What is wrong with Isabella?" at x 346, right of the messages). A grid label is bare.
            m = LABEL.match(line.text)
            if m and not across and line.x0 >= LABEL_MARGIN and len(m.group(2).split()) >= 3:
                add_part(q, m.group(1), pno, line.y0, m.group(2), year)
                continue
            if line.x0 >= LABEL_MARGIN or across:
                # An answer grid's own label with a printed answer in its box: that part is the paper's example.
                # The box is beside the label in a grid set down the page (2026 Q11: "8" beside "(f)", under "One
                # answer is given."), under it in a grid set across (2025 Q9: "2" under "(e)"; Q12: "6" under "(a)").
                m = LABEL.match(line.text)
                given = sorted((l for l in same_row if l.x0 > line.x1), key=lambda l: l.x0)
                if across:
                    given = sorted((l for l in lines if line.y1 < l.y0 < line.y1 + 40
                                    and line.x0 - 4 <= (l.x0 + l.x1) / 2 <= line.x1 + 4), key=lambda l: l.y0)
                if m and not m.group(2) and given and GIVEN.match(given[0].text):
                    q['examples'].append(m.group(1))
                continue
            beside = sorted((l for l in same_row if line.x0 < l.x0 < RIGHT), key=lambda l: l.x0)
            m = LETTER_ROMAN.match(line.text)
            if m:
                add_part(q, m.group(1), pno, line.y0, '', year)
                add_roman(q, m.group(2), pno, line.y0, m.group(3) or ' '.join(l.text for l in beside), year)
                continue
            m = ROMAN.match(line.text)
            if m:
                if not q['parts']:
                    raise AssertionError(f'{SUBJECT} {year}: Question {q["n"]} prints ({m.group(1)}) before any letter')
                add_roman(q, m.group(1), pno, line.y0, m.group(2) or ' '.join(l.text for l in beside if not ROMAN.match(l.text)), year)
                continue
            m = LABEL.match(line.text)
            if m:
                words = m.group(2) or ' '.join(l.text for l in beside if not ROMAN.match(l.text))
                # Its one gap filled in on the paper (2022 Q18(a)). A row that fills one cell of several is still an
                # ask (2026 Q3(a): "Da ___7___ anni" beside "Roberta" and the boxes it still asks to tick).
                if (m.group(2) and line.written) or (not m.group(2) and beside and all(l.written for l in beside)):
                    q['examples'].append(m.group(1))
                if not words:
                    # A letter alone on its row heads a block of the page under it: its first line is the ask's
                    # first words (2025 Q18: "(a)" over the form's fields "Nome", "Cognome" ...).
                    under = [l for l in lines if line.y1 < l.y0 < line.y1 + 40 and l.x0 > line.x0]
                    words = under[0].text if under else ''
                # The same where the filled gap is on its own line under the letter: 2023 Q2(a), "One example is
                # given.", "_________Alle sette_______" (the scheme: "a) ESEMPIO").
                if re.fullmatch(r'_{3,}[^_]+_{3,}', words.strip()):
                    q['examples'].append(m.group(1))
                add_part(q, m.group(1), pno, line.y0, words, year)
    return doc, sections, questions


def summary(year, level=LEVEL):
    doc, sections, questions = census(year, level)
    leaves = []
    for q in questions:
        for part in q['parts'] or [None]:
            for roman in (part['romans'] if part and part['romans'] else [None]):
                at = roman or part or q
                leaves.append({'q': q['n'], 'label': part['label'] if part else None,
                               'roman': roman['roman'] if roman else None, 'section': q['section'],
                               'page': at['page'], 'text': at['first'],
                               'example': bool(part) and not roman and part['label'] in q['examples']})
        unknown = set(q['examples']) - {p['label'] for p in q['parts']}
        if unknown:
            raise AssertionError(f'{SUBJECT} {year}: Question {q["n"]} answers ({sorted(unknown)}) it does not print')
    return {'year': year, 'level': level, 'fileid': fileid(year, level), 'pages': doc.page_count,
            'sections': sections,
            'questions': [{k: q[k] for k in ('n', 'section', 'page')}
                          | {'parts': [p['label'] + ''.join(f"({r['roman']})" for r in p['romans']) for p in q['parts']]}
                          for q in questions],
            'leaves': leaves, 'total': cover_total(year, level)}


def main():
    year = int(sys.argv[1])
    s = summary(year)
    if '--json' in sys.argv:
        print(json.dumps(s, ensure_ascii=False, indent=1))
        return
    by = {k: sum(1 for l in s['leaves'] if l['section'] == k) for k in s['sections']}
    print(f"{s['fileid']} {year}: {len(s['questions'])} questions, {len(s['leaves'])} asks, cover {s['total']} marks; "
          + ', '.join(f"Section {k} {v['name']} {v['marks']} ({by[k]} asks)" for k, v in s['sections'].items()))
    for q in s['questions']:
        print(f"  {q['section']} Q{q['n']} p{q['page']}: {' '.join(q['parts']) or '(whole)'}")
    for leaf in s['leaves']:
        if leaf['example']:
            print(f"  printed example: Q{leaf['q']}({leaf['label']}) {leaf['text']!r}")


if __name__ == '__main__':
    main()
