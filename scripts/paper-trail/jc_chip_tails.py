#!/usr/bin/env python3
"""Find, and with --write remove, the empty tail of Junior Cycle answer chips.

A chip that runs to where the next question starts often ends with a strip from the top of the next page that
holds nothing, or only the next section's heading ("Section B", "Roinn B"). The student sees an almost empty extra
page. Only the chip's LAST region is ever changed:

  EMPTY      the last region holds no words, no picture and no drawing beyond one table border line or box edge
             (one horizontal line and at most two vertical stubs): it is dropped (only when it is not the only region).
  HEAD       the same, but the region shows the page's running head (a page number, "Marking Scheme ...").
  SECT-DROP  the last region holds nothing above the next section's heading but the page's running head: dropped.
  SECT-CUT   the heading shares the region with the answer: the region ends just above the heading.

A section heading with a picture or a drawn shape below it, or one that is not followed only by short lines, is
reported as HOLD and left alone. Without --write the script is the check: it prints every chip it would change and
exits 1 if there is one.

  CUT        a region's top or bottom edge (not the page edge) runs through the middle half of a line of text, so the
             student sees half a heading, a "Q8 | Marks" row or a circled mark. Never written: it is reported, and
             the script exits 1, until the edge is moved by hand to the white space above or below that line.
  NOANS      a region shows a page that answers no question: the "Marcanna Breise as ucht freagairt trí Ghaeilge"
             page of bonus marks for answering in Irish, or the "Appendix 1 / Aguisín 1" page of reasonable
             accommodations. Never written: reported, exit 1, until the region is dropped or ends above the heading.
  IMGCUT     a region's top or bottom edge runs through the ink of a picture (a photo printed with the next question
             shows as a sliver at the foot of one chip and cut at the top of the next). Measured on the picture's
             drawn pixels, not its box, which can carry blank margins. Never written: reported, exit 1.
  FRAMECUT   the same for a drawn frame or box: the edge runs just inside its top or bottom border (within 0.012 of
             the page), so the border shows on one chip and the box is open on the next. Reported, exit 1.

  python3 jc_chip_tails.py [--write] [--public] <answers/<year>/<file>.json> ...
  --public   also write the same bytes to public/paper-answers/<year>/<file>, only where that copy exists.
"""
import json, os, re, sys
from collections import Counter

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
CORPUS = os.path.join(REPO, 'paper-trail-corpus')
PUBLIC = os.path.join(REPO, 'public', 'paper-answers')

SECT = re.compile(r'^(?:(?:Section|SECTION|Roinn|ROINN|Cuid|CUID)\s+(?:[A-F1-4]|One|Two|Three)\b'
                  r'|(?:Section\s+[A-F]\s+)?The Assessment Task).{0,60}$')
QHEAD = re.compile(r'^(?:Question|QUESTION|Ceist|CEIST|Q\.?|C\.?)\s*\d{1,2}\b')
NOANS = re.compile(r'^(?:Marcanna Breise as ucht freagairt|(?:Appendix|Aguis[íi]n) 1\b)', re.I)
HEADER = re.compile(r'^(?:\[?\d{1,3}\]?|.{0,60}(?:Marking Scheme|MARKING SCHEME|Sc[ée]im Mharc[áa]la|Junior Cycle|Sraith(?:e)? S[óo]isear|'
                    r'Sraith Sh[óo]isearach|Page \d|Leathanach \d).{0,40})$')
THIN = 2.5        # points: a drawn item no wider (or taller) than this inside the region is a line
TOL = 0.5         # points of overlap that count as touching the region
EDGE = 3.0        # points: a drawn item no further inside the region than this only touches its edge
NEXT = 0.03       # page heights: a drawn item starting this close to the region's end and running on belongs to what follows


def norm(t):
    return ' '.join(t.replace('\xa0', ' ').split())


