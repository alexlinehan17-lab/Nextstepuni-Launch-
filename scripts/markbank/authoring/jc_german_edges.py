#!/usr/bin/env python3
"""No German source picture is cut through its own print (desk, 16 Dec 2026).

A table or drawing must end on white paper with its last line whole. For every source a German card shows, this
cuts the region out of the paper page (at the picture sheets' scale, 1300 pixels across) and counts the dark pixels in the outermost few rows
and columns. A region with print on an edge is listed; a photograph that fills its crop is fine once looked at, and
its source carries `"fills": true` in the sitting file. A source that is one half of a table the paper prints as
two texts side by side (2023 Q12, the desk, 16 Dec 2026) carries `"split": "right"` or `"left"`, the side it is cut
on: there the table's own top and bottom rules run on across the cut, so on that side a row of ink that crosses the
whole crop is not counted, and any other ink still is. The result is written to jc-german-sittings/edges.json,
which test/markBankJuniorGerman.test.ts pins to the deck: every region a card shows must be there, clean or a
photograph that fills its crop, so a later year cannot bring a cut-through picture back.

    python3 scripts/markbank/authoring/jc_german_edges.py          # measure, write the receipt, list the faults
"""
import json
import os
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-german.json')
SITTINGS = os.path.join(HERE, 'jc-german-sittings')
PAPERS = os.path.join(ROOT, 'examiner-reports/jc-german/papers')
WIDTH = 1300   # the picture sheets' width in pixels
RECEIPT = os.path.join(SITTINGS, 'edges.json')
STRIP = 3      # outermost pixels looked at on each side
DARK = 235     # a pixel darker than this (0-255 grey) is print or shading, not white paper


def key(year, region):
    return f"{year} p{region['p']} " + ','.join(f'{v:.3f}' for v in region['r'])


def edge_ink(page, r, split=None):
    w, h = page.rect.width, page.rect.height
    clip = fitz.Rect(r[0] * w, r[1] * h, r[2] * w, r[3] * h)
    pix = page.get_pixmap(matrix=fitz.Matrix(WIDTH / w, WIDTH / w), clip=clip, colorspace=fitz.csGRAY)
    cw, ch, data = pix.width, pix.height, pix.samples

    def count(xs, ys):
        return sum(1 for x in xs for y in ys if data[y * pix.stride + x] < DARK)
    if split:
        # A rule: a row dark across nine tenths of the crop or more (a split table's top or bottom line).
        rules = {y for y in range(ch) if count(range(cw), [y]) >= 0.9 * cw}
        xs = range(STRIP) if split == 'left' else range(cw - STRIP, cw)
        # The table's own side line, kept on the cut (2023 Q12: the line the two tables share): a column dark down
        # nine tenths of the crop or more.
        xs = [x for x in xs if count([x], range(ch)) < 0.9 * ch]
        side = count(xs, [y for y in range(ch) if y not in rules])
        out = edge_ink(page, r)
        out[split] = side
        return out
    return {'top': count(range(cw), range(STRIP)), 'bottom': count(range(cw), range(ch - STRIP, ch)),
            'left': count(range(STRIP), range(ch)), 'right': count(range(cw - STRIP, cw), range(ch))}


def splits_by_key():
    """Sources marked `split` (one half of a side-by-side table, cut on the named side) in the sitting files."""
    out = {}
    for name in sorted(os.listdir(SITTINGS)):
        if not name[:4].isdigit() or not name.endswith('.json'):
            continue
        sitting = json.load(open(os.path.join(SITTINGS, name)))
        for src in (sitting.get('sources') or {}).values():
            if src.get('split'):
                x0, y0, x1, y1 = src['box']
                r = [round(x0 / 595.22, 3), round(y0 / 842.0, 3), round(x1 / 595.22, 3), round(y1 / 842.0, 3)]
                out[(int(name[:4]), src['p'], tuple(r))] = src['split']
    return out


def split_of(splits, year, region):
    """The split side of a deck region: its sitting's box, rounded here as the builder rounds it from the page's own
    size, may differ in the last place, so a region matches a split box within 0.002 of the page on every side."""
    for (y, p, r), side in splits.items():
        if y == year and p == region['p'] and all(abs(a - b) <= 0.002 for a, b in zip(r, region['r'])):
            return side
    return None


def fills_by_key():
    """Sources marked `fills` (a photograph that fills its crop, looked at) in the sitting files."""
    out = set()
    for name in sorted(os.listdir(SITTINGS)):
        if not name[:4].isdigit() or not name.endswith('.json'):
            continue
        sitting = json.load(open(os.path.join(SITTINGS, name)))
        for src in (sitting.get('sources') or {}).values():
            if src.get('fills'):
                x0, y0, x1, y1 = src['box']
                r = [round(x0 / 595.22, 3), round(y0 / 842.0, 3), round(x1 / 595.22, 3), round(y1 / 842.0, 3)]
                out.add(key(int(name[:4]), {'p': src['p'], 'r': r}))
    return out


def main():
    deck = json.load(open(DECK))
    fills, splits = fills_by_key(), splits_by_key()
    receipt, papers = {}, {}
    for card in deck:
        # Every attached source, the second and third ones too (a second source is cut the same way).
        sources = [card.get('sourceMaterial') or {}] + list(card.get('additionalSourceMaterials') or [])
        for region in [region for source in sources for region in source.get('regions', [])]:
            k = key(card['year'], region)
            if k in receipt:
                continue
            if card['year'] not in papers:
                papers[card['year']] = fitz.open(os.path.join(PAPERS, f"{card['year']}-cl-paper.pdf"))
            split = split_of(splits, card['year'], region)
            ink = edge_ink(papers[card['year']][region['p'] - 1], region['r'], split)
            receipt[k] = {'edges': {side: n for side, n in ink.items() if n}, 'fills': k in fills}
            if split:
                receipt[k]['split'] = split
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
