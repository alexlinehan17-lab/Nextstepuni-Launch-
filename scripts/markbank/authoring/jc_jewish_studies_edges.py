#!/usr/bin/env python3
"""No Jewish Studies source picture is cut through its own print (desk, 16 Dec 2026, for Religious Education; this
is a copy of jc_jewish_studies_edges.py for Jewish Studies).

A table or drawing must end on white paper with its last line whole. For every source a Jewish Studies card shows, this
cuts the region out of the paper page (at the picture sheets' scale, 1300 pixels across) and counts the dark pixels in the outermost few rows
and columns. A region with print on an edge is listed; a photograph that fills its crop is fine once looked at, and
its source carries `"fills": true` in the sitting file. The result is written to jc-jewish-studies-sittings/edges.json,
which test/markBankJuniorJewishStudies.test.ts pins to the deck: every region a card shows must be there, clean or a
photograph that fills its crop, so a later year cannot bring a cut-through picture back.

    python3 scripts/markbank/authoring/jc_jewish_studies_edges.py          # measure, write the receipt, list the faults
"""
import json
import os
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-jewish-studies.json')
SITTINGS = os.path.join(HERE, 'jc-jewish-studies-sittings')
PAPERS = os.path.join(ROOT, 'examiner-reports/jc-jewish-studies/papers')
WIDTH = 1300   # the picture sheets' width in pixels
RECEIPT = os.path.join(SITTINGS, 'edges.json')
STRIP = 3      # outermost pixels looked at on each side
DARK = 235     # a pixel darker than this (0-255 grey) is print or shading, not white paper


def key(year, region):
    return f"{year} p{region['p']} " + ','.join(f'{v:.3f}' for v in region['r'])


def edge_ink(page, r, holes=()):
    w, h = page.rect.width, page.rect.height
    clip = fitz.Rect(r[0] * w, r[1] * h, r[2] * w, r[3] * h)
    scale = WIDTH / w
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, colorspace=fitz.csGRAY)
    cw, ch, data = pix.width, pix.height, pix.samples
    # A hole (`h`) is drawn on the card as blank paper: its pixels are white, whatever the page prints there.
    blank = [((hx0 * w - clip.x0) * scale, (hy0 * h - clip.y0) * scale, (hx1 * w - clip.x0) * scale,
              (hy1 * h - clip.y0) * scale) for hx0, hy0, hx1, hy1 in holes]

    def count(xs, ys):
        return sum(1 for x in xs for y in ys if data[y * pix.stride + x] < DARK
                   and not any(bx0 - 1 <= x <= bx1 + 1 and by0 - 1 <= y <= by1 + 1 for bx0, by0, bx1, by1 in blank))
    return {'top': count(range(cw), range(STRIP)), 'bottom': count(range(cw), range(ch - STRIP, ch)),
            'left': count(range(STRIP), range(ch)), 'right': count(range(cw - STRIP, cw), range(ch))}


def fills_by_key():
    """Sources marked `fills` (a photograph that fills its crop, looked at) in the sitting files."""
    out = set()
    for name in sorted(os.listdir(SITTINGS)):
        if not name[:4].isdigit() or not name.endswith('.json'):
            continue
        sitting = json.load(open(os.path.join(SITTINGS, name)))
        for q in sitting['questions'].values():
            for src in (q.get('sources') or {}).values():
                if src.get('fills'):
                    x0, y0, x1, y1 = src['box']
                    r = [round(x0 / 595.28, 3), round(y0 / 841.89, 3), round(x1 / 595.28, 3), round(y1 / 841.89, 3)]
                    out.add(key(int(name[:4]), {'p': src['p'], 'r': r}))
    return out


def main():
    deck = json.load(open(DECK))
    fills = fills_by_key()
    receipt, papers = {}, {}
    for card in deck:
        shown = [card.get('sourceMaterial') or {}] + card.get('additionalSourceMaterials', [])
        for region in (r for src in shown for r in src.get('regions', [])):
            k = key(card['year'], region)
            if k in receipt:
                continue
            if card['year'] not in papers:
                papers[card['year']] = fitz.open(os.path.join(PAPERS, f"{card['year']}-cl-paper.pdf"))
            ink = edge_ink(papers[card['year']][region['p'] - 1], region['r'], region.get('h', ()))
            receipt[k] = {'edges': {side: n for side, n in ink.items() if n}, 'fills': k in fills}
    receipt = dict(sorted(receipt.items()))
    with open(RECEIPT, 'w') as f:
        json.dump(receipt, f, indent=1, ensure_ascii=False)
        f.write('\n')
    faults = [(k, v) for k, v in receipt.items() if v['edges'] and not v['fills']]
    looked = [k for k, v in receipt.items() if v['edges'] and v['fills']]
    print(f'{len(receipt)} regions; {len(faults)} with print on an edge; {len(looked)} photographs that fill their crop')
    for k, v in faults:
        print('  EDGE', k, v['edges'])
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main())
