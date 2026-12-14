"""Draws cuts as pictures so a person can check them: one picture per card, or contact sheets of several.

    python3 scripts/markbank/pictures/render.py <report.json> <out folder> [--ids id ...] [--sample N] [--sheet 6]

<report.json> is what try_cutter.py or build.py --report writes: {card id: [{file, regions: [[page, x0, y0, x1, y1]], …}]}.
Each picture is the printed paper itself (PyMuPDF renders the PDF region); nothing is redrawn. A review tool only.
"""
import argparse, json, os, random, sys
import fitz
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def region_image(path, page, r, width=900):
    doc = fitz.open(path)
    pg = doc[page - 1]
    rect = pg.rect
    clip = fitz.Rect(rect.x0 + r[0] * rect.width, rect.y0 + r[1] * rect.height, rect.x0 + r[2] * rect.width, rect.y0 + r[3] * rect.height)
    zoom = width / max(1, clip.width)
    pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False)
    im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    draw = ImageDraw.Draw(im)
    for h in (r[4] if len(r) > 4 else []):              # a part of the cut left blank, as the card leaves it
        draw.rectangle([(h[0] - r[0]) * rect.width * zoom, (h[1] - r[1]) * rect.height * zoom,
                        (h[2] - r[0]) * rect.width * zoom, (h[3] - r[1]) * rect.height * zoom], fill='white')
    return im


def card_image(entries, width=900, caption=None):
    """Every cut of one card, stacked top to bottom with a thin grey gap (as the app stacks them)."""
    parts = []
    for e in entries:
        path = e['file'] if os.path.isabs(e['file']) else os.path.join(ROOT, e['file'])
        for reg in e['regions']:
            parts.append(region_image(path, reg[0], reg[1:], width))
    head = 0
    lines = []
    if caption:
        font = ImageFont.load_default()
        words, line = caption.split(), ''
        for w in words:
            if len(line) + len(w) > 140:
                lines.append(line); line = w
            else:
                line = (line + ' ' + w).strip()
        lines.append(line)
        head = 14 * len(lines) + 10
    h = head + sum(p.height for p in parts) + 6 * max(0, len(parts) - 1)
    out = Image.new('RGB', (width, max(h, 20)), (255, 255, 255))
    if caption:
        d = ImageDraw.Draw(out)
        d.rectangle([0, 0, width, head], fill=(235, 235, 235))
        for i, line in enumerate(lines):
            d.text((6, 4 + 14 * i), line, fill=(0, 0, 0))
    y = head
    for p in parts:
        out.paste(p, (0, y)); y += p.height
        ImageDraw.Draw(out).rectangle([0, y, width, y + 6], fill=(200, 60, 60)); y += 6
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('report'); ap.add_argument('out')
    ap.add_argument('--ids', nargs='*'); ap.add_argument('--sample', type=int); ap.add_argument('--sheet', type=int, default=0)
    ap.add_argument('--width', type=int, default=900); ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    report = json.load(open(a.report))
    ids = [i for i in (a.ids or sorted(report)) if i in report and any(e.get('regions') for e in report[i])]
    if a.sample and len(ids) > a.sample:
        random.Random(a.seed).shuffle(ids); ids = sorted(ids[:a.sample])
    os.makedirs(a.out, exist_ok=True)
    pictures = []
    for cid in ids:
        entries = [e for e in report[cid] if e.get('regions')]
        cap = cid + ' | ' + ' | '.join(str(e.get('mode', '')) for e in entries) + ' | ' + (entries[0].get('ask_text') or '')[:260]
        pictures.append((cid, card_image(entries, a.width, cap)))
    if not a.sheet:
        for cid, im in pictures:
            im.save(os.path.join(a.out, cid.replace('/', '_') + '.png'))
        print(len(pictures), 'pictures in', a.out)
        return
    for n in range(0, len(pictures), a.sheet):
        group = pictures[n:n + a.sheet]
        cols = 2 if a.sheet > 1 else 1
        colw = a.width
        heights = [0] * cols
        places = []
        for cid, im in group:
            c = heights.index(min(heights))
            places.append((c, heights[c], im)); heights[c] += im.height + 16
        sheet = Image.new('RGB', (cols * colw + (cols - 1) * 16, max(heights)), (120, 120, 120))
        for c, y, im in places:
            sheet.paste(im, (c * (colw + 16), y))
        name = os.path.join(a.out, 'sheet-%02d.png' % (n // a.sheet + 1))
        sheet.save(name)
        print(name, [cid for cid, _ in group])


if __name__ == '__main__':
    main()
