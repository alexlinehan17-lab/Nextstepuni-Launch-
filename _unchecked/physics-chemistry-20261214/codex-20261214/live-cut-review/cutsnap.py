"""Ink map of a paper page; snap a piece's top and bottom into white space; check a proposals file.

python3 snap.py <card id> <page> x0 y0 x1 y1      snap the piece's top/bottom edges into the nearest white band
                                                  (prints the snapped region and any ink its side edges cut)
python3 snap.py --check proposals/YEAR-LEVEL.json check every proposed cut: bounds, ink under an edge, holes
                                                  (inside the piece, each under 25% of it), duplicate pieces
(Recreated 14 Dec 2026: the 12 Dec copy was lost with the scratch folder. Fractions are of the page, 0-1.)
"""
import json, os, sys
ROOT = '/Users/alexlinehan/nsu-design-work/physics-chemistry'
sys.path.insert(0, os.path.join(ROOT, 'scripts/markbank/pictures'))
S = os.path.dirname(os.path.abspath(__file__))
import fitz
from layout import corpus_path

_cards = None


def cards():
    global _cards
    if _cards is None:
        _cards = {c['id']: c for x in json.load(open(os.path.join(S, 'authored.json')))
                  if x['subjectId'] == 'physics-and-chemistry' for c in x['cards']}
    return _cards


def card_path(cid, source=0):
    c = cards()[cid]
    srcs = [c.get('sourceMaterial')] + list(c.get('additionalSourceMaterials') or [])
    s = (srcs[source] if 0 <= source < len(srcs) else None) or {}
    p = corpus_path(s.get('sourceYear') or c['year'], s.get('sourceFileid') or c['paperFileid'],
                    'Deferred' in c.get('questionRef', ''))
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


class Ink:
    """Summed-area table of the page's dark pixels (rendered at 2x)."""

    def __init__(self, path, page):
        pg = fitz.open(path)[page - 1]
        pix = pg.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY, alpha=False)
        w, h, data = pix.width, pix.height, pix.samples
        self.shape = (h, w)
        sat = [[0] * (w + 1)]
        for y in range(h):
            row, prev, acc = [0] * (w + 1), sat[-1], 0
            base = y * pix.stride
            for x in range(w):
                acc += data[base + x] < 185
                row[x + 1] = prev[x + 1] + acc
            sat.append(row)
        self.sat = sat

    def count(self, x0, y0, x1, y1):
        h, w = self.shape
        x0, x1 = max(0, min(w, x0)), max(0, min(w, x1)); y0, y1 = max(0, min(h, y0)), max(0, min(h, y1))
        if x1 <= x0 or y1 <= y0: return 0
        s = self.sat
        return s[y1][x1] - s[y0][x1] - s[y1][x0] + s[y0][x0]

    def any(self, x0, y0, x1, y1):
        return self.count(x0, y0, x1, y1) > 0


_ink = {}


def ink(path, page):
    k = (path, page)
    if k not in _ink: _ink[k] = Ink(path, page)
    return _ink[k]


def row_white(A, y, x0, x1):
    return not A.any(x0, y, x1, y + 1)


def snap_y(A, yf, x0f, x1f, reach=0.02):
    """The nearest all-white row to yf (within reach), moved to the middle of its white band."""
    h, w = A.shape
    x0, x1 = int(x0f * w), int(x1f * w)
    y = int(round(yf * h)); best = None
    for d in range(int(reach * h) + 1):
        for yy in (y - d, y + d):
            if 0 <= yy < h and row_white(A, yy, x0, x1):
                best = yy; break
        if best is not None: break
    if best is None: return None
    a = b = best
    while a > 0 and row_white(A, a - 1, x0, x1) and best - a < 0.004 * h: a -= 1
    while b < h - 1 and row_white(A, b + 1, x0, x1) and b - best < 0.004 * h: b += 1
    return round(((a + b) / 2) / h, 4)


