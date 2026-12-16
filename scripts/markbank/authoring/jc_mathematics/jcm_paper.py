"""Read a Junior Cycle Mathematics question booklet: the census and each part's place on the page.

    python3 scripts/markbank/authoring/jc_mathematics/jcm_paper.py 2026 hl      (from the repository root)

The JC booklet (one paper per level since 2022) prints:
  * "Question N" at the left margin (x ~57) with "(Suggested maximum time: ...)" on the same row;
  * a question stem at x ~57, letter markers "(a)" at x ~57 with their text at x ~85,
    roman markers "(i)" at x ~85 with their text at x ~113;
  * answer boxes: black-ruled rectangles filled with a grey grid, or empty;
  * extra-work pages at the back, headed "Page for extra work."

Nothing here is typed from the paper. Every count comes from the markers on the page, and
the census is checked by eye against the printed pages before a card is written (JC-LANE.md).
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import mathtext as M  # noqa: E402
import cambria  # noqa: E402

CORPUS = os.path.expanduser('~/Documents/Nextstepuni-Launch-/paper-trail-corpus')
LEVEL_CODE = {'hl': 'A', 'ol': 'G'}
LEVEL_WORD = {'hl': 'higher', 'ol': 'ordinary'}
ROMANS = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii']
LETTER_X = (50, 66)      # "(a)" at the margin
ROMAN_X = (78, 94)       # "(i)" one indent in
FOOTER_Y = 772           # "Junior Cycle Final Examination 2026" and the page number sit below this
QUESTION = re.compile(r'^Question\s+(\d+)\b')
MARK = re.compile(r'^\(([a-h]|i{1,3}|iv|vi{0,3})\)')
EXTRA_WORK = re.compile(r'^Page for extra work')
FURNITURE = re.compile(r'^(Copyright notice|Acknowledgements|Do not write on this page)')


def paper_path(year, lv, lang='EV'):
    return f'{CORPUS}/exampapers/{year}/JC003{LEVEL_CODE[lv]}LP000{lang}.pdf'


def scheme_path(year, lv, lang='EV'):
    return f'{CORPUS}/markingschemes/{year}/JC003{LEVEL_CODE[lv]}LP000{lang}.pdf'


@dataclass
class Line:
    page: int          # 1-based PDF page
    x0: float
    y0: float
    x1: float
    y1: float
    text: str


@dataclass
class Box:
    """A ruled answer area. `grid` = it holds the grey working grid."""
    page: int
    rect: fitz.Rect
    grid: bool
    texts: list = field(default_factory=list)     # Lines printed inside it
    items: list = field(default_factory=list)     # non-grid drawings/images inside it: fitz.Rect

    @property
    def blank(self):
        return not self.texts and not self.items


@dataclass
class Marker:
    kind: str          # 'Q', 'L' or 'R'
    q: int
    letter: str | None
    roman: str | None
    page: int
    y: float
    line: Line

    @property
    def key(self):
        return (self.q, self.letter, self.roman)


def _grey(color):
    return color is not None and len(color) == 3 and min(color) > 0.55 and max(color) - min(color) < 0.08


def _rule(d):
    """A grey working-grid line: a stroke (2025, 2026) or a thin grey filled rectangle (2024)."""
    if _grey(d.get('color')) and (d.get('width') or 0) <= 0.75:
        return True
    r = d['rect']
    return (d.get('color') is None and _grey(d.get('fill')) and len(d['items']) == 1 and d['items'][0][0] == 're'
            and min(r.width, r.height) <= 1.2)


def _frame(d):
    """A black-ruled answer frame: one stroked rectangle (2025, 2026), or a black-filled outline, an
    outer rectangle with its inner edge cut out (2024)."""
    r = d['rect']
    if r.width < 150 or r.height < 25:
        return False
    if len(d['items']) == 1 and d['items'][0][0] == 're' and d.get('color') is not None and max(d['color']) < 0.2:
        return True
    if (d.get('color') is None and d.get('fill') is not None and max(d['fill']) < 0.2
            and d['items'][0][0] == 're' and len(d['items']) > 1):
        pts = [p for it in d['items'][1:] for p in it[1:] if isinstance(p, fitz.Point)]
        return bool(pts) and all(min(abs(p.x - r.x0), abs(p.x - r.x1)) < 2.5 or min(abs(p.y - r.y0), abs(p.y - r.y1)) < 2.5
                                 for p in pts)
    return False


class Paper:
    def __init__(self, year, lv, lang='EV'):
        self.year, self.lv = year, lv
        self.path = paper_path(year, lv, lang)
        self.doc = fitz.open(self.path)
        self.lines = {}      # page -> [Line]
        self.boxes = {}      # page -> [Box]
        self.figures = {}    # page -> [fitz.Rect] non-grid drawings and images outside answer boxes
        self.content_pages = []
        self.glyphs = cambria.load()
        self.fix = {}
        for i, page in enumerate(self.doc):
            pn = i + 1
            self.lines[pn] = self._lines(page, pn)
            if any(EXTRA_WORK.match(l.text) for l in self.lines[pn]):
                continue
            self.boxes[pn], self.figures[pn] = self._boxes(page, pn)
            self.content_pages.append(pn)
        self.markers = self._markers()

    # ---------------------------------------------------------------- page reading
    def _lines(self, page, pn):
        out = []
        lines, self.fix[pn] = cambria.repaired_lines(page, self.glyphs)
        for l in lines:
            for s in l['spans']:
                if s['text'] and not s['text'].strip():
                    s['text'] = ' '          # mathtext drops a span of two spaces outright
            spans = [s for s in l['spans'] if s['text']]
            for a, b in zip(spans, spans[1:]):
                # a gap the PDF leaves between two spans is a space its text layer forgot
                if b['bbox'][0] - a['bbox'][2] > 1.5 and not a['text'].endswith(' ') and not b['text'].startswith(' '):
                    b['text'] = ' ' + b['text']
            if True:
                t = M.line_text(l).strip()
                if not t or l['bbox'][1] >= FOOTER_Y:
                    continue
                x0, y0, x1, y1 = l['bbox']
                out.append(Line(pn, x0, y0, x1, y1, t))
        out.sort(key=lambda l: (round(l.y0), l.x0))
        return out

    def _boxes(self, page, pn):
        drawings = page.get_drawings()
        grey = [d['rect'] for d in drawings if _rule(d)]
        cand = [d['rect'] for d in drawings if _frame(d)]
        boxes = []
        for r in cand:
            inner = fitz.Rect(r.x0 + 1, r.y0 + 1, r.x1 - 1, r.y1 - 1)
            outer = fitz.Rect(r.x0 - 1.5, r.y0 - 1.5, r.x1 + 1.5, r.y1 + 1.5)
            n_grid = sum(1 for g in grey if outer.contains(g))     # grid lines may run edge to edge
            texts = [l for l in self.lines[pn] if inner.contains(fitz.Rect(l.x0, l.y0, l.x1, l.y1))]
            items = []
            for d in drawings:
                dr = d['rect']
                if dr == r or not inner.intersects(dr) or not inner.contains(fitz.Rect(dr.x0, dr.y0, dr.x0, dr.y0)):
                    continue
                if _rule(d):
                    continue
                if d.get('fill') and min(d['fill']) > 0.98 and d.get('color') is None:
                    continue        # white masks behind printed scaffolds
                if min(dr.width, dr.height) < 2 and max(dr.width, dr.height) > 0.6 * r.height and dr.width < 2:
                    continue        # a rule dividing the box into two working areas
                items.append(dr)
            for img in page.get_image_info():
                ir = fitz.Rect(img['bbox'])
                # a picture laid behind printed text in the box is its background, not content
                if inner.intersects(ir) and not (ir.height < 40 and any(
                        ir.intersects(fitz.Rect(t.x0, t.y0, t.x1, t.y1)) for t in texts)):
                    items.append(ir)
            grid = n_grid >= 5
            # A ruled table holds text and no grid; only a grid or an empty frame is an answer area.
            if grid or (not texts and not items):
                boxes.append(Box(pn, r, grid, texts, items))
        figs = []
        for d in drawings:
            dr = d['rect']
            if _rule(d):
                continue
            if any(b.rect.contains(dr) or b.rect == dr for b in boxes):
                continue
            if dr.width < 1 and dr.height < 1:
                continue
            figs.append(dr)
        figs += [fitz.Rect(img['bbox']) for img in page.get_image_info()
                 if not any(b.rect.contains(fitz.Rect(img['bbox'])) for b in boxes)]
        return boxes, figs

    def _markers(self):
        out, q, letter = [], None, None
        for pn in self.content_pages:
            for l in self.lines[pn]:
                m = QUESTION.match(l.text)
                if m and l.x0 < 70:
                    q, letter = int(m.group(1)), None
                    out.append(Marker('Q', q, None, None, pn, l.y0, l))
                    continue
                if q is None:
                    continue
                m = MARK.match(l.text)
                if not m:
                    continue
                tok = m.group(1)
                if LETTER_X[0] <= l.x0 <= LETTER_X[1] and tok not in ROMANS:
                    letter = tok
                    out.append(Marker('L', q, letter, None, pn, l.y0, l))
                    rest = l.text[m.end():].strip()
                    m2 = MARK.match(rest)          # "(b) (i) ..." set on one row
                    if m2 and m2.group(1) in ROMANS:
                        out.append(Marker('R', q, letter, m2.group(1), pn, l.y0 + 0.01, l))
                elif ROMAN_X[0] <= l.x0 <= ROMAN_X[1] and tok in ROMANS and letter:
                    out.append(Marker('R', q, letter, tok, pn, l.y0, l))
        # a roman marker printed on its own row beside the letter's row counts once
        seen, uniq = set(), []
        for mk in out:
            k = (mk.kind,) + mk.key
            if k in seen:
                continue
            seen.add(k)
            uniq.append(mk)
        return uniq

    # ---------------------------------------------------------------- census
    def questions(self):
        return sorted({mk.q for mk in self.markers})

    def asks(self):
        """Leaf asks in print order: (q, letter|None, roman|None)."""
        out = []
        for q in self.questions():
            ms = [mk for mk in self.markers if mk.q == q]
            letters = [mk.letter for mk in ms if mk.kind == 'L']
            if not letters:
                out.append((q, None, None))
                continue
            for a in letters:
                romans = [mk.roman for mk in ms if mk.kind == 'R' and mk.letter == a]
                out += [(q, a, r) for r in romans] if romans else [(q, a, None)]
        return out

    def romans_of(self, q, letter):
        return [mk.roman for mk in self.markers if mk.kind == 'R' and mk.q == q and mk.letter == letter]

    def letters_of(self, q):
        return [mk.letter for mk in self.markers if mk.kind == 'L' and mk.q == q]

    # ---------------------------------------------------------------- geometry
    def page_bottom(self, pn):
        """The lowest printed thing of the question above the footer (a copyright notice is not)."""
        stop = min([l.y0 for l in self.lines[pn] if FURNITURE.match(l.text)] + [FOOTER_Y])
        ys = [l.y1 for l in self.lines[pn] if l.y1 < stop] + [b.rect.y1 for b in self.boxes.get(pn, []) if b.rect.y1 < stop] \
            + [f.y1 for f in self.figures.get(pn, []) if f.y1 < stop]
        return min(max(ys) + 2, stop - 2) if ys else stop - 2

    def span(self, start, end):
        """Vertical bands [(page, y0, y1)] from marker `start` up to `end` (a marker or None = question end)."""
        pages = [p for p in self.content_pages if p >= start.page and (end is None or p <= end.page)]
        # the last question ends at the extra-work pages: never run on to the back cover
        pages = [p for i, p in enumerate(pages) if p - start.page == i]
        out = []
        for p in pages:
            y0 = start.y - 2 if p == start.page else 40
            y1 = end.y - 3 if (end is not None and p == end.page) else self.page_bottom(p)
            if y1 > y0 + 1:
                out.append((p, y0, y1))
        return out

    def next_marker(self, mk, kinds=('Q', 'L', 'R')):
        i = self.markers.index(mk)
        for nxt in self.markers[i + 1:]:
            if nxt.kind in kinds:
                return nxt
        return None

    def question_end(self, q):
        """The next question's header marker, or None (last question: to the end of its last page)."""
        for mk in self.markers:
            if mk.kind == 'Q' and mk.q > q:
                return mk
        return None

    def marker(self, kind, q, letter=None, roman=None):
        for mk in self.markers:
            if mk.kind == kind and mk.key == (q, letter, roman):
                return mk
        raise KeyError((kind, q, letter, roman))

    def last_question_pages(self, q):
        start = self.marker('Q', q)
        return [p for p in self.content_pages if p >= start.page]


def census_report(year, lv):
    P = Paper(year, lv)
    asks = P.asks()
    per_q = {}
    for q, a, r in asks:
        per_q[q] = per_q.get(q, 0) + 1
    return P, asks, per_q


if __name__ == '__main__':
    year, lv = int(sys.argv[1]), sys.argv[2]
    P, asks, per_q = census_report(year, lv)
    print(f'{year} {lv.upper()}: {len(asks)} asks over {len(per_q)} questions;',
          ' '.join(f'Q{q}:{n}' for q, n in sorted(per_q.items())))
    for q in P.questions():
        mk = P.marker('Q', q)
        print(f'  Q{q} p{mk.page}', ' '.join(
            f'{a or ""}{("." + r) if r else ""}' for qq, a, r in asks if qq == q))
