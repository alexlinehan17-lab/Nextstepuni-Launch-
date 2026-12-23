#!/usr/bin/env python3
"""No Applied Technology picture is cut through its own print (desk, 16 Dec 2026).

A drawing must end on white paper with its last line whole. For every printed picture an Applied Technology card shows (its source regions and its lettered question figure), this
cuts the region out of the paper page (1300 pixels across, the picture sheets' scale), paints its blanked holes white
as the card does, and counts the dark pixels in the outermost few rows and columns; for every answer drawing it
does the same on the picture file the card shows after the reveal. A region with print on an edge is listed; a
photograph or coloured picture that fills its crop is fine once looked at, and its source carries `"fills": true` in
the sitting file. The result is written to jc-applied-technology-sittings/edges.json, which
test/markBankJuniorAppliedTechnology.test.ts pins to the deck: every region and answer drawing a card shows must be there and
clean (or a looked-at fill), so a later year cannot bring a cut-through picture back.

    python3 scripts/markbank/authoring/jc_applied_technology_edges.py          # measure, write the receipt, list the faults
"""
import json
import os
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-applied-technology.json')
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-applied-technology.json')
SITTINGS = os.path.join(HERE, 'jc-applied-technology-sittings')
PAPERS = os.path.join(ROOT, 'examiner-reports/jc-applied-technology/papers')
WIDTH = 1300   # the picture sheets' width in pixels
RECEIPT = os.path.join(SITTINGS, 'edges.json')
STRIP = 3      # outermost pixels looked at on each side
DARK = 235     # a pixel darker than this (0-255 grey) is print or shading, not white paper


def key(year, region):
    return f"{year} p{region['p']} " + ','.join(f'{v:.3f}' for v in region['r'])


def count_edges(pix, holes=()):
    cw, ch, data = pix.width, pix.height, pix.samples
    n = pix.n

    def dark(x, y):
        if any(hx0 <= x < hx1 and hy0 <= y < hy1 for hx0, hy0, hx1, hy1 in holes):
            return False
        return data[y * pix.stride + x * n] < DARK

    def count(xs, ys):
        return sum(1 for x in xs for y in ys if dark(x, y))
    return {'top': count(range(cw), range(STRIP)), 'bottom': count(range(cw), range(ch - STRIP, ch)),
            'left': count(range(STRIP), range(ch)), 'right': count(range(cw - STRIP, cw), range(ch))}


def region_ink(page, region):
    w, h = page.rect.width, page.rect.height
    r = region['r']
    clip = fitz.Rect(r[0] * w, r[1] * h, r[2] * w, r[3] * h)
    scale = WIDTH / w
    pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, colorspace=fitz.csGRAY)
    holes = []
    for hx0, hy0, hx1, hy1 in region.get('h', []):
        holes.append((int((hx0 * w - clip.x0) * scale) - 1, int((hy0 * h - clip.y0) * scale) - 1,
                      int((hx1 * w - clip.x0) * scale) + 2, int((hy1 * h - clip.y0) * scale) + 2))
    return count_edges(pix, holes)


def answer_ink(src):
    pix = fitz.Pixmap(fitz.csGRAY, fitz.Pixmap(os.path.join(ROOT, 'public', src.lstrip('/'))))
    return count_edges(pix)


def fills_by_key():
    """Sources and answer drawings marked `fills` (a picture that fills its crop, looked at) in the sitting files."""
    out = set()
    for name in sorted(os.listdir(SITTINGS)):
        if not name[:4].isdigit() or not name.endswith('.json'):
            continue
        sitting = json.load(open(os.path.join(SITTINGS, name)))
        paper = fitz.open(os.path.join(PAPERS, f'{name[:4]}-cl-paper.pdf'))
        for q in sitting['questions'].values():
            for src in (q.get('sources') or {}).values():
                if src.get('fills'):
                    page = paper[src['p'] - 1].rect   # its own page: the pages of one paper differ by a fraction of a point
                    x0, y0, x1, y1 = src['box']
                    r = [round(x0 / page.width, 4), round(y0 / page.height, 4), round(x1 / page.width, 4), round(y1 / page.height, 4)]
                    out.add(key(int(name[:4]), {'p': src['p'], 'r': r}))
        for card in sitting['cards']:
            if (card.get('answerPicture') or {}).get('fills'):
                out.add('answer ' + f"jc-applied-technology-{name[:4]}-CL-scheme-q{card['q']}-" + '-'.join(card['parts']))
            labels = card.get('labels')
            if labels and sitting['questions'][str(card['q'])]['sources'][labels['source']].get('fills'):
                out.add('question ' + f"jc-applied-technology-{name[:4]}-CL-paper-q{card['q']}-" + '-'.join(card['parts']))
    return out


def main():
    deck = json.load(open(DECK))
    figures = json.load(open(FIGURES))
    fills = fills_by_key()
    receipt, papers = {}, {}
    for card in deck:
        sources = [card.get('sourceMaterial') or {}] + list(card.get('additionalSourceMaterials') or [])
        for region in [region for source in sources for region in source.get('regions', [])]:
            k = key(card['year'], region)
            if k in receipt:
                continue
            if card['year'] not in papers:
                papers[card['year']] = fitz.open(os.path.join(PAPERS, f"{card['year']}-cl-paper.pdf"))
            ink = region_ink(papers[card['year']][region['p'] - 1], region)
            receipt[k] = {'edges': {side: n for side, n in ink.items() if n}, 'fills': k in fills}
        for field, label in (('figureKey', 'answer '), ('questionFigureKey', 'question ')):
            if card.get(field):
                k = label + card[field]
                ink = answer_ink(figures[card[field]]['src'])
                receipt[k] = {'edges': {side: n for side, n in ink.items() if n}, 'fills': k in fills}
    receipt = dict(sorted(receipt.items()))
    with open(RECEIPT, 'w') as f:
        json.dump(receipt, f, indent=1, ensure_ascii=False)
        f.write('\n')
    faults = [(k, v) for k, v in receipt.items() if v['edges'] and not v['fills']]
    looked = [k for k, v in receipt.items() if v['edges'] and v['fills']]
    print(f'{len(receipt)} pictures; {len(faults)} with print on an edge; {len(looked)} that fill their crop, looked at')
    for k, v in faults:
        print('  EDGE', k, v['edges'])
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main())
