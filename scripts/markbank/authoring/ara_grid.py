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
# The same three rows as some schemes print them (14 Dec 2026): in other capitals ("Communication
# and content", "Accuracy of language": 2017-2019 and 2021 Ordinary), with a colon ("Communication
# and Content:", 2019 Ordinary Q9(د)), and the second row renamed for the poetry question,
# "Application of Language and Literary analysis" (2017-2019 and 2021 Ordinary). Each is one of the
# three rows by its place and its mark; the card shows the name the scheme prints.
ROW_IDS = {'communication and content': 'communication',
           'knowledge and application of language': 'knowledge',
           'application of language and literary analysis': 'knowledge',
           'accuracy of language': 'accuracy'}
# A speck the text layer welds onto a mark: 2019 Higher p9 prints a 4-point "4" after Q9(ب)'s
# "6 marks" (a dot on the rendered page). Listed, never inferred.
MARKS_SPECKS = {(2019, 'hl'): {'6 marks4': '6 marks'}}


def row_id(text):
    """Which of the three grid rows a printed line names, or None."""
    return ROW_IDS.get(re.sub(r'\s+', ' ', text).strip().rstrip(':.').strip().lower())


def row_name(text):
    """The row's name as printed, without a closing colon."""
    return re.sub(r'\s+', ' ', text).strip().rstrip(':').strip()
GRID_QUESTIONS = (5, 6, 7, 8, 9, 15)
# The label column's question word. 2019 and 2020 set Q8 in lower case ("eight") and Q9(ج) with no
# space before its letter ("Nineج"): an Arabic letter is a word character, so a closing \b missed
# it and the next question's grid ran on into this one's block.
# 2017 Higher sets the letter BEFORE the word with no space ("اNine", "جNine"): an Arabic letter is a
# word character on that side too, so the opening \b missed it and Q9(أ) ran on inside Q8's block
# (14 Dec 2026). The word is delimited by Latin letters only.
QWORD = re.compile(r'\*?(?<![A-Za-z])(' + '|'.join(WORDS) + r')(?![A-Za-z])', re.IGNORECASE)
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


def _split(page):
    segs = _segments(page)
    vert = [(x0, y0, y1) for x0, y0, x1, y1 in segs if x1 - x0 < 2.5 and y1 - y0 >= 8]
    horiz = [(y0, x0, x1) for x0, y0, x1, y1 in segs if y1 - y0 < 2.5 and x1 - x0 >= 8]
    return vert, horiz


def table(page):
    """The table's column edges (x) and row edges (y), in display space."""
    return _table(*_split(page))


def tables(page):
    """[(cols, rows)] for each separately ruled table on the page, top to bottom.

    A page can hold two tables whose columns do not line up: 2017 Higher p11 sets Q12-13 in one
    and Q14 in another whose marks column is 26 points wider, and 2018 Ordinary p9 likewise. Read
    as one table, the second's marks cell is cut in two ("4 ma" / "rks"). The tables are told apart
    by their vertical rules, which do not cross the gap between them. Where every table on the
    page keeps the page's own column edges this is the page read as one table, exactly as before.
    """
    vert, horiz = _split(page)
    whole = _table(vert, horiz)
    if not whole[0]:
        return []
    bands = []
    for y0, y1 in sorted((a, b) for _x, a, b in vert):
        if bands and y0 <= bands[-1][1] + 3:
            bands[-1][1] = max(bands[-1][1], y1)
        else:
            bands.append([y0, y1])
    if len(bands) < 2:
        return [whole]
    out = []
    for a, b in bands:
        cols, rows = _table([v for v in vert if v[1] >= a - 1 and v[2] <= b + 1],
                            [h for h in horiz if a - 3 <= h[0] <= b + 3])
        if cols and len(rows) >= 2:
            out.append((cols, rows))
    same = lambda xs, ys: len(xs) == len(ys) and all(abs(x - y) <= 2.5 for x, y in zip(xs, ys))
    if all(same(cols, whole[0]) for cols, _rows in out):
        return [whole]
    return out


