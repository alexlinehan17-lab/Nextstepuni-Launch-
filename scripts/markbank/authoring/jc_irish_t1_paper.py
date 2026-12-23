#!/usr/bin/env python3
"""
Junior Cycle Irish T1 (Gaeilge T1, for schools that teach through Irish): read a question paper into the asks it prints (the census).

    python3 scripts/markbank/authoring/jc_irish_t1_paper.py 2026 higher [--json]

A copy of jc_irish_paper.py (Irish T2) for subject code 083, so the T2 reader stays as it is.

The denominator is the paper. Every printed ask is a leaf:
  - a lettered part, (a) to (j), under a numbered "Ceist N" (Ordinary 2022
    Ceist 6 runs to (j)); or
  - the numbered question itself when it prints no lettered part (2026 Higher
    Ceist 6, Ordinary Ceist 5 and 9). Counting "(a)" labels alone misses these.
Numbered items inside a part ("(i) Bíonn Electric Picnic ar siúl ...", the
statements a true/false part marks one by one) stay inside their part: they are
indented (x > 65 pt), where a part label sits at the margin (x 57). Ordinary
2026 Ceist 6 prints a PART lettered "(i)" at the margin, which is why the
reader goes by position, not by the letter.

What the reader takes from the page (2026 layout, checked by eye against both
2026 papers: Higher 31 asks, Ordinary 36; 270 marks each):
  - the grey banner "Roinn A  Cluastuiscint  45 marc";
  - "Ceist N" at the margin with "(M marc)" or "(M mharc)" on the same line;
  - a part label "(a)" at the margin, its words after it on the same line;
  - tick-box options: a line with a drawn square to its right.
Roinn A is Cluastuiscint: those asks are answered from a recording, and the
census counts them like every other printed ask.

Wingdings: the paper prints its tick as Wingdings 0xFC ("Cuir tic (✓)"). The
text layer carries it as U+F0FC; it is read as U+2713, which is what the page
shows. Any OTHER Wingdings glyph stops the reader.
"""
import json
import os
import re
import sys

import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CORPUS = os.path.expanduser('~/Documents/Nextstepuni-Launch-/paper-trail-corpus')
LEVEL_CODE = {'higher': 'A', 'ordinary': 'G'}
LEVEL_TOKEN = {'higher': 'hl', 'ordinary': 'ol'}
WINGDINGS = {0xF0FC: '✓'}

SECTION = re.compile(r'^Roinn ([AB])$')
SECTION_MARKS = re.compile(r'^(\d+) marc$')
QUESTION = re.compile(r'^Ceist (\d+)$')
MARKS = re.compile(r'^\((\d+) m(?:h)?arc\)$')
LABEL = re.compile(r'^\(([a-j])\)\s*(.*)$')
ITEM = re.compile(r'^\((i|ii|iii|iv|v|vi|vii|viii)\)\s*(.*)$')
FURNITURE = re.compile(r'^(Scrúdú Deiridh na Sraithe Sóisearaí, \d{4}|Gaeilge T1 - (Ard|Gnáth)leibhéal|\d{1,2})$')
MARGIN = 65  # a part label sits at x 57; an item inside a part at x 71 or 85
SECTION_MARGIN = 100  # the grey "Roinn A" banner: x 57 on most papers, x 69-70 on the 2024 Higher paper


def paper_path(year, level, kind='exampapers'):
    return os.path.join(CORPUS, kind, str(year), fileid(year, level) + '.pdf')


def fileid(year, level):
    return f'JC083{LEVEL_CODE[level]}LP000IV'


class Line:
    __slots__ = ('page', 'x0', 'y0', 'x1', 'y1', 'text')

    def __init__(self, page, bbox, text):
        self.page = page
        self.x0, self.y0, self.x1, self.y1 = bbox
        self.text = text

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
            text = re.sub(r'\s+', ' ', ''.join(span_text(s) for s in line['spans'])).strip()
            if text and not FURNITURE.match(text):
                out.append(Line(pno, line['bbox'], text))
    out.sort(key=lambda l: (round(l.y0), l.x0))
    return out


def squares(doc, pno):
    return [d['rect'] for d in doc[pno - 1].get_drawings()
            if 6 < d['rect'].width < 20 and 6 < d['rect'].height < 20]


def census(year, level):
    """Questions with their parts, in print order."""
    doc = open_pdf(paper_path(year, level))
    questions, section, q = [], None, None
    for pno in range(2, doc.page_count + 1):
        lines = page_lines(doc, pno)
        for i, line in enumerate(lines):
            same_row = [l for l in lines if l is not line and abs(l.y0 - line.y0) < 4]
            m = SECTION.match(line.text)
            if m and line.x0 < SECTION_MARGIN and pno > 2:   # page 2 is the instructions page
                section = m.group(1)
                continue
            m = QUESTION.match(line.text)
            if m and line.x0 < MARGIN:
                marks = [int(MARKS.match(l.text).group(1)) for l in same_row + lines[i + 1:i + 2] if MARKS.match(l.text)]
                # An unlettered question is one ask: its text is the first
                # printed line under the head at the margin (the census flags an
                # empty one). Not any line: 2022 Ordinary Ceist 7 prints the tab
                # "Dráma" of its notes box above the ask, and 2024 Higher Ceist 8
                # a "Máthair Athair Seanmháthair" picture caption.
                below = [l for l in lines[i + 1:] if l.y0 > line.y0 + 4 and not MARKS.match(l.text)]
                at_margin = [l.text for l in below if l.x0 < MARGIN and l.text.strip()]
                first = at_margin[0] if at_margin else (below[0].text if below else '')
                q = {'n': int(m.group(1)), 'marks': marks[0] if marks else None, 'section': section,
                     'page': pno, 'y': line.y0, 'parts': [], 'first': first}
                questions.append(q)
                continue
            m = LABEL.match(line.text)
            # A part is the next letter after the last one: 2026 Higher Ceist 9(b) prints a table whose rows
            # "(i) beag, a. ...", "(ii) foclóir, m. ..." sit at x 62, inside the margin, after part (b).
            if m and q and line.x0 < MARGIN and m.group(1) == 'abcdefghij'[len(q['parts'])]:
                words = m.group(2) or ' '.join(l.text for l in sorted(same_row, key=lambda l: l.x0) if l.x0 > line.x0)
                q['parts'].append({'label': m.group(1), 'page': pno, 'y': line.y0, 'first': words})
    return doc, questions


def summary(year, level):
    doc, questions = census(year, level)
    leaves = []
    for q in questions:
        for part in q['parts'] or [None]:
            leaves.append({'q': q['n'], 'label': part['label'] if part else None, 'section': q['section'],
                           'page': (part or q)['page'], 'text': (part or q)['first']})
    return {'year': year, 'level': level, 'fileid': fileid(year, level), 'pages': doc.page_count,
            'questions': [{k: q[k] for k in ('n', 'marks', 'section', 'page')} | {'parts': [p['label'] for p in q['parts']]}
                          for q in questions],
            'leaves': leaves}


def main():
    year, level = int(sys.argv[1]), sys.argv[2]
    s = summary(year, level)
    if '--json' in sys.argv:
        print(json.dumps(s, ensure_ascii=False, indent=1))
        return
    total = sum(q['marks'] or 0 for q in s['questions'])
    print(f"{s['fileid']}: {len(s['questions'])} questions, {len(s['leaves'])} asks, {total} marks")
    for q in s['questions']:
        print(f"  Roinn {q['section']} Ceist {q['n']} ({q['marks']}) p{q['page']}: {''.join(q['parts']) or '(whole)'}")


if __name__ == '__main__':
    main()
