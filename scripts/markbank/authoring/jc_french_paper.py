#!/usr/bin/env python3
"""
Junior Cycle French: read a question paper into the asks it prints (the census).

    python3 scripts/markbank/authoring/jc_french_paper.py 2026 [--json]

One Common Level paper a sitting (SEC code 010, JC010CLP000EV), 360 marks in
three sections, each opened by a grey banner "Section A | Listening | 140
marks": A Listening (Questions 1-7), B Reading, C Writing. The paper prints
no marks against a question, only against its section; a question's total is
the scheme's.

The denominator is the paper. Every printed ask is a leaf:
  - a lettered part, (a) to (h), under a numbered "Question N": the letter
    bold at the left (x 57; x 62 in a matching table's rows, 2026 Q9; x 75
    for the points of a writing task, 2026 Q17; x 85 for 2025 Q17's, indented
    under their lead-in), its words after it on the
    same line or beside it on the same row; or
  - the numbered question itself when it prints no lettered part (2026 Q2,
    a form of six fields to fill; Q8, a matching grid; Q15, a gap-fill).
Answer-space labels ("1.", "2.", "for Élisa?") and the "Section 1" pointers
set at the right of a Question 14 part are not asks.

Section A is Listening: those asks are answered from a recording. The census
counts them like every other printed ask; they wait, open, for recordings.

Wingdings: the paper prints its tick as Wingdings 0xFC ("putting a tick (✓)").
The text layer carries it as U+F0FC; it is read as U+2713, which is what the
page shows. Any OTHER Wingdings glyph stops the reader.

Checked by eye against the rendered 2026 paper: 17 questions, 68 asks
(Listening 27, Reading 29, Writing 12), 360 marks (140 + 140 + 80). And
the 2025 paper: 17 questions, 73 asks (Listening 32, Reading 23, Writing 18),
360 marks; its Q15 prints (a) to (g). And the 2023 paper: 18 questions (Listening
Q1-Q8, Reading Q9-Q15, Writing Q16-Q18), 76 asks (29, 30, 17), 360 marks.
"""
import json
import os
import re
import sys

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SUBJECT = 'jc-french'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
WINGDINGS = {0xF0FC: '✓'}
WHITE = 0xFFFFFF

SECTION = re.compile(r'^Section ([ABC])$')
SECTION_MARKS = re.compile(r'^(\d+) marks$')
QUESTION = re.compile(r'^Question (\d{1,2})$')
LABEL = re.compile(r'^\(([a-h])\)\s*(.*)$')   # 2025 Q15 prints (a) to (g)
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
MARGIN = 80      # a part letter sits at x 57, 62 or 75; answer-space numbers "1." at x 61-66 are not letters
RIGHT = 470      # "Section 1" pointers beside a Question 14 part, and the banner's marks, sit at x >= 470
LABEL_MARGIN = 110  # 2025 Q17 sets its letters (a)-(f) at x 85, indented under "In your email, write about each of the following:";
                    # 2024 Q17 sets them at x 106, under "In your blog, write about each of the following:"
FOOTER_Y = 775


def paper_path(year, level=LEVEL, kind='papers'):
    tail = 'paper.pdf' if kind == 'papers' else 'pdf'
    sep = '-' if kind == 'papers' else '.'
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/{kind}/{year}-{LEVEL_TOKEN[level]}{sep}{tail}')


def fileid(year, level=LEVEL):
    return 'JC010CLP000EV'


class Line:
    __slots__ = ('page', 'x0', 'y0', 'x1', 'y1', 'text', 'bold')

    def __init__(self, page, bbox, text, bold):
        self.page = page
        self.x0, self.y0, self.x1, self.y1 = bbox
        self.text = text
        self.bold = bold

    def __repr__(self):
        return f'<p{self.page} y{round(self.y0)} x{round(self.x0)} {self.text[:40]!r}>'


def span_text(span):
    out = []
    for ch in span['chars']:
        code = ord(ch['c'])
        if 'Wingdings' in span['font']:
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
                out.append(Line(pno, line['bbox'], text, bold))
    out.sort(key=lambda l: (round(l.y0), l.x0))
    return out


def cover_total(year, level=LEVEL):
    doc = open_pdf(paper_path(year, level))
    m = COVER_TOTAL.search(re.sub(r'\s+', ' ', doc[0].get_text()))
    return int(m.group(1)) if m else None


def census(year, level=LEVEL):
    """Sections with their printed marks, and questions with their parts, in print order."""
    doc = open_pdf(paper_path(year, level))
    sections, questions, section, q = {}, [], None, None
    for pno in range(3, doc.page_count + 1):   # page 1 is the cover, page 2 the instructions
        lines = page_lines(doc, pno)
        for i, line in enumerate(lines):
            same_row = [l for l in lines if l is not line and abs(l.y0 - line.y0) < 4]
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
                     'first': below[0] if below else ''}
                if questions and q['n'] != questions[-1]['n'] + 1:
                    raise AssertionError(f'{SUBJECT} {year}: Question {q["n"]} follows Question {questions[-1]["n"]}')
                questions.append(q)
                continue
            m = LABEL.match(line.text)
            if m and q and line.x0 < LABEL_MARGIN:
                beside = sorted((l for l in same_row if line.x0 < l.x0 < RIGHT), key=lambda l: l.x0)
                words = m.group(2) or ' '.join(l.text for l in beside)
                if any(p['label'] == m.group(1) for p in q['parts']):
                    raise AssertionError(f'{SUBJECT} {year}: Question {q["n"]} prints ({m.group(1)}) twice')
                q['parts'].append({'label': m.group(1), 'page': pno, 'y': line.y0, 'first': words})
    return doc, sections, questions


def summary(year, level=LEVEL):
    doc, sections, questions = census(year, level)
    leaves = []
    for q in questions:
        for part in q['parts'] or [None]:
            leaves.append({'q': q['n'], 'label': part['label'] if part else None, 'section': q['section'],
                           'page': (part or q)['page'], 'text': (part or q)['first']})
    return {'year': year, 'level': level, 'fileid': fileid(year, level), 'pages': doc.page_count,
            'sections': sections,
            'questions': [{k: q[k] for k in ('n', 'section', 'page')} | {'parts': [p['label'] for p in q['parts']]}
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
        print(f"  {q['section']} Q{q['n']} p{q['page']}: {''.join(q['parts']) or '(whole)'}")


if __name__ == '__main__':
    main()