def _table(vert, horiz):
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
    """The table rows of one page: [(y0, y1, {column index: [line, ...]})].

    A row's columns are the edges whose rules run down THAT row. The parsing question's answer
    cell holds a small table of its own, and its rules are column edges only inside that row: on
    2018 Ordinary p9 they stop above Q15's row, whose row names they would otherwise cut in two
    ("Communica" / "tion and Content"). A row every edge runs down is read exactly as before.
    """
    out = []
    vert, _horiz = _split(page)
    cache = {}

    def lines(x0, x1):
        if (x0, x1) not in cache:
            cache[(x0, x1)] = ara_text.page_lines(page, clip=(x0, x1))
        return cache[(x0, x1)]

    for cols, rows in tables(page):
        if not cols or len(rows) < 2:
            continue
        for y0, y1 in zip(rows, rows[1:]):
            def runs_down(x):
                covered = sum(min(b, y1) - max(a, y0) for vx, a, b in vert
                              if abs(vx - x) <= 3 and min(b, y1) > max(a, y0))
                return covered >= 0.5 * (y1 - y0)
            edges = [x for x in cols if runs_down(x)]
            if len(edges) < 3:
                edges = cols
            cell = {}
            for i in range(len(edges) - 1):
                cell[i] = [l for l in lines(edges[i], edges[i + 1])
                           if y0 <= (l['bbox'][1] + l['bbox'][3]) / 2 < y1]
            out.append((y0, y1, cell))
    return out


# Under a bulleted point, a line that opens with a dash is a point of its own (a sub-list), and a
# line that closes with a colon is a head for what follows; neither is the bullet above it wrapped
# (2017 Higher Q9(أ), pp6-7: "• بعث النبي الكريم للناس بعد:" / "- فترة من الفتنة واليأس." ... /
# "والتاكيد على ما يلي:").
OWN_LINE = re.compile(r'^\s*[-–—]\s|.*:\s*$')
QWORD_LINE = re.compile(r'^\*?(' + '|'.join(WORDS) + r')$', re.IGNORECASE)
LETTER_LINE = re.compile(r'^(أ|ا|ب|ج|د|هـ|ه)$')


def _asks_of(rows):
    """The table's rows, one ask to a row, where a page sets them otherwise (2021 Ordinary).

    - p7 prints the labels of Q8(ب) and Q8(ج) at the head of the MARKS cell ("Eight" / "ب" above
      "24 marks"), the label cell beside it empty: read where they stand, both asks ran on inside
      Q8(أ). A marks cell that opens with a bare question word, beside an empty label cell, gives
      its opening lines to the label.
    - p9 rules Q9(ب) and Q9(ج) as ONE row with both labels in its label cell. The first ask
      ends at the total it prints ("35 marks Total"), so the row is cut under each total but the
      last and each part takes its own label.
    Every other row is passed on as it is.
    """
    mid = lambda l: (l['bbox'][1] + l['bbox'][3]) / 2
    for y0, y1, cell in rows:
        n = len(cell)
        if n < 3:
            yield y0, y1, cell
            continue
        label, marks = cell[n - 1], cell[n - 2]
        if not label and marks and QWORD_LINE.match(marks[0]['text'].strip()):
            k = 2 if len(marks) > 1 and LETTER_LINE.match(marks[1]['text'].strip()) else 1
            cell = {**cell, n - 1: marks[:k], n - 2: marks[k:]}
            label, marks = cell[n - 1], cell[n - 2]
        heads = [i for i, l in enumerate(label) if QWORD.search(l['text'])]
        totals = [l['bbox'][3] for l in marks if re.search(r'\bTotal\b', l['text'])]
        if len(heads) < 2 or len(totals) < len(heads):
            yield y0, y1, cell
            continue
        cuts = [y0] + [t + 2 for t in totals[:len(heads) - 1]] + [y1]
        for i, h in enumerate(heads):
            a, b = cuts[i], cuts[i + 1]
            part = {c: [l for l in cell[c] if a <= mid(l) < b] for c in range(n - 1)}
            part[n - 1] = label[h:heads[i + 1] if i + 1 < len(heads) else len(label)]
            yield a, b, part


MIXED_ROW = re.compile(r'^(.*[\u0600-\u06FF])\s*:?\s*([A-Za-z][A-Za-z ]*[A-Za-z])\s*:?$')


def _split_row_name(text):
    """A row name set on the baseline of the list's head is its own line: 2019 Ordinary p8 prints
    "Communication and Content:" at the left of Q9(د)'s "تجدر الإشارة إلى", and one printed line
    holds both. Any other line is itself."""
    m = MIXED_ROW.match(text)
    if m and row_id(m.group(2)):
        return [m.group(2), m.group(1).strip()]
    return [text]