class Scheme:
    def __init__(self, path):
        self.doc = fitz.open(path)
        self._lines, self._draw, self._img, self._pix = {}, {}, {}, {}
        cnt = Counter()
        for p in range(1, len(self.doc) + 1):
            for y0, y1, x0, x1, t in self.lines(p):
                if y1 < 0.09 or y0 > 0.92:
                    cnt[re.sub(r'\d+', '#', t)] += 1
        self.running = {k for k, v in cnt.items() if v >= 3}

    def is_running(self, t):
        return re.sub(r'\d+', '#', t) in self.running or re.fullmatch(r'\[?\d{1,3}\]?', t) is not None

    def is_head(self, l):
        """A line of the page's running head or foot: near the top or bottom edge, repeated on the pages or worded as one."""
        y0, y1, t = l[0], l[1], l[4]
        if QHEAD.match(t) or SECT.match(t) or not (y1 < 0.11 or y0 > 0.9):
            return False
        return self.is_running(t) or HEADER.match(t) is not None

    def lines(self, p):
        if p not in self._lines:
            pg = self.doc[p - 1]; H, W = pg.rect.height, pg.rect.width; out = []
            for b in pg.get_text('dict')['blocks']:
                for l in b.get('lines', []):
                    t = norm(''.join(s['text'] for s in l['spans']))
                    if t:
                        x0, y0, x1, y1 = l['bbox']
                        out.append((y0 / H, y1 / H, x0 / W, x1 / W, t))
            self._lines[p] = sorted(out)
        return self._lines[p]

    def images(self, p):
        if p not in self._img:
            pg = self.doc[p - 1]
            self._img[p] = [fitz.Rect(i['bbox']) for i in pg.get_image_info()]
        return self._img[p]

    def ink(self, p, rect):
        """First and last rows (page fractions) with ink inside rect, from a 100 dpi grey render; None if blank."""
        if p not in self._pix:
            self._pix[p] = self.doc[p - 1].get_pixmap(dpi=100, colorspace=fitz.csGRAY)
        pix = self._pix[p]; W, H = pix.width, pix.height; R = self.doc[p - 1].rect
        x0, x1 = max(0, int(rect.x0 / R.width * W)), min(W, int(rect.x1 / R.width * W))
        rows = [r for r in range(max(0, int(rect.y0 / R.height * H)), min(H, int(rect.y1 / R.height * H)))
                if x1 > x0 and min(pix.samples[r * W + x0:r * W + x1]) < 200]
        return (rows[0] / H, rows[-1] / H) if rows else None

    def drawn(self, p):
        """Every drawn item on the page as (rect, filled-not-white). Rectangles that are only stroked become 4 edges."""
        if p not in self._draw:
            pg = self.doc[p - 1]; out = []
            for d in pg.get_drawings():
                fill = d.get('fill'); col = d.get('color')
                stroked = col is not None and d.get('type') in ('s', 'fs') and tuple(round(c, 2) for c in col[:3]) != (1.0, 1.0, 1.0)
                solid = fill is not None and tuple(round(c, 2) for c in fill[:3]) != (1.0, 1.0, 1.0)
                if not solid and not stroked:
                    continue
                for it in d['items']:
                    kind = it[0]
                    if kind == 'l':
                        a, b = it[1], it[2]; out.append((fitz.Rect(min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y)), False))
                    elif kind in ('re', 'qu'):
                        r = it[1] if kind == 're' else it[1].rect
                        if solid:
                            out.append((fitz.Rect(r), True))
                        else:
                            out += [(fitz.Rect(r.x0, r.y0, r.x1, r.y0), False), (fitz.Rect(r.x0, r.y1, r.x1, r.y1), False),
                                    (fitz.Rect(r.x0, r.y0, r.x0, r.y1), False), (fitz.Rect(r.x1, r.y0, r.x1, r.y1), False)]
                    elif kind == 'c':
                        pts = it[1:5]; xs = [q.x for q in pts]; ys = [q.y for q in pts]
                        out.append((fitz.Rect(min(xs), min(ys), max(xs), max(ys)), True))
            self._draw[p] = out
        return self._draw[p]

    def box(self, p, r):
        pg = self.doc[p - 1]; H, W = pg.rect.height, pg.rect.width
        return fitz.Rect(r[0] * W, r[1] * H, r[2] * W, r[3] * H)

    def content(self, p, r, frame=None):
        """(text lines, pictures, horizontal lines, vertical lines, other drawn shapes, shapes of what follows) inside
        region r of page p. A drawn item that only touches the region's top or bottom edge (EDGE points) is the
        neighbour's border and is not counted; lines are counted by position, so a table edge drawn cell by cell is
        one line. An item that starts within NEXT of the region's end and runs on below it belongs to what follows."""
        pg = self.doc[p - 1]; H = pg.rect.height; bx = self.box(p, r)
        txt = [l for l in self.lines(p) if r[1] - 0.002 <= (l[0] + l[1]) / 2 <= r[3] + 0.002 and l[3] > r[0] and l[2] < r[2]]
        pics = [i for i in self.images(p) if min(i.y1, bx.y1) - max(i.y0, bx.y0) > TOL and min(i.x1, bx.x1) - max(i.x0, bx.x0) > TOL]
        h = set(); v = set(); other = 0; nxt = 0
        for rect, solid in self.drawn(p):
            c = fitz.Rect(max(rect.x0, bx.x0), max(rect.y0, bx.y0), min(rect.x1, bx.x1), min(rect.y1, bx.y1))
            if c.x1 - c.x0 < -TOL or c.y1 - c.y0 < -TOL:
                continue                                        # outside the region
            if c.y1 <= bx.y0 + EDGE or c.y0 >= bx.y1 - EDGE:
                continue                                        # only touches the top or bottom edge
            if frame and rect.y0 <= frame[1] * H and rect.y1 >= frame[0] * H:
                continue                                        # the heading's own box or rule
            w, ht = max(0, c.x1 - c.x0), max(0, c.y1 - c.y0)
            if rect.y0 >= bx.y1 - NEXT * H:
                nxt += 1; continue                              # the top of what follows (a shape or table edge)
            if ht <= THIN and w > THIN:
                h.add(round(c.y0 / 2))
            elif w <= THIN and ht > THIN:
                v.add(round(c.x0 / 2))
            elif w <= THIN and ht <= THIN:
                continue
            else:
                other += 1
        return txt, pics, len(h), len(v), other, nxt


