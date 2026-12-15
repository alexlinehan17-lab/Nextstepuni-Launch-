"""Draw pc- cuts as the app stacks them (from the generated cut file), packed into contact sheets.

python3 draw.py <out folder> <id prefix regex> [--width 700] [--maxh 1500] [--ids ...] [--page]
--page: instead of stacks, draw each card's page(s) with its pieces outlined (numbered).
"""
import argparse, json, os, re, sys
ROOT = '/Users/alexlinehan/nsu-design-work/physics-chemistry'
sys.path.insert(0, os.path.join(ROOT, 'scripts/markbank/pictures'))
os.chdir(ROOT)
import fitz
from PIL import Image, ImageDraw, ImageFont
from render import region_image
from layout import corpus_path

S = os.path.dirname(os.path.abspath(__file__))
cutfile = json.load(open(os.path.join(S, 'physics-and-chemistry.json')))
cards = {c['id']: c for x in json.load(open(os.path.join(S, 'authored.json'))) if x['subjectId'] == 'physics-and-chemistry' for c in x['cards']}


def src_path(card, si):
    srcs = [card.get('sourceMaterial')] + list(card.get('additionalSourceMaterials') or [])
    s = srcs[si] if si >= 0 else {}
    s = s or {}
    fid = s.get('sourceFileid') or card.get('paperFileid')
    year = s.get('sourceYear') or card['year']
    return corpus_path(year, fid, 'Deferred' in card.get('questionRef', ''))


PROP = {}


def pieces(cid):
    out = []
    if cid in PROP:
        v = PROP[cid]
        path = src_path(cards[cid], v.get('source', 0))
        for r in v['regions']:
            out.append((path, r[0], r[1:5], r[5] if len(r) > 5 else []))
        return out
    for entry in cutfile['cards'][cid]:
        si, idx = entry[0], entry[1]
        path = src_path(cards[cid], si)
        for i in idx:
            cut = cutfile['cuts'][i]
            out.append((path, cut[0], cut[1:5], cut[5] if len(cut) > 5 else []))
        if not idx:
            out.append((path, None, None, None))
    return out


def caption_lines(cid, width):
    c = cards[cid]
    pw = ' [PW]' if cid in cutfile.get('printedWords', []) else ''
    t = '%s%s | stem: %s | Q: %s' % (cid, pw, (c.get('stem') or '')[:200], (c.get('questionText') or '').replace('\n', ' / ')[:300])
    per = width // 6
    lines, line = [], ''
    for w in t.split():
        if len(line) + len(w) + 1 > per:
            lines.append(line); line = w
        else:
            line = (line + ' ' + w).strip()
    lines.append(line)
    return lines


def stack(cid, width):
    parts = []
    for path, page, r, holes in pieces(cid):
        if page is None:
            im = Image.new('RGB', (width, 30), (255, 230, 230)); ImageDraw.Draw(im).text((6, 8), 'AS IT STANDS (whole source)', fill=(0, 0, 0)); parts.append(im); continue
        parts.append(region_image(path, page, list(r) + [holes], width))
    lines = caption_lines(cid, width)
    head = 12 * len(lines) + 6
    h = head + sum(p.height for p in parts) + 5 * len(parts)
    out = Image.new('RGB', (width, h), (255, 255, 255))
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, width, head], fill=(225, 225, 240))
    for i, l in enumerate(lines):
        d.text((4, 3 + 12 * i), l, fill=(0, 0, 0))
    y = head
    for p in parts:
        out.paste(p, (0, y)); y += p.height
        d.rectangle([0, y, width, y + 5], fill=(200, 60, 60)); y += 5
    # left edge marker so clipped left text is visible
    return out


def page_view(cid, width):
    ps = pieces(cid)
    bypage = {}
    for k, (path, page, r, holes) in enumerate(ps):
        if page is None: continue
        bypage.setdefault((path, page), []).append((k + 1, r, holes))
    ims = []
    for (path, page), rs in bypage.items():
        doc = fitz.open(path); pg = doc[page - 1]
        z = width / pg.rect.width
        pix = pg.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False)
        im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        d = ImageDraw.Draw(im)
        for n, r, holes in rs:
            box = [r[0] * im.width, r[1] * im.height, r[2] * im.width, r[3] * im.height]
            col = [(220, 0, 0), (0, 120, 220), (0, 160, 0), (200, 0, 200), (230, 140, 0)][(n - 1) % 5]
            d.rectangle(box, outline=col, width=2)
            d.text((box[0] + 2, box[1] + 1), str(n), fill=col)
            for h in holes or []:
                d.rectangle([h[0] * im.width, h[1] * im.height, h[2] * im.width, h[3] * im.height], outline=(120, 120, 120), width=1)
        # y gridlines every 5%
        for g in range(1, 20):
            d.line([0, g * im.height / 20, 8, g * im.height / 20], fill=(0, 0, 0))
            d.text((10, g * im.height / 20 - 5), '%.2f' % (g / 20), fill=(150, 150, 150))
        hd = Image.new('RGB', (im.width, 14), (225, 225, 240)); ImageDraw.Draw(hd).text((4, 2), '%s p%d' % (cid, page), fill=(0, 0, 0))
        both = Image.new('RGB', (im.width, im.height + 14), (255, 255, 255)); both.paste(hd, (0, 0)); both.paste(im, (0, 14))
        ims.append(both)
    return ims


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('prefix', nargs='?', default='')
    ap.add_argument('--width', type=int, default=700); ap.add_argument('--maxh', type=int, default=1500)
    ap.add_argument('--ids', nargs='*'); ap.add_argument('--page', action='store_true'); ap.add_argument('--cols', type=int, default=2)
    ap.add_argument('--name', default='sheet'); ap.add_argument('--prop')
    a = ap.parse_args()
    if a.prop:
        PROP.update({k: v for k, v in json.load(open(os.path.join(S, a.prop))).items() if not k.startswith('_') and 'regions' in v})
        if not a.ids: a.ids = sorted(PROP)
    a.out = os.path.join(S, a.out) if not os.path.isabs(a.out) else a.out
    os.makedirs(a.out, exist_ok=True)
    ids = a.ids or [i for i in sorted(cutfile['cards'], key=lambda i: (i.split('-')[1], i.split('-')[2], [int(x) if x.isdigit() else x for x in re.findall(r'\d+|\D+', i)])) if re.match(a.prefix, i)]
    ims = []
    for cid in ids:
        if cid not in cutfile['cards'] and cid not in PROP:
            print('no cut', cid); continue
        if a.page:
            ims += page_view(cid, a.width)
        else:
            ims.append((cid, stack(cid, a.width)))
    if a.page:
        ims = [(None, im) for im in ims]
    # pack into sheets: columns, until maxh
    sheets, cur, heights, names = [], [], [0] * a.cols, []
    n = 0
    def flush():
        nonlocal cur, heights, n
        if not cur: return
        n += 1
        sh = Image.new('RGB', (a.cols * a.width + (a.cols - 1) * 10, max(heights)), (110, 110, 110))
        for c, y, im in cur:
            sh.paste(im, (c * (a.width + 10), y))
        name = os.path.join(a.out, '%s-%02d.png' % (a.name, n))
        sh.save(name)
        print(name, [cid for cid, _ in curids])
        cur, heights = [], [0] * a.cols
    curids = []
    for cid, im in ims:
        c = heights.index(min(heights))
        if heights[c] + im.height > a.maxh and any(heights):
            flush(); curids = []
            c = 0
        cur.append((c, heights[c], im)); heights[c] += im.height + 10
        curids.append((cid, None))
    flush()


if __name__ == '__main__':
    main()