def edge_ink(A, r, holes=()):
    """Which edges of the piece run through ink: a list of 'top', 'bottom', 'left', 'right'."""
    h, w = A.shape
    x0, y0, x1, y1 = int(r[0] * w), int(r[1] * h), int(r[2] * w), int(r[3] * h)
    out = []
    def row(y):
        n = A.count(x0, y, x1, y + 1)
        for hh in holes:
            hx0, hy0, hx1, hy1 = int(hh[0] * w), int(hh[1] * h), int(hh[2] * w), int(hh[3] * h)
            if hy0 <= y < hy1: n -= A.count(max(x0, hx0), y, min(x1, hx1), y + 1)
        return n
    if row(y0) > 0: out.append('top')
    if row(max(y0, y1 - 1)) > 0: out.append('bottom')
    def col(x):
        n = A.count(x, y0, x + 1, y1)
        for hh in holes:
            hx0, hy0, hx1, hy1 = int(hh[0] * w), int(hh[1] * h), int(hh[2] * w), int(hh[3] * h)
            if hx0 <= x < hx1: n -= A.count(x, max(y0, hy0), x + 1, min(y1, hy1))
        return n
    if col(x0) > 0: out.append('left')
    if col(max(x0, x1 - 1)) > 0: out.append('right')
    return out


def check(path_json):
    props = json.load(open(path_json if os.path.isabs(path_json) else os.path.join(S, path_json)))
    bad = 0
    for cid, v in sorted(props.items()):
        if cid.startswith('_'): continue
        msgs = []
        if cid not in cards(): msgs.append('no such card')
        regs = v.get('regions') or []
        if not regs: msgs.append('no regions')
        if not (v.get('why') or '').strip(): msgs.append('no why')
        seen = set()
        for k, r in enumerate(regs, 1):
            page, x0, y0, x1, y1 = r[:5]; holes = r[5] if len(r) > 5 else []
            if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1): msgs.append(f'piece {k}: out of bounds {r[1:5]}'); continue
            if (x1 - x0) < 0.05 or (y1 - y0) < 0.008: msgs.append(f'piece {k}: tiny')
            key = (page, round(x0, 3), round(y0, 3), round(x1, 3), round(y1, 3))
            if key in seen: msgs.append(f'piece {k}: duplicate')
            seen.add(key)
            if cid in cards():
                try:
                    A = ink(card_path(cid, v.get('source', 0)), page)
                except Exception as e:
                    msgs.append(f'piece {k}: page {page} unreadable ({e})'); continue
                e = edge_ink(A, (x0, y0, x1, y1), holes)
                if e: msgs.append(f'piece {k} (p{page}): ink under the {"/".join(e)} edge')
                if not A.any(int(x0 * A.shape[1]), int(y0 * A.shape[0]), int(x1 * A.shape[1]), int(y1 * A.shape[0])):
                    msgs.append(f'piece {k}: empty (no ink)')
            area = (x1 - x0) * (y1 - y0)
            for hh in holes:
                if not (x0 <= hh[0] < hh[2] <= x1 and y0 <= hh[1] < hh[3] <= y1): msgs.append(f'piece {k}: hole outside the piece')
                if (hh[2] - hh[0]) * (hh[3] - hh[1]) >= 0.25 * area: msgs.append(f'piece {k}: hole is 25%+ of the piece')
        if msgs:
            bad += 1
            print(cid, '; '.join(msgs))
    print(f'{len([k for k in props if not k.startswith("_")])} cards checked, {bad} with faults')
    return bad


if __name__ == '__main__':
    if sys.argv[1] == '--check':
        check(sys.argv[2])
    else:
        cid, page = sys.argv[1], int(sys.argv[2]); x0, y0, x1, y1 = map(float, sys.argv[3:7])
        A = ink(card_path(cid), page)
        t, b = snap_y(A, y0, x0, x1), snap_y(A, y1, x0, x1)
        print('snapped: [%d, %s, %s, %s, %s]' % (page, x0, t, x1, b), '(top or bottom None = no white row within 0.02: move it yourself)')
        if t is not None and b is not None:
            print('edges through ink:', edge_ink(A, (x0, t, x1, b)) or 'none')
