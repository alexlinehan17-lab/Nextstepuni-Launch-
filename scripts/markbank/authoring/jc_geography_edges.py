#!/usr/bin/env python3
"""No Geography source picture is cut through its own print (desk, 16 Dec 2026).

A chart, table or drawing must end on white paper with its last line whole. For every source a Geography card shows,
this cuts the region out of the page it comes from (the paper, or the map or legend sheet printed beside it, at the
picture sheets' scale, 1300 pixels across) and counts the dark pixels in the outermost few rows and columns. A region
with print on an edge is listed. A photograph or a cut of the Ordnance Survey map fills its crop by nature: that is
fine once looked at, and its source carries `"fills": true` in the sitting file. The result is written to
jc-geography-sittings/edges.json, which test/markBankJuniorGeography.test.ts pins to the deck: every region a card
shows must be there, clean or a picture that fills its crop, so a later year cannot bring a cut-through picture back.

    python3 scripts/markbank/authoring/jc_geography_edges.py        # measure, write the receipt, list the faults
"""
import json
import os
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jc_geography_cards as G                                     # noqa: E402
import jc_geography_paper as P                                     # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-geography.json')
SITTINGS = os.path.join(HERE, 'jc-geography-sittings')
WIDTH = 1300   # the picture sheets' width in pixels
RECEIPT = os.path.join(SITTINGS, 'edges.json')
STRIP = 3      # outermost pixels looked at on each side
DARK = 235     # a pixel darker than this (0-255 grey) is print or shading, not white paper


def key(year, sheet, region):
    return f"{year} {sheet or 'Paper'} p{region['p']} " + ','.join(f'{v:.4f}' for v in region['r'])


def edge_ink(page, r):
    w, h = page.rect.width, page.rect.height
    clip = fitz.Rect(r[0] * w, r[1] * h, r[2] * w, r[3] * h) & page.rect
    pix = page.get_pixmap(matrix=fitz.Matrix(WIDTH / w, WIDTH / w), clip=clip, colorspace=fitz.csGRAY)
    cw, ch, data = pix.width, pix.height, pix.samples

    def count(xs, ys):
        return sum(1 for x in xs for y in ys if data[y * pix.stride + x] < DARK)
    return {'top': count(range(cw), range(STRIP)), 'bottom': count(range(cw), range(ch - STRIP, ch)),
            'left': count(range(STRIP), range(ch)), 'right': count(range(cw - STRIP, cw), range(ch))}


def sittings():
    for name in sorted(os.listdir(SITTINGS)):
        if name[:4].isdigit() and name.endswith('.json'):
            yield int(name[:4]), json.load(open(os.path.join(SITTINGS, name)))


def fills_by_key():
    """Sources marked `fills` (a photograph or a map cut that fills its crop, looked at) in the sitting files, keyed
    the way the deck records their regions (the cards script's own conversion)."""
    out = set()
    for year, sitting in sittings():
        pools = [sitting.get('sources') or {}] + [q.get('sources') or {} for q in sitting['questions'].values()]
        for src in [s for pool in pools for s in pool.values()]:
            if src.get('fills') and src.get('box'):
                sm = G.source_material(year, src, sitting.get('sheets') or {})
                for region in sm['regions']:
                    out.add(key(year, src.get('sheet'), region))
    return out


def main():
    deck = json.load(open(DECK))
    sheets = {year: sitting.get('sheets') or {} for year, sitting in sittings()}
    fills = fills_by_key()
    receipt, docs = {}, {}
    for card in deck:
        # Every attached source, the second and third ones too (a second source is cut the same way).
        sources = [card.get('sourceMaterial') or {}] + list(card.get('additionalSourceMaterials') or [])
        for source in sources:
            sheet = source.get('sourceLabel')
            for region in source.get('regions', []):
                k = key(card['year'], sheet, region)
                if k in receipt:
                    continue
                fileid = sheets[card['year']][sheet] if sheet else None
                # A sheet printed as a picture (2023's map, JC005CLP003EV.jpg) carries its extension; fitz opens it too.
                path = (os.path.join(G.CORPUS, str(card['year']), fileid if os.path.splitext(fileid)[1] else f'{fileid}.pdf') if sheet
                        else P.paper_path(card['year']))
                if path not in docs:
                    docs[path] = fitz.open(path)
                ink = edge_ink(docs[path][region['p'] - 1], region['r'])
                receipt[k] = {'edges': {side: n for side, n in ink.items() if n}, 'fills': k in fills}
    receipt = dict(sorted(receipt.items()))
    with open(RECEIPT, 'w') as f:
        json.dump(receipt, f, indent=1, ensure_ascii=False)
        f.write('\n')
    faults = [(k, v) for k, v in receipt.items() if v['edges'] and not v['fills']]
    looked = [k for k, v in receipt.items() if v['edges'] and v['fills']]
    print(f'{len(receipt)} regions; {len(faults)} with print on an edge; {len(looked)} pictures that fill their crop')
    for k, v in faults:
        print('  EDGE', k, v['edges'])
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main())
