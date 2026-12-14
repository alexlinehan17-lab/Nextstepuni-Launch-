#!/usr/bin/env python3
"""The Arabic scheme's marking GRID, read cell by cell off its ruled table.

    python3 scripts/markbank/authoring/ara_grid.py 2026 hl

Q5, Q6, every literature alternative of Q7-9 and the composition Q15 are not
marked by stated answers. The scheme prints, in ONE table row per ask:

  * in the QUESTION column at the right, the question in English words
    ("Seven") and, for a literature alternative, its letter (أ ب ج);
  * in the MARKS column, the ask's tariff, then one mark for each of the three
    grid rows and the total ("35 marks / 24 marks / 6 marks / 5 marks /
    35 marks Total");
  * in the ANSWER column, a list headed "تجدر الإشارة إلى:" ("it should be
    noted") of what an answer may cover, the three grid rows in English
    (Communication and Content, Knowledge and Application of Language,
    Accuracy of Language) and, mostly, "(Responses require appropriate
    development or elaboration beyond mere textual transcription)".

The three cells share baselines, so a whole-width line welds them ("Seven 35
marks تجدر الإشارة إلى:"). The table's own RULES say where each cell is: the
long rules down the page are the column edges, the long rules across it are
the row edges, and every cell is read on its own (ara_text.page_lines with a
column clip). A row whose question cell is empty is the previous row carried
over a page break. Nothing is matched by wording; every string is the scheme's.

The join to the paper is on the question NUMBER and, for Q7-9, the printed
alternative letter, and is safe for the same reason ara_scheme's is: the
scheme's grid totals equal the tariffs the paper prints, and its criteria add
up to them (checked in blocks()).
"""
import argparse
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pymupdf                                                # noqa: E402
import ara_text                                               # noqa: E402
from ara_scheme import SCHEMES, WORDS, WORD_NO                # noqa: E402
from ara_paper import LETTERS                                 # noqa: E402

GRID_ROWS = ('Communication and Content',
             'Knowledge and Application of Language',
             'Accuracy of Language')
GRID_QUESTIONS = (5, 6, 7, 8, 9, 15)
# The label column's question word. 2019 and 2020 set Q8 in lower case ("eight") and Q9(ج) with no
# space before its letter ("Nineج"): an Arabic letter is a word character, so a closing \b missed
# it and the next question's grid ran on into this one's block.
QWORD = re.compile(r'\*?\b(' + '|'.join(WORDS) + r')(?![A-Za-z])', re.IGNORECASE)
LETTER_CELL = re.compile(r'(?:^|\s)(أ|ا|ب|ج|د|هـ|ه)(?:\s|$)')
MARKS_LINE = re.compile(r'^(\d{1,3})\s*[Mm]arks?(\s+Total)?$')
RULE_MIN = 60.0          # a cell edge, not an underline under "5 marks"


def _segments(page):
    """Every straight rule on the page, in display space: (x0, y0, x1, y1)."""
    mat = page.rotation_matrix
    out = []
    for dr in page.get_drawings():
        for it in dr['items']:
            if it[0] == 'l':
                a, b = it[1] * mat, it[2] * mat
                out.append((min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y)))
            elif it[0] == 're':
                r = pymupdf.Rect(it[1]) * mat
                if r.width < 2.5 or r.height < 2.5:
                    out.append((r.x0, r.y0, r.x1, r.y1))
    return out


def _cluster(values, tol=2.5):
    out = []
    for v in sorted(values):
        if out and v - out[-1][-1] <= tol:
            out[-1].append(v)
        else:
            out.append([v])
    return [sum(c) / len(c) for c in out]


def table(page):
    """The table's column edges (x) and row edges (y), in display space."""
    segs = _segments(page)
    vert = [(x0, y0, y1) for x0, y0, x1, y1 in segs if x1 - x0 < 2.5 and y1 - y0 >= 8]
    horiz = [(y0, x0, x1) for x0, y0, x1, y1 in segs if y1 - y0 < 2.5 and x1 - x0 >= 8]
    # A column edge: rules at one x that together run a good way down the page.
    run = collections.defaultdict(float)
    for x, y0, y1 in vert:
        run[round(x)] += y1 - y0
    cols = _cluster([x for x, n in run.items() if n >= RULE_MIN])
    if len(cols) < 3:
        return None, None
    width = cols[-1] - cols[0]
    span = collections.defaultdict(float)
    for y, x0, x1 in horiz:
        span[round(y)] += x1 - x0
    rows = _cluster([y for y, n in span.items() if n >= 0.6 * width])
    return cols, rows