class Block:
    """One ask's row of the grid table (Q5, Q6, Q7(أ)…, Q15)."""

    def __init__(self, question, arabic_letter, page):
        self.question = question
        self.arabic_letter = arabic_letter
        self.letter = LETTERS.get(arabic_letter) if arabic_letter else None
        self.pages = [page]
        self.answer = []          # (page, text) answer-column lines, in order
        self.accept = []          # (page, text) lines of the "Accept" column (2014-2021 layout)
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
        names = self._row_names()
        if self.total() is None or not names:
            return None
        if len(plain) == len(names) + 1 and plain[0] == self.total():
            plain = plain[1:]
        if len(plain) != len(names):
            return None
        return list(zip(names, plain))

    def _row_names(self):
        """The grid rows the answer cell prints, by the name printed. A name printed twice running
        is one row: 2018 Higher p5 sets "Communication and Content" twice over Q6, in two types,
        against three marks (18, 8, 4) and the total they make."""
        names = []
        for _, t in self.answer:
            if row_id(t) and not (names and row_id(names[-1]) == row_id(t)):
                names.append(row_name(t))
        return names

    def tariff(self):
        """The ask's printed tariff: the head of the marks cell, or (Q15)
        the printed total."""
        plain = [int(m.group(1)) for m in self._numbers() if not m.group(2)]
        names = self._row_names()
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
            if out and out[-1].startswith('•') and not t.startswith('•') and not OWN_LINE.match(t):
                out[-1] = f'{out[-1]} {t}'
            else:
                out.append(t)
        # The "Accept" cell is one sentence set in a narrow column (2017 Higher Q7: four lines);
        # it follows the list as one line.
        accept = ' '.join(t for _, t in self.accept if any(ara_text.is_arabic(c) for c in t))
        if accept:
            out.append(accept)
        return out

    def english_notes(self):
        """The English the cell prints that is not a grid row name or a mark:
        "(Accept any 4)", "(Responses require ...)", and Q15's lead line,
        set in the marks cell and wrapped there ("For any answered essay
        title, the" / "marks are allocated as follows:")."""
        out = []
        lines = [t for _, t in self.marks if not MARKS_LINE.match(t)] + \
            [t for _, t in self.answer
             if not row_id(t) and not any(ara_text.is_arabic(c) for c in t)]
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
                for y0, y1, cell in _asks_of(cells(page)):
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
                        t = MARKS_SPECKS.get((self.year, self.level), {}).get(t, t)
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
                            # The 2014-2021 table has a fourth column at the far left, headed
                            # "Accept": what else the scheme accepts for the question. It is a
                            # cell of its own, not the opening of the answer.
                            if ncols == 4 and i == 0:
                                current.accept.append((pno, l['text']))
                                continue
                            for t in _split_row_name(l['text']):
                                current.answer.append((pno, t))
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

    def parsing_points(self):
        """Q14's marking points in an older scheme (2017-2020), which parsing_rows cannot read.

        The inner table is the same (word at the right, its parsing at the left) but four things
        differ from 2021 on, each seen on the page (14 Dec 2026):
        - it may open with a header row ("الكلمة" / "إعرابها") and a merged row restating the
          sentence, neither of which is a word (2017-2019 Ordinary);
        - a row may hold no word, only a parsing of the whole clause (2020 Higher p13, "الجملة
          الفعلية تخاطبين الأستاذ في محل نصب حال.");
        - the last word may be set under the table's rules (2019 Ordinary p11, "مكتبه"); and
        - the marks may be one per parsing LINE, not one per word (2018 Ordinary p9: seven lines,
          seven marks), or one per parsing point where a point wraps (2018 Higher p13: nine lines,
          eight marks, the eighth line "حذف النون." closing the seventh).
        So: a row is a row of the inner table that its word/parsing divider runs down; lines under
        the table are one more row; and the marks, read in printed order with where they stand,
        are one per row, or one per line, or (between the two) each on the line it stands beside,
        a line with no mark closing the point above it. They must add up to the printed total.
        Returns ([(text, marks)], english note) or None.
        """
        block = next((b for b in self.blocks if b.question == 14), None)
        if block is None or len(block.pages) != 1:
            return None
        pno = block.pages[0]
        doc = pymupdf.open(self.path)
        try:
            page = doc[pno - 1]
            y0, y1 = block.spans[pno]
            own = [cols for cols, rows in tables(page) if rows[0] - 2 <= y0 and y1 <= rows[-1] + 2]
            if not own:
                return None
            cols = own[0]
            inner = [(x0, a, b) for x0, a, x1, b in _segments(page)
                     if x1 - x0 < 2.5 and b - a >= 12
                     and cols[0] + 3 < x0 < cols[-3] - 3 and y0 - 1 <= a and b <= y1 + 1]
            edges = _cluster([x for x, _a, _b in inner])
            if len(edges) < 3:
                return None
            pl, wl, wr = edges[-3], edges[-2], edges[-1]
            mid = lambda l: (l['bbox'][1] + l['bbox'][3]) / 2
            spans = _cluster_spans([(a, b) for x, a, b in inner if abs(x - wl) <= 3])
            words = ara_text.page_lines(page, clip=(wl, wr))
            parse = ara_text.page_lines(page, clip=(pl, wl))
            rows = []                           # [word, [(y, parsing line)]]
            for a, b in spans:
                w = ' '.join(l['text'] for l in words if a <= mid(l) < b).strip()
                ps = [(mid(l), l['text']) for l in parse if a <= mid(l) < b]
                if w == 'الكلمة' or not (w or ps):
                    continue
                if not ps:
                    return None
                rows.append([w, ps])
            if not rows:
                return None
            bottom = max(b for _a, b in spans)
            under = [l for l in ara_text.page_lines(page, clip=(pl, wr)) if bottom <= mid(l) <= y1]
            tail = [(mid(l), l['text']) for l in under if any(ara_text.is_arabic(c) for c in l['text'])]
            if tail:
                rows.append(['', tail])
            latin = [l['text'].strip() for l in under
                     if not any(ara_text.is_arabic(c) for c in l['text'])]
            marks, total = [], None
            for l in ara_text.page_lines(page, clip=(cols[-3], cols[-2])):
                if not y0 <= mid(l) <= y1:
                    continue
                m = re.match(r'^(\d{1,3})\s*(?:[Mm]arks?)?(\s+Total)?$', l['text'].strip())
                if not m:
                    return None
                if m.group(2):
                    total = int(m.group(1))
                else:
                    marks.append((mid(l), int(m.group(1))))
        finally:
            doc.close()
        if total is None or sum(m for _y, m in marks) != total:
            return None
        # A raised ordinal ("1" with "st" set above the line) is read as a line of its own.
        raised = [t for t in latin if t in ('st', 'nd', 'rd', 'th')]
        note = ' '.join(t for t in latin if t not in raised)
        if raised:
            if len(raised) != 1 or len(re.findall(r'(?<![\w.])\d(?= )', note)) != 1:
                return None
            note = re.sub(r'(?<![\w.])(\d)(?= )', r'\g<1>' + raised[0], note)
        lines = [(y, t, i, k) for i, (_w, ps) in enumerate(rows) for k, (y, t) in enumerate(ps)]
        head = lambda i, k, t: f'{rows[i][0]} {t}'.strip() if k == 0 else t
        # Which row of the table (which word) each point belongs to, for a card that must
        # group its points by word (ara_all.parsing_table: more than six points).
        self.parsing_words = [w for w, _ps in rows]
        self.parsing_point_rows = None
        if len(marks) == len(rows):
            points = [(f'{w} {" ".join(t for _y, t in ps)}'.strip(), m)
                      for (w, ps), (_y, m) in zip(rows, marks)]
            self.parsing_point_rows = list(range(len(rows)))
        elif len(marks) == len(lines):
            points = [(head(i, k, t), m) for (_y, t, i, k), (_my, m) in zip(lines, marks)]
            self.parsing_point_rows = [i for _y, _t, i, _k in lines]
        elif len(rows) < len(marks) < len(lines):
            # Each mark on the line it stands beside, in order: the placing with the least
            # total distance. A line left without a mark closes the point above it, so the
            # first line must carry one.
            import itertools
            best = min(itertools.combinations(range(len(lines)), len(marks)),
                       key=lambda pick: sum(abs(lines[j][0] - marks[n][0]) for n, j in enumerate(pick)))
            if best[0] != 0:
                return None
            points = []
            self.parsing_point_rows = []
            for j, (_y, t, i, k) in enumerate(lines):
                if j in best:
                    points.append([head(i, k, t), marks[best.index(j)][1]])
                    self.parsing_point_rows.append(i)
                else:
                    points[-1][0] = f'{points[-1][0]} {t}'
            points = [tuple(pt) for pt in points]
        else:
            return None
        return points, note


def _cluster_spans(spans, tol=3.0):
    """Row spans along one rule, a doubled rule's two copies read as one."""
    out = []
    for a, b in sorted(spans):
        if out and abs(a - out[-1][0]) <= tol and abs(b - out[-1][1]) <= tol:
            continue
        out.append((a, b))
    return out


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
