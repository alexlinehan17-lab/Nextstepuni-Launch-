"""Read a Junior Cycle Mathematics marking scheme into its marked units.

    python3 scripts/markbank/authoring/jc_mathematics/jcm_scheme.py 2026 hl     (from the repository root)

From page 7 the JC scheme is one ruled table per question:

    | Q1  | Model Solution – 10 marks | Marking Notes              |
    | (a) | <worked solution>         | Scale 5C (0, 2, 3, 5)      |
    |     |                           | Low Partial Credit: ...    |
    | (b) | (i) ... (ii) ...          | 10D (0, 3, 5, 7, 10)       |

A ROW is a marked unit: one scale over the part(s) named in its left cell. The rows are
read from the table's own rules (get_drawings), never from text spacing, and the left
cell names the parts: "(a)", "(i),(ii)", "(b)(i)(ii)", "(c)(d)", "(b),(c)", "(a)(iii)".
A letter on its own covers every roman the PAPER prints under it.

Traps already met in 2026 (keep them working):
  * the scale line is printed with or without the word "Scale", and "5C(0, 2, 3, 5)"
    with no space (HL p7, p10, p24);
  * a band header is printed with or without its colon ("Low Partial Credit", HL p20);
  * "Full Credit -1", "Full Credit (−1)", "Full Credit – 1" are one thing: a deduction,
    not a rung;
  * the "Model Solution – N marks" header disagrees with the sum of the row scales in
    four questions at each level (see the sitting notes): the rows are what is marked.
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import mathtext as M  # noqa: E402
import cambria  # noqa: E402
from jcm_paper import scheme_path, ROMANS  # noqa: E402

SCALE = re.compile(r'^(?:Scale\s*)?(\d+)\s*([A-E])\s*\(([\d,\s]+)\)\s*$')
HEADER = re.compile(r'^Q(\d+)\b')
MODEL_HEAD = re.compile(r'Model Solution\s*[–-]\s*(\d+)\s*marks', re.I)
TOKEN = re.compile(r'\(([a-h]|i{1,3}|iv|vi{0,3})\)')
BAND = re.compile(r'^(Low Partial Credit|Mid Partial Credit|High Partial Credit|Partial Credit|No Credit|Zero Credit)\s*:?\s*$')
DEDUCT = re.compile(r'^Full Credit\s*\(?\s*[-–−]\s*1\s*\)?\s*:?\s*$')
STEP = re.compile(r'^Step\s+(\d+)\.\s*(.*)$')
BULLET = '•'


@dataclass
class Unit:
    q: int
    label: str                       # the left cell as printed
    tokens: list                     # [(letter, [romans])] read from the label
    code: str = ''                   # '10D'
    ladder: list = field(default_factory=list)
    pages: list = field(default_factory=list)          # scheme pages the row sits on
    regions: list = field(default_factory=list)        # [(page, fitz.Rect)] the row's cells
    notes: list = field(default_factory=list)          # [(band, text)] marking notes in order
    scale_line: str = ''
    model_marks: int | None = None   # the "Model Solution – N marks" header of its table
    solution: list = field(default_factory=list)       # [text] the row's model-solution cell, read in order

    @property
    def marks(self):
        return int(self.code[:-1]) if self.code else 0


def _rules(page):
    """The table's horizontal rules (only those reaching its right border) and its vertical rules.

    A drawn grid inside a model solution (HL 2026 p22) has long horizontal lines too; they stop
    short of the table's right edge, so they never split a row."""
    hs, vs = [], []
    for d in page.get_drawings():
        for it in d['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 0.6 and abs(a.x - b.x) > 150:
                    hs.append((round((a.y + b.y) / 2, 1), max(a.x, b.x)))
                if abs(a.x - b.x) < 0.6 and abs(a.y - b.y) > 15:
                    vs.append(round((a.x + b.x) / 2))
            elif it[0] == 're':
                r = it[1]
                if r.height < 2 and r.width > 150:
                    hs.append((round(r.y0, 1), r.x1))
                if r.width < 2 and r.height > 15:
                    vs.append(round(r.x0))
    vs = sorted(set(vs))
    right = max(vs) if vs else 550
    ys = sorted({y for y, x1 in hs if x1 >= right - 5})
    merged = []
    for y in ys:
        if not merged or y - merged[-1] > 2:
            merged.append(y)
    return merged, vs


_GLYPHS = cambria.load()


def _lines(page, cuts=()):
    """Text lines, each split at the table's column rules so a cell never borrows its neighbour's text."""
    out = []
    lines, _ = cambria.repaired_lines(page, _GLYPHS)
    for l in lines:
        if True:
            groups = {}
            for s in l['spans']:
                col = sum(1 for c in cuts if s['bbox'][0] >= c - 1)
                groups.setdefault(col, []).append(s)
            for col, spans in groups.items():
                x0 = min(s['bbox'][0] for s in spans); y0 = min(s['bbox'][1] for s in spans)
                x1 = max(s['bbox'][2] for s in spans); y1 = max(s['bbox'][3] for s in spans)
                t = M.line_text({'spans': spans, 'bbox': (x0, y0, x1, y1)}).strip()
                if t:
                    out.append(((x0, y0, x1, y1), t))
    out.sort(key=lambda bt: (round(bt[0][1]), bt[0][0]))
    return out


def parse_label(label):
    """'(b)(i)(ii)' -> [('b', ['i', 'ii'])]; '(c)(d)' -> [('c', []), ('d', [])]."""
    out = []
    # A printed range, '(a)(ii)-(iv)' (OL 2025 p21, the dash ending the first line), names every roman between.
    label = re.sub(r'\((%s)\)\s*[-\u2013]\s*\((%s)\)' % ('|'.join(ROMANS), '|'.join(ROMANS)),
                   lambda m: ''.join(f'({r})' for r in ROMANS[ROMANS.index(m.group(1)):ROMANS.index(m.group(2)) + 1]), label)
    for tok in TOKEN.findall(label):
        if tok in ROMANS and out:
            out[-1][1].append(tok)
        elif tok in ROMANS:
            out.append((None, [tok]))          # a roman carried from the row above
        else:
            out.append((tok, []))
    return out


def _notes(lines, bars=()):
    """Marking-notes lines (after the scale) -> [(band, text, clean)]: one item per bullet / note / step.

    `clean` is False when a line of the item crosses a stacked fraction (a short drawn bar):
    the text layer flattens "1/2 bh" to "1 ... 2 bh", so such an item is shown only in the
    scheme crop, never quoted as text."""
    items, band, cur = [], 'Note', None
    for (x0, y0, x1, y1), t in lines:
        crossed = any(bx0 < x1 and bx1 > x0 and y0 - 4 < by < y1 + 4 for bx0, bx1, by in bars)
        if BAND.match(t):
            band, cur = BAND.match(t).group(1), None
            continue
        if DEDUCT.match(t):
            band, cur = 'Full Credit −1', None
            continue
        if t.startswith(BULLET):
            body = t[1:].strip()
            cur = [band, body, crossed]
            items.append(cur)
            continue
        m = STEP.match(t)
        if m:
            cur = ['Step', t, crossed]
            items.append(cur)
            continue
        opens = re.match(r'^(Note|Accept|Allow|Award|Consider|Apply|Ignore|Penalise|Do not|If |Where)\b', t)
        if cur is None or (band == 'Note' and opens and cur[0] in ('Note', 'Step')) or (opens and cur[0] == 'Step'):
            cur = ['Note' if band == 'Note' else band, t, crossed]
            items.append(cur)
            continue
        cur[1] = (cur[1] + ' ' + t).strip()
        cur[2] = cur[2] or crossed
    out = []
    for b, t, crossed in items:
        t = re.sub(r'\s+', ' ', t).strip()
        if t:
            out.append((b, t, not crossed and not M.unreadable(t) and '^' not in t and '_(' not in t))
    return out


def _bars(page):
    out = []
    for d in page.get_drawings():
        for it in d['items']:
            if it[0] == 'l' and abs(it[1].y - it[2].y) < 0.6 and 3 < abs(it[1].x - it[2].x) < 140:
                out.append((min(it[1].x, it[2].x), max(it[1].x, it[2].x), it[1].y))
            elif it[0] == 're' and it[1].height < 2.5 and 3 < it[1].width < 140:
                out.append((it[1].x0, it[1].x1, it[1].y0))
    return out


class Scheme:
    def __init__(self, year, lv, first_page=None, lang='EV'):
        self.year, self.lv = year, lv
        self.path = scheme_path(year, lv, lang)
        self.doc = fitz.open(self.path)
        # The scale table and the first model solution move between years (2026: p6 and p7; 2025: p3 and p6).
        self.table_page = next((i + 1 for i, p in enumerate(self.doc) if 'Scale label' in p.get_text()), 6)
        if first_page is None:
            first_page = next((i + 1 for i, p in enumerate(self.doc)
                               if 'Model Solutions & Marking Notes' in p.get_text()), 7)
        self.units = []
        self.problems = []
        # A part cell that names fewer parts than its row prices (2024 OL p22 prints "(a)" over (a), (b), (c)):
        # sittings.py 'scheme_labels' [(page, q, printed, read as, why)], each also recorded as a misprint.
        from sittings import SITTINGS
        self.labels = {(p, q, printed): read for p, q, printed, read, _ in
                       SITTINGS.get((year, lv), {}).get('scheme_labels', [])}
        self._read(first_page)

    def _read(self, first_page):
        q, model_marks = None, None
        for i in range(first_page - 1, len(self.doc)):
            page, pn = self.doc[i], i + 1
            hs, vs = _rules(page)
            lines = _lines(page, [x for x in vs if 40 < x < 585])
            bars_all = _bars(page)
            fix, _ = cambria.fix_table(page, _GLYPHS)
            notes_x = max((x for x in vs if 40 < x < 585), default=300)
            fracs = []
            if any(b[0] > 300 for b in bars_all):
                heads = [bb for bb, t in lines if t == 'Marking Notes']
                cut = heads[0][0] - 3 if heads else 300
                fracs = [f for f in M.fractions(page, cut=cut, fix=fix) if f[0] >= cut - 2]
            bars_ok = []
            # One table per question header. A page can hold two (2024 OL p11: Q5 and Q6), and a page with
            # none continues the question above (2024 OL pp7, 10, 15, 19 print no header row).
            qheads = sorted(((bb, t) for bb, t in lines if HEADER.match(t) and bb[0] < 80), key=lambda h: h[0][1])
            if not qheads and (q is None or len(hs) < 2):
                continue
            # the table: x from its left rule to its right rule; columns at the interior rules
            xs = [x for x in vs if 40 < x < 585]
            left, right = min(xs), max(xs)
            # the column rules run the full height of a row; a grid drawn in a solution does not
            inner = sorted(x for x in xs if left + 5 < x < right - 5)
            c1 = inner[0]                         # end of the part cell
            notes_head = next((bb for bb, t in lines if t == 'Marking Notes'), None)
            c2 = max(x for x in inner if notes_head is None or x <= notes_head[0] + 1)
            if fracs and notes_head is None:
                fracs = [f for f in M.fractions(page, cut=c2 + 2, fix=fix) if f[0] >= c2]
            # segments: (question, rules); a header's table starts at the last rule at or above its text (the
            # header row is 21pt tall in 2024 OL, its top rule 6pt above the text), and its first interval is
            # the header row. Rules above the first header continue the question before.
            segments = []
            if qheads:
                tops = [max((y for y in hs if y <= h[0][1] + 1), default=h[0][1] - 4) for h in qheads]
                before = [y for y in hs if y <= tops[0] - 1]
                if q is not None and len(before) >= 2:
                    segments.append((q, model_marks, before))
                for k, h in enumerate(qheads):
                    hq = int(HEADER.match(h[1]).group(1))
                    lo, hi = tops[k], tops[k + 1] if k + 1 < len(qheads) else 1e9
                    mm = next((MODEL_HEAD.search(t) for bb, t in lines
                               if MODEL_HEAD.search(t) and lo - 1 <= bb[1] < hi), None)
                    segments.append((hq, int(mm.group(1)) if mm else model_marks,
                                     [y for y in hs if lo - 0.5 <= y < hi - 0.5][1:]))
            else:
                segments.append((q, model_marks, hs))
            for q, model_marks, rows in segments:
                self._rows(page, pn, q, model_marks, rows, lines, left, right, c1, c2, fracs, bars_all, bars_ok)

    def _rows(self, page, pn, q, model_marks, rows, lines, left, right, c1, c2, fracs, bars_all, bars_ok):
        if True:
            for r0, r1 in zip(rows, rows[1:]):
                cell = lambda x_lo, x_hi: [(bb, t) for bb, t in lines
                                           if x_lo - 1 <= bb[0] < x_hi - 1 and r0 - 1 <= bb[1] < r1 - 1]
                # The label is read character by character inside the part cell: a run like
                # "(c)(d) (c)" is ONE span crossing the rule (HL 2026 p25).
                if not cell(left, right + 2):
                    continue                      # an empty band (2024 OL p8: the header row's second rule)
                raw = page.get_text('text', clip=fitz.Rect(left, r0, c1, r1))
                # "&" joins labels: "(b) (i)(ii) &(iii)", "(a) (i)(ii) & (b)" (2024 OL pp8, 9)
                label = ' '.join(m.group(1).strip() for m in
                                 (re.match(r'^\s*&?\s*((?:\([a-z]+\)\s*[,\-–&]?\s*)+)', ln) for ln in raw.split('\n')) if m)
                label = label.replace('&', ' ').strip()
                if not label and any(u.q == q for u in self.units):
                    # a continuation page with an empty part cell prints the label at the head of the solution
                    # ("(c)", 2024 OL p7)
                    sol = cell(c1, c2)
                    m = re.match(r'^\s*((?:\([a-z]+\)\s*)+)', sol[0][1]) if sol else None
                    label = m.group(1).strip() if m else ''
                label = self.labels.get((pn, q, label), label)
                notes = cell(c2, right)
                # A stacked fraction in the notes ("lets 1/2 bh equal 4h", HL 2026 p22) is read back into its
                # row by mathtext.fractions; the row replaces the flattened lines and is quoted like any other.
                for fx0, top, bottom, ftext in fracs:
                    if not (r0 - 1 <= top < r1 - 1):
                        continue
                    hit = [bt for bt in notes if top - 1 <= (bt[0][1] + bt[0][3]) / 2 <= bottom + 1 and bt[0][0] >= fx0 - 2]
                    if hit:
                        notes = [bt for bt in notes if bt not in hit]
                        notes.append(((fx0, top, max(bt[0][2] for bt in hit), bottom), ftext.strip()))
                        bars_ok.extend((top, bottom) for _ in [0])
                notes.sort(key=lambda bt: (round(bt[0][1]), bt[0][0]))
                scale_at = next((k for k, (bb, t) in enumerate(notes) if SCALE.match(t)), None)
                region = (pn, fitz.Rect(left, r0, right, r1))
                if scale_at is None:
                    # a row that prices nothing continues the unit above (a solution run onto the next page)
                    if self.units and self.units[-1].q == q:
                        u = self.units[-1]
                        u.regions.append(region)
                        u.pages = sorted(set(u.pages + [pn]))
                        u.notes += _notes(notes, [b for b in bars_all if not any(t - 1 <= b[2] <= bt + 1 for t, bt in bars_ok)])
                    else:
                        self.problems.append(f'p{pn} Q{q}: a row with no scale and no unit above ({label!r})')
                    continue
                more = [t for bb, t in notes[scale_at + 1:] if SCALE.match(t)]
                if more:
                    self.problems.append(f'p{pn} Q{q} {label}: a second scale in one row {more}')
                m = SCALE.match(notes[scale_at][1])
                tokens = parse_label(label)
                if tokens and tokens[0][0] is None:
                    prev = next((u for u in reversed(self.units) if u.q == q and u.tokens), None)
                    if prev is None:
                        self.problems.append(f'p{pn} Q{q}: roman {label!r} with no letter above')
                    else:
                        tokens[0] = (prev.tokens[-1][0], tokens[0][1])
                u = Unit(q=q, label=label, tokens=tokens, code=m.group(1) + m.group(2),
                         ladder=[int(v) for v in re.findall(r'\d+', m.group(3))],
                         pages=[pn], regions=[region], scale_line=notes[scale_at][1],
                         model_marks=model_marks)
                u.solution = [t for bb, t in sorted(cell(c1, c2), key=lambda bt: (round(bt[0][1]), bt[0][0]))]
                u.notes = _notes(notes[:scale_at] + notes[scale_at + 1:], [b for b in bars_all if not any(t - 1 <= b[2] <= bt + 1 for t, bt in bars_ok)])
                self.units.append(u)

    def scale_table(self, page=None):
        """The scale table as printed (2026 p6, 2025 p3): {'5C': [0, 2, 3, 5], ...}."""
        text = self.doc[(page or self.table_page) - 1].get_text()
        i = text.find('Scale label')
        seg = text[i:text.find('general descriptor', i)]
        cells = [c.strip() for c in seg.split('\n')]
        labels = [c for c in cells[1:6] if re.fullmatch(r'[A-E]', c)]
        out = {}
        for size in (5, 10, 15, 20):
            k = next((j for j, c in enumerate(cells) if c == f'{size}-mark scale'), None)
            if k is None:
                continue
            vals = cells[k + 1:k + 1 + len(labels)]
            for lab, v in zip(labels, vals):
                nums = [int(n) for n in re.findall(r'\d+', v)]
                if nums:
                    out[f'{size}{lab}'] = nums
        return out

    def parts_of(self, unit, paper):
        """The leaf asks a unit covers, resolved against the paper's census."""
        if not unit.tokens:
            letters = paper.letters_of(unit.q)
            if letters:
                return [(unit.q, a, r) for a in letters for r in (paper.romans_of(unit.q, a) or [None])]
            return [(unit.q, None, None)]
        out = []
        for a, romans in unit.tokens:
            if romans:
                out += [(unit.q, a, r) for r in romans]
            else:
                out += [(unit.q, a, r) for r in (paper.romans_of(unit.q, a) or [None])]
        return out


if __name__ == '__main__':
    from jcm_paper import Paper
    year, lv = int(sys.argv[1]), sys.argv[2]
    S, P = Scheme(year, lv), Paper(year, lv)
    table = S.scale_table()
    print(f'scale table p{S.table_page}:', table)
    covered = []
    for u in S.units:
        parts = S.parts_of(u, P)
        covered += parts
        flag = '' if table.get(u.code) == u.ladder else f'  <- table p{S.table_page} prints {table.get(u.code)}'
        print(f'Q{u.q:<2} {u.label:<14} {u.code:<4} {u.ladder} p{u.pages} notes={len(u.notes)}'
              f' -> {",".join((a or "") + ("." + r if r else "") for _, a, r in parts)}{flag}')
    asks = P.asks()
    print('units', len(S.units), 'parts covered', len(covered), 'of', len(asks),
          '| missing', [a for a in asks if a not in covered], '| extra', [c for c in covered if c not in asks],
          '| twice', sorted({c for c in covered if covered.count(c) > 1}))
    for p in S.problems:
        print('PROBLEM', p)