def cells(page):
    """The table rows of one page: [(y0, y1, {column index: [line, ...]})]."""
    cols, rows = table(page)
    if not cols or len(rows) < 2:
        return []
    per_col = []
    for i in range(len(cols) - 1):
        per_col.append(ara_text.page_lines(page, clip=(cols[i], cols[i + 1])))
    out = []
    for y0, y1 in zip(rows, rows[1:]):
        cell = {}
        for i, lines in enumerate(per_col):
            cell[i] = [l for l in lines
                       if y0 <= (l['bbox'][1] + l['bbox'][3]) / 2 < y1]
        out.append((y0, y1, cell))
    return out


class Block:
    """One ask's row of the grid table (Q5, Q6, Q7(أ)…, Q15)."""

    def __init__(self, question, arabic_letter, page):
        self.question = question
        self.arabic_letter = arabic_letter
        self.letter = LETTERS.get(arabic_letter) if arabic_letter else None
        self.pages = [page]
        self.answer = []          # (page, text) answer-column lines, in order
        self.marks = []           # (page, text) marks-column lines, in order
        self.spans = {}           # page -> (y0, y1): where the row sits on it

    @property
    def key(self):
        return (self.question, self.letter)

    # ----------------------------------------------------------- the reading
    def _numbers(self):
        return [m for m in (MARKS_LINE.match(t) for _, t in self.marks) if m]

    def total(self):
        tot = [int(m.group(1)) for m in self._numbers() if m.group(2)]
        return tot[0] if len(tot) == 1 else None

    def criteria(self):
        """[(printed row name, marks)] — the grid rows and their printed marks.

        The marks column prints the ask's tariff first, then one mark per
        grid row in the answer column's order, then the total. The
        composition (Q15) prints no tariff of its own above the rows: "For
        any answered essay title, the marks are allocated as follows:" and
        then the three marks and the total.
        """
        plain = [int(m.group(1)) for m in self._numbers() if not m.group(2)]
        names = [t for _, t in self.answer if t in GRID_ROWS]
        if self.total() is None or not names:
            return None
        if len(plain) == len(names) + 1 and plain[0] == self.total():
            plain = plain[1:]
        if len(plain) != len(names):
            return None
        return list(zip(names, plain))

    def tariff(self):
        """The ask's printed tariff: the head of the marks cell, or (Q15)
        the printed total."""
        plain = [int(m.group(1)) for m in self._numbers() if not m.group(2)]
        names = [t for _, t in self.answer if t in GRID_ROWS]
        if len(plain) == len(names) + 1:
            return plain[0]
        return self.total()

    def indicative(self):
        """The scheme's own list, printed lines kept as printed: the head
        "تجدر الإشارة إلى:" where it prints one, then each point. A line
        that does not open with the bullet, under a bulleted point, is that
        point wrapped onto a second line and is joined back to it; any other
        line stands as printed."""
        out = []
        for _, t in self.answer:
            if not any(ara_text.is_arabic(c) for c in t):
                continue
            if out and out[-1].startswith('•') and not t.startswith('•'):
                out[-1] = f'{out[-1]} {t}'
            else:
                out.append(t)
        return out

    def english_notes(self):
        """The English the cell prints that is not a grid row name or a mark:
        "(Accept any 4)", "(Responses require ...)", and Q15's lead line,
        set in the marks cell and wrapped there ("For any answered essay
        title, the" / "marks are allocated as follows:")."""
        out = []
        lines = [t for _, t in self.marks if not MARKS_LINE.match(t)] + \
            [t for _, t in self.answer
             if t not in GRID_ROWS and not any(ara_text.is_arabic(c) for c in t)]
        # 2018 draws the rule over the total as underscores in the text layer ("________"):
        # a rule, not a note, so a run of them at either end of a line is dropped.
        lines = [re.sub(r'^_{3,}\s*|\s*_{3,}$', '', t) for t in lines]
        for t in lines:
            # 2017 Higher prints a lone ":" in Q6's marks cell: punctuation with no
            # word is not a note.
            if not re.search(r'[A-Za-z0-9]', t):
                continue
            if out and not re.search(r'[.:)]$', out[-1]):
                out[-1] = f'{out[-1]} {t}'
            else:
                out.append(t)
        return out


