#!/usr/bin/env python3
"""No Business Studies picture is cut through its own print (desk, 16 Dec 2026).

A table, drawing or graph must end on white paper with its last line whole. For every source a Business Studies card shows,
this cuts the region out of the paper page (at the picture sheets' scale, 1300 pixels across) and counts the dark
pixels in the outermost few rows and columns; for every solution figure (the scheme's own print of an answer it
gives as a drawing) it counts them in the PNG the card serves. A region with print on an edge is listed; a
photograph that fills its crop is fine once looked at, and its source carries `"fills": true` in the sitting file.
The result is written to jc-business-studies-sittings/edges.json, which test/markBankJuniorBusiness.test.ts pins to the deck:
every region and solution figure a card shows must be there and clean (or a photograph that fills its crop), so a
later year cannot bring a cut-through picture back.

    python3 scripts/markbank/authoring/jc_business_edges.py          # measure, write the receipt, list the faults
"""
import json
import os
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-business-studies.json')
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-business-studies.json')
SITTINGS = os.path.join(HERE, 'jc-business-studies-sittings')
PAPERS = os.path.join(ROOT, 'examiner-reports/jc-business-studies/papers')
SCHEMES = os.path.join(ROOT, 'examiner-reports/jc-business-studies/schemes')
WIDTH = 1300   # the picture sheets' width in pixels
RECEIPT = os.path.join(SITTINGS, 'edges.json')
STRIP = 3      # outermost pixels looked at on each side
DARK = 235     # a pixel darker than this (0-255 grey) is print or shading, not white paper


def key(year, region, scheme=False):
    # a region of the marking scheme is cut from the scheme's own page, so it is measured there and keyed apart
    return f"{year} p{region['p']} " + ','.join(f'{v:.3f}' for v in region['r']) + (' scheme' if scheme else '')


def count_edges(pix):
    cw, ch, data, n = pix.width, pix.height, pix.samples, pix.n

    def dark(x, y):
        i = y * pix.stride + x * n
        return min(data[i:i + min(n, 3)]) < DARK

    def count(xs, ys):
        return sum(1 for x in xs for y in ys if dark(x, y))
    return {'top': count(range(cw), range(STRIP)), 'bottom': count(range(cw), range(ch - STRIP, ch)),
            'left': count(range(STRIP), range(ch)), 'right': count(range(cw - STRIP, cw), range(ch))}


def edge_ink(page, r):
    w, h = page.rect.width, page.rect.height
    clip = fitz.Rect(r[0] * w, r[1] * h, r[2] * w, r[3] * h)
    return count_edges(page.get_pixmap(matrix=fitz.Matrix(WIDTH / w, WIDTH / w), clip=clip, colorspace=fitz.csGRAY))


def fills_by_key(flag='fills'):
    """Sources marked `fills` (a photograph that fills its crop, looked at) in the sitting files, or with
    flag='rowEnd', a table's head and printed example row shown above the rows the card types (2026 Q16(c)(i)):
    it ends on the example's own ruled line by design, the line whole, and was looked at."""
    out = set()
    for name in sorted(os.listdir(SITTINGS)):
        if not name[:4].isdigit() or not name.endswith('.json'):
            continue
        sitting = json.load(open(os.path.join(SITTINGS, name)))
        for q in sitting['questions'].values():
            for src in (q.get('sources') or {}).values():
                if src.get(flag):
                    x0, y0, x1, y1 = src['box']
                    # fractions of the page as it is seen: a landscape page (2025 p13) is 842 wide
                    with fitz.open(os.path.join(SCHEMES, f"{name[:4]}-cl.pdf") if src.get('scheme')
                                   else os.path.join(PAPERS, f"{name[:4]}-cl-paper.pdf")) as doc:
                        w, h = doc[src['p'] - 1].rect.width, doc[src['p'] - 1].rect.height
                    r = [round(x0 / w, 3), round(y0 / h, 3), round(x1 / w, 3), round(y1 / h, 3)]
                    out.add(key(int(name[:4]), {'p': src['p'], 'r': r}, bool(src.get('scheme'))))
    return out


def main():
    deck = json.load(open(DECK))
    figures = json.load(open(FIGURES)) if os.path.exists(FIGURES) else {}
    fills, row_ends = fills_by_key(), fills_by_key('rowEnd')
    receipt, papers = {}, {}
    for card in deck:
        materials = [card.get('sourceMaterial')] + list(card.get('additionalSourceMaterials') or [])
        for scheme, region in [(m.get('documentKind') == 'scheme', r) for m in materials if m for r in m.get('regions', [])]:
            k = key(card['year'], region, scheme)
            if k in receipt:
                continue
            doc = (card['year'], scheme)
            if doc not in papers:
                papers[doc] = fitz.open(os.path.join(SCHEMES, f"{card['year']}-cl.pdf") if scheme
                                        else os.path.join(PAPERS, f"{card['year']}-cl-paper.pdf"))
            ink = edge_ink(papers[doc][region['p'] - 1], region['r'])
            receipt[k] = {'edges': {side: n for side, n in ink.items() if n}, 'fills': k in fills}
            if k in row_ends:
                receipt[k]['rowEnd'] = True
        for fig in (card.get('figureKey'), card.get('questionFigureKey')):
            if not fig or fig in receipt:
                continue
            ink = count_edges(fitz.Pixmap(os.path.join(ROOT, 'public', figures[fig]['src'].lstrip('/'))))
            receipt[fig] = {'edges': {side: n for side, n in ink.items() if n}, 'fills': False}
    receipt = dict(sorted(receipt.items()))
    with open(RECEIPT, 'w') as f:
        json.dump(receipt, f, indent=1, ensure_ascii=False)
        f.write('\n')
    faults = [(k, v) for k, v in receipt.items() if v['edges'] and not v['fills'] and not v.get('rowEnd')]
    looked = [k for k, v in receipt.items() if v['edges'] and v['fills']]
    rows = [k for k, v in receipt.items() if v['edges'] and v.get('rowEnd')]
    print(f'{len(receipt)} regions; {len(faults)} with print on an edge; {len(looked)} photographs that fill their crop; '
          f'{len(rows)} table heads ending on their example row')
    for k, v in faults:
        print('  EDGE', k, v['edges'])
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main())