def plan_chip(S, q, follow=None):
    """follow: the next chip's first region, when there is a next chip."""
    """None, or (kind, new region list, note)."""
    reg = q.get('region') or []
    if q.get('mode') != 'crop' or not reg:
        return None
    last = reg[-1]; p, r = last['p'], last['r']
    txt, pics, h, v, other, nxt = S.content(p, r)
    words = [l for l in txt if not S.is_head(l)]
    if not words and not pics:
        if len(reg) > 1 and other == 0 and h <= 1 and v <= 2:
            return ('EMPTY' if not txt else 'HEAD', reg[:-1],
                    ' '.join(x for x in (f'drawn h{h} v{v}' if h or v else '', f'next{nxt}' if nxt else '',
                                         ' / '.join(l[4] for l in txt)[:60]) if x))
        if len(reg) > 1:
            return ('HOLD', reg, f'empty text, drawn h{h} v{v} shapes{other}')
        return None
    k = next((i for i, l in enumerate(txt) if SECT.match(l[4])), None)
    if k is None:
        return None
    hy = txt[k][0]
    if len(reg) == 1 and k == 0:
        return None                       # the chip's own first line: never a tail
    hb = txt[k][1]
    above = [l for l in txt[:k] if not S.is_head(l) and not (l[0] < hb and l[1] > hy)]   # not the head, not the heading's row
    below = txt[k + 1:]
    _, bpics, bh, bv, bother, _ = S.content(p, [r[0], hy, r[2], r[3]], frame=(hy, txt[k][1]))
    # below the heading: never a question heading; long lines only when the chip ends exactly where the next chip
    # starts (then all of it is the next section's introduction, printed before the next question)
    abuts = bool(follow) and follow['p'] == p and abs(follow['r'][1] - r[3]) < 0.003
    bad = [l[4] for l in below if QHEAD.match(l[4]) or (len(l[4]) > 90 and not abuts)]
    note = ' / '.join(l[4] for l in txt[k:])[:160]
    if bpics or bother or bad:
        return ('HOLD', reg, f'below heading: pics{len(bpics)} shapes{bother} {note}')
    if not above:
        _, apics, ah, av, aother, _ = S.content(p, [r[0], r[1], r[2], hy], frame=(hy, txt[k][1]))
        if len(reg) > 1 and not apics and not aother:
            return ('SECT-DROP', reg[:-1], note)
        if len(reg) == 1 or apics or aother:
            cut = round(hy - 0.004, 4)
            if cut - r[1] > 0.01 and (apics or aother):
                return ('SECT-CUT', reg[:-1] + [{'p': p, 'r': [r[0], r[1], r[2], cut]}], note)
            return ('HOLD', reg, f'nothing above heading {note}')
    cut = round(hy - 0.004, 4)
    if cut - r[1] <= 0.01:
        return ('HOLD', reg, f'cut too thin {note}')
    return ('SECT-CUT', reg[:-1] + [{'p': p, 'r': [r[0], r[1], r[2], cut]}], note)