class AraGrid:
    def __init__(self, year, level):
        self.year, self.level = year, level
        self.path = os.path.join(SCHEMES, f'{year}-{level}.pdf')
        if not os.path.exists(self.path):
            raise FileNotFoundError(self.path)
        self.blocks = []
        self._read()

    def _read(self):
        doc = pymupdf.open(self.path)
        current = None
        try:
            for pno, page in enumerate(doc, 1):
                ncols = None
                for y0, y1, cell in cells(page):
                    ncols = len(cell)
                    label = ' '.join(l['text'] for l in cell[ncols - 1])
                    qm = QWORD.search(label)
                    if qm:
                        q = WORD_NO[qm.group(1).capitalize()]
                        lm = LETTER_CELL.search(QWORD.sub(' ', label))
                        current = Block(q, lm.group(1) if lm else None, pno)
                        self.blocks.append(current)
                    elif current is None:
                        continue
                    elif pno not in current.pages:
                        current.pages.append(pno)
                    a, b = current.spans.get(pno, (y0, y1))
                    current.spans[pno] = (min(a, y0), max(b, y1))
                    # columns, display left to right: answer ... marks, label
                    for l in cell[ncols - 2]:
                        t = l['text']
                        # 2021 sets the total's word on its own line under its
                        # figure ("30 marks" / "Total"); 2022-2026 print "30
                        # marks Total" on one line. One printed total either way.
                        last = MARKS_LINE.match(current.marks[-1][1]) if current.marks else None
                        if t.strip() == 'Total' and last and not last.group(2):
                            current.marks[-1] = (current.marks[-1][0], f'{current.marks[-1][1]} Total')
                            continue
                        current.marks.append((pno, t))
                    for i in range(ncols - 2):
                        for l in cell[i]:
                            current.answer.append((pno, l['text']))
        finally:
            doc.close()

    def grid_blocks(self):
        return [b for b in self.blocks if b.question in GRID_QUESTIONS]

    def parsing_rows(self):
        """Q14's marking points, read off the parsing table's own cells.

        The parsing ask prints a small table inside its answer cell: the word
        at the right, its parsing at the left, one row per word, and the marks
        cell beside it lists one mark per word, in order, then the total. The
        marks are NOT set on their word's baseline: on 2026 Higher page 15 the
        third "6 marks" stands level with the second line of ذهبوا's parsing,
        so a reader that pairs a mark with the line beside it splits ذهبوا's
        parsing in two and welds its tail to إلى العيادة. So a row is opened
        by the WORD column (the inner table's right-hand cell) and the
        parsing lines beside or under it belong to it; the marks are taken in
        printed order and must be exactly one per row, adding up to the total.
        Returns [(word, parsing, marks)], or None where any of that fails.
        """
        block = next((b for b in self.blocks if b.question == 14), None)
        if block is None:
            return None
        doc = pymupdf.open(self.path)
        try:
            words, parse = [], []
            for pno in block.pages:
                page = doc[pno - 1]
                cols, _rows = table(page)
                y0, y1 = block.spans[pno]
                inner = [(x0, a, b) for x0, a, x1, b in _segments(page)
                         if x1 - x0 < 2.5 and b - a >= 12
                         and cols[0] + 3 < x0 < cols[-3] - 3
                         and y0 - 1 <= a and b <= y1 + 1]
                if not inner:
                    return None
                edges = _cluster([x for x, _a, _b in inner])
                top = min(a for _x, a, _b in inner)
                if len(edges) < 2:
                    return None
                wl, wr = edges[-2], edges[-1]
                pl = edges[-3] if len(edges) >= 3 else cols[0]
                inside = lambda l: top <= (l['bbox'][1] + l['bbox'][3]) / 2 <= y1
                words += [(pno, l) for l in ara_text.page_lines(page, clip=(wl, wr)) if inside(l)]
                parse += [(pno, l) for l in ara_text.page_lines(page, clip=(pl, wl)) if inside(l)]
        finally:
            doc.close()
        rows = [[w['text'], [], pno, w['bbox'][1]] for pno, w in words]
        for pno, l in parse:
            mid = (l['bbox'][1] + l['bbox'][3]) / 2
            owner = [r for r in rows if (r[2], r[3] - 3) <= (pno, mid)]
            if not owner:
                return None
            owner[-1][1].append(l['text'])
        marks = [int(m.group(1)) for m in block._numbers() if not m.group(2)]
        if len(marks) != len(rows) or sum(marks) != block.total():
            return None
        return [(w, ' '.join(p), m) for (w, p, _pno, _y), m in zip(rows, marks)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('year', type=int)
    ap.add_argument('level')
    args = ap.parse_args()
    G = AraGrid(args.year, args.level)
    for b in G.grid_blocks():
        print(f'Q{b.question}({b.letter or "-"}) pages {b.pages} tariff {b.tariff()} '
              f'total {b.total()} criteria {b.criteria()}')
        for t in b.indicative():
            print('     ', t)
        for t in b.english_notes():
            print('   EN', t)
    return 0


if __name__ == '__main__':
    sys.exit(main())
