#!/usr/bin/env python3
"""No Junior Cycle Music source picture is cut through its own print (the Home Economics edges check, for Music).

A score or table must end on white paper with its last line whole. For every source a Music card shows, this cuts the
region out of the paper page (at the picture sheets' scale, 1300 pixels across) and counts the dark pixels in the
outermost few rows and columns. The result is written to jc-music-sittings/edges.json, which
test/markBankJuniorMusic.test.ts pins to the deck: every region a card shows must be there and clean, so a later year
cannot bring a cut-through score back.

    python3 scripts/markbank/authoring/jc_music_edges.py          # measure, write the receipt, list the faults
"""
import json
import os
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-music.json')
PAPERS = os.path.join(ROOT, 'examiner-reports/jc-music/papers')
RECEIPT = os.path.join(HERE, 'jc-music-sittings', 'edges.json')
WIDTH = 1300   # the picture sheets' width in pixels
STRIP = 3      # outermost pixels looked at on each side
DARK = 235     # a pixel darker than this (0-255 grey) is print or shading, not white paper


def key(year, region):
    return f"{year} p{region['p']} " + ','.join(f'{v:.3f}' for v in region['r'])


def edge_ink(page, r):
    w, h = page.rect.width, page.rect.height
    clip = fitz.Rect(r[0] * w, r[1] * h, r[2] * w, r[3] * h)
    pix = page.get_pixmap(matrix=fitz.Matrix(WIDTH / w, WIDTH / w), clip=clip, colorspace=fitz.csGRAY)
    cw, ch, data = pix.width, pix.height, pix.samples

    def count(xs, ys):
        return sum(1 for x in xs for y in ys if data[y * pix.stride + x] < DARK)
    return {'top': count(range(cw), range(STRIP)), 'bottom': count(range(cw), range(ch - STRIP, ch)),
            'left': count(range(STRIP), range(ch)), 'right': count(range(cw - STRIP, cw), range(ch))}


def main():
    receipt, papers = {}, {}
    for card in json.load(open(DECK)):
        for region in (card.get('sourceMaterial') or {}).get('regions', []):
            k = key(card['year'], region)
            if k in receipt:
                continue
            if card['year'] not in papers:
                papers[card['year']] = fitz.open(os.path.join(PAPERS, f"{card['year']}-cl-paper.pdf"))
            ink = edge_ink(papers[card['year']][region['p'] - 1], region['r'])
            receipt[k] = {'edges': {side: n for side, n in ink.items() if n}}
    receipt = dict(sorted(receipt.items()))
    with open(RECEIPT, 'w') as f:
        json.dump(receipt, f, indent=1, ensure_ascii=False)
        f.write('\n')
    faults = [(k, v) for k, v in receipt.items() if v['edges']]
    print(f'{len(receipt)} regions; {len(faults)} with print on an edge')
    for k, v in faults:
        print('  EDGE', k, v['edges'])
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main())