def dump_like(raw, d):
    for kw in ({'ensure_ascii': False, 'separators': (',', ':')}, {'ensure_ascii': True, 'separators': (',', ':')},
               {'ensure_ascii': False}, {'ensure_ascii': True}):
        if json.dumps(json.loads(raw), sort_keys=True, **kw).encode() == raw:
            return json.dumps(d, sort_keys=True, **kw).encode()
    return json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def main(argv):
    write = '--write' in argv; public = '--public' in argv
    files = [a for a in argv if not a.startswith('--')]
    counts = Counter(); changed_files = []; cuts = 0
    for f in files:
        year, name = f.rstrip('/').split('/')[-2:]
        raw = open(f, 'rb').read(); d = json.loads(raw)
        if not d.get('schemeFileid'):
            continue
        S = Scheme(os.path.join(CORPUS, 'markingschemes', year, d['schemeFileid']))
        hit = False
        for i, q in enumerate(d['q']):
            nq = d['q'][i + 1] if i + 1 < len(d['q']) else None
            res = plan_chip(S, q, (nq.get('region') or [None])[0] if nq and nq.get('mode') == 'crop' else None)
            if not res:
                continue
            kind, new, note = res; counts[kind] += 1
            fmt = lambda rg: ' '.join(f"p{x['p']}:{x['r'][1]:.3f}-{x['r'][3]:.3f}" for x in rg)
            print(f"{kind}\t{year}/{name[:-5]}\t{q['n']}\t{fmt(q['region'])}\t{fmt(new) if kind != 'HOLD' else ''}\t{note}")
            if kind != 'HOLD':
                q['region'] = new; hit = True
        for q in d['q']:
            for g in q.get('region') or []:
                for side, y in (('top', g['r'][1]), ('bottom', g['r'][3])):
                    if not 0.001 < y < 0.999:
                        continue
                    for l in S.lines(g['p']):
                        h = l[1] - l[0]
                        if l[0] + 0.25 * h < y < l[1] - 0.25 * h and l[3] > g['r'][0] and l[2] < g['r'][2]:
                            counts['CUT'] += 1; cuts += 1
                            print(f"CUT\t{year}/{name[:-5]}\t{q['n']}\tp{g['p']} {side} {y:.4f}\t\t{l[4][:40]}")
                            break
        for q in d['q']:
            for g in q.get('region') or []:
                R = S.doc[g['p'] - 1].rect
                for side, y in (('top', g['r'][1]), ('bottom', g['r'][3])):
                    if not 0.001 < y < 0.999:
                        continue
                    for b in S.images(g['p']):
                        if b.height > 0.5 * R.height or b.width > 0.9 * R.width or not b.y0 < y * R.height < b.y1 \
                                or b.x1 <= g['r'][0] * R.width or b.x0 >= g['r'][2] * R.width:
                            continue                # a page-sized picture is a scan or a background, not a figure
                        k = S.ink(g['p'], b)
                        if k and k[0] < y - 0.001 and k[1] > y + 0.001:
                            counts['IMGCUT'] += 1; cuts += 1
                            print(f"IMGCUT\t{year}/{name[:-5]}\t{q['n']}\tp{g['p']} {side} {y:.4f}\t\tink {k[0]:.3f}-{k[1]:.3f}")
                            break
                    for dr in S.doc[g['p'] - 1].get_drawings():
                        b = dr['rect']; t, u = b.y0 / R.height, b.y1 / R.height
                        if not dr.get('color') or b.height > 0.5 * R.height or b.width < 0.05 * R.width \
                                or b.x1 <= g['r'][0] * R.width or b.x0 >= g['r'][2] * R.width:
                            continue
                        if (y - 0.012 < t < y - 0.0005 and u > y + 0.02) or (y + 0.0005 < u < y + 0.012 and t < y - 0.02):
                            counts['FRAMECUT'] += 1; cuts += 1
                            print(f"FRAMECUT\t{year}/{name[:-5]}\t{q['n']}\tp{g['p']} {side} {y:.4f}\t\tframe {t:.3f}-{u:.3f}")
                            break
        for q in d['q']:
            for g in q.get('region') or []:
                body = [l for l in S.lines(g['p']) if not S.is_head(l)]
                k = next((i for i, l in enumerate(body) if NOANS.match(norm(l[4])) and (
                    'arcanna' in l[4] or re.search(r'Reasonable|SOCRUITHE|Socruithe',
                                                   ' '.join(norm(m[4]) for m in body[i:i + 3])))), None)
                if k is None:
                    continue                    # an appendix that is not the accommodations page is left alone
                if g['r'][3] > body[k][0] + 0.005:
                    counts['NOANS'] += 1; cuts += 1
                    print(f"NOANS\t{year}/{name[:-5]}\t{q['n']}\tp{g['p']}\t\t{norm(body[k][4])[:50]}")
        if hit:
            changed_files.append(f)
            if write:
                out = dump_like(raw, d); open(f, 'wb').write(out)
                pub = os.path.join(PUBLIC, year, name)
                if public and os.path.exists(pub):
                    open(pub, 'wb').write(out)
    print(f"# files {len(files)} changed {len(changed_files)} " + ' '.join(f'{k} {v}' for k, v in sorted(counts.items())), file=sys.stderr)
    return 1 if (changed_files and not write) or cuts else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
