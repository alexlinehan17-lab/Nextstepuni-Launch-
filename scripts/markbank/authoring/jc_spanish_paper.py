#!/usr/bin/env python3
"""
Junior Cycle Spanish: read a question paper into the asks it prints (the census).

    python3 scripts/markbank/authoring/jc_spanish_paper.py 2026 [--json]

One Common Level paper a sitting (SEC code 012, JC012CLP000EV), 360 marks in
three sections, each opened by a grey banner "Section A | Listening | 140
marks": A Listening (Questions 1-8 in 2026), B Reading (9-15), C Writing
(16-18). The paper prints no marks against a question, only against its
section; a question's total is the scheme's.

The denominator is the paper. Every printed ask is a leaf:
  - a lettered part, (a) to (j), under a numbered "Question N": the letter at
    the left (x 57), its words after it on the same line or beside it; or
  - the numbered question itself when it prints no lettered part (2026 Q9, a
    matching grid; Q18, a letter whose eight points print without letters).
A letter printed alone on its line, with nothing beside it, reads the first
line under it as its words.

White text is not printed. The 2026 paper carries "(e)" in white (colour
0xffffff) beside its answer boxes on pages 12 and 13: invisible on the page,
present in the text layer. A span drawn in white is skipped.

Section A is Listening: those asks are answered from a recording. The census
counts them like every other printed ask; they wait, open, for recordings.

Wingdings: the paper prints its tick as Wingdings 0xFC ("Tick (✓) one box
only"). The text layer carries it as U+F0FC; it is read as U+2713, which is
what the page shows. Any OTHER Wingdings glyph stops the reader.
"""
import json
import os
import re
import sys

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SUBJECT = 'jc-spanish'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
WINGDINGS = {0xF0FC: '✓'}
WHITE = 0xFFFFFF

SECTION = re.compile(r'^Section ([ABC])$')
SECTION_MARKS = re.compile(r'^(\d+) marks$')
QUESTION = re.compile(r'^Question (\d{1,2})$')
LABEL = re.compile(r'^\(([a-j])\)\s*(.*)$')   # 2026 Q20 prints (a) to (j)
ROMAN = re.compile(r'^\((?:i|ii|iii|iv)\)$')
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
MARGIN = 80      # a question head and a section banner sit at x 57
RIGHT = 470      # the banner's marks sit at x 487; a part's "(paragraph 1)" pointer at x 454 is read with its words
LABEL_MARGIN = 110  # a part letter at the left sits at x 56-75; a bold one further right is read too (2026 Q17, x 324)
FOOTER_Y = 775


def paper_path(year, level=LEVEL, kind='papers'):
    tail = 'paper.pdf' if kind == 'papers' else 'pdf'
    sep = '-' if kind == 'papers' else '.'
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/{kind}/{year}-{LEVEL_TOKEN[level]}{sep}{tail}')


def fileid(year, level=LEVEL):
    return 'JC012CLP000EV'


class Line:
    __slots__ = ('page', 'x0', 'y0', 'x1', 'y1', 'text', 'bold', 'lead_bold')

    def __init__(self, page, bbox, text, bold, lead_bold=False):
        self.page = page
        self.x0, self.y0, self.x1, self.y1 = bbox
        self.text = text
        self.bold = bold
        self.lead_bold = lead_bold   # the line's first printed span is bold: a bold "(c)" before plain words (2024 Q14)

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
            printed = [s for s in line['spans'] if s['color'] != WHITE]   # white text is not on the page (2026 p12-13)
            spans = [s for s in printed if ''.join(c['c'] for c in s['chars']).strip()]
            text = re.sub(r'\s+', ' ', ''.join(span_text(s) for s in printed)).strip()
            if text:
                bold = all(s['flags'] & 16 or 'Bold' in s['font'] for s in spans)
                lead = re.match(r'\s*\([a-j]\)\s*$', span_text(spans[0])) and (spans[0]['flags'] & 16 or 'Bold' in spans[0]['font'])
                out.append(Line(pno, line['bbox'], text, bold, bool(lead)))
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
            if m and q and (line.x0 < LABEL_MARGIN or ((line.bold or line.lead_bold) and line.x0 < RIGHT)):
                if m.group(1) == 'i' and not (q['parts'] and q['parts'][-1]['label'] == 'h'):
                    # A roman (i) of the part above, not a letter: alone on its line, or an answer line with its
                    # heading beside it (2024 Q12(c) prints "(i) Fonsi:" and "(ii) Águeda:" under its question).
                    continue
                beside = sorted((l for l in same_row if line.x0 < l.x0 < RIGHT), key=lambda l: l.x0)
                words = m.group(2)
                if not words or ROMAN.match(words):   # "(a) (i)" on one line, its question beside it (2026 Q16)
                    words = (words + ' ' + ' '.join(l.text for l in beside)).strip()
                if not words:
                    # A letter printed alone, its sentence in a box on the line under it (2025 Q19): the part's
                    # words are the first line printed below the letter, unless that line is the next letter.
                    below = [l for l in lines[i + 1:] if l.y0 > line.y0 + 4]
                    if below and not LABEL.match(below[0].text) and not QUESTION.match(below[0].text):
                        words = below[0].text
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
