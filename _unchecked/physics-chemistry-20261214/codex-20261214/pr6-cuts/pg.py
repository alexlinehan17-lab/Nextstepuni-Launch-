"""Print a page's lines (fractions), pictures, drawings and white row gaps, for measuring hand cuts.

python3 pg.py <card id> [page]      (uses the card's first source file)
python3 pg.py --file <pdf> <page>
--ymin/--ymax to limit lines; --gaps prints white horizontal bands (fraction ranges) in x range --gx0 --gx1
"""
import argparse, json, os, sys
ROOT = '/Users/alexlinehan/nsu-design-work/physics-chemistry'
sys.path.insert(0, os.path.join(ROOT, 'scripts/markbank/pictures'))
os.chdir(ROOT)
import fitz
from layout import corpus_path, page_layout
S = os.path.dirname(os.path.abspath(__file__))

ap = argparse.ArgumentParser()
ap.add_argument('cid', nargs='?'); ap.add_argument('page', nargs='?', type=int)
ap.add_argument('--file'); ap.add_argument('--ymin', type=float, default=0); ap.add_argument('--ymax', type=float, default=1)
ap.add_argument('--gaps', action='store_true'); ap.add_argument('--gx0', type=float, default=0.05); ap.add_argument('--gx1', type=float, default=0.97)
ap.add_argument('--cols', action='store_true', help='white vertical bands within ymin..ymax')
a = ap.parse_args()
if a.file:
    path, page = a.file, a.page
else:
    cards = {c['id']: c for x in json.load(open(os.path.join(S, 'authored.json'))) if x['subjectId'] == 'physics-and-chemistry' for c in x['cards']}
    c = cards[a.cid]
    s = c.get('sourceMaterial') or {}
    path = corpus_path(s.get('sourceYear') or c['year'], s.get('sourceFileid') or c['paperFileid'], 'Deferred' in c['questionRef'])
    page = a.page or (s.get('pages') or [2])[0]
    print(path, 'page', page, 'pages', s.get('pages'))
L = page_layout(path, page)
W, H = L['w'], L['h']
for l in L['lines']:
    y0, y1 = l['y0'] / H, l['y1'] / H
    if y1 < a.ymin or y0 > a.ymax: continue
    print('%.4f-%.4f x %.4f-%.4f %s %s' % (y0, y1, l['x0'] / W, l['x1'] / W, 'F' if l.get('furniture') else ' ', l['text'][:90]))
for im in L.get('images', []):
    print('IMG x %.4f-%.4f y %.4f-%.4f' % (im[0] / W, im[2] / W, im[1] / H, im[3] / H))
dr = [d for d in L.get('drawings', []) if not (d[3] / H < a.ymin or d[1] / H > a.ymax)]
if dr:
    print('DRAWINGS (union of %d) x %.4f-%.4f y %.4f-%.4f' % (len(dr), min(d[0] for d in dr) / W, max(d[2] for d in dr) / W, min(d[1] for d in dr) / H, max(d[3] for d in dr) / H))
if a.gaps or a.cols:
    sys.path.insert(0, S)
    import snap
    A = snap.ink(path, page)
    Hh, Ww = A.shape
    def runs_of(flags, minlen=4):
        runs, start = [], None
        for i, v in enumerate(flags):
            if not v and start is None: start = i
            if v and start is not None:
                if i - start >= minlen: runs.append((start, i))
                start = None
        if start is not None: runs.append((start, len(flags)))
        return runs
    ys, ye = int(a.ymin * Hh), int(a.ymax * Hh)
    if a.gaps:
        xs, xe = int(a.gx0 * Ww), int(a.gx1 * Ww)
        flags = [A.any(xs, y, xe, y + 1) for y in range(ys, ye)]
        for s0, s1 in runs_of(flags):
            print('GAP y %.4f-%.4f (%.4f)' % ((ys + s0) / Hh, (ys + s1) / Hh, (s1 - s0) / Hh))
    if a.cols:
        flags = [A.any(x, ys, x + 1, ye) for x in range(Ww)]
        for s0, s1 in runs_of(flags):
            print('VGAP x %.4f-%.4f' % (s0 / Ww, s1 / Ww))
