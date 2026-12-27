#!/usr/bin/env python3
"""Every picture a Junior Cycle English card shows must end on white paper (desk, 16 Dec 2026: 2022 HL Q7's
matching table was cut through its last row, "Downshot").

For each source region in scripts/markbank/authored/jc-english.json, and each cut the pictures build adds to a card
at load time (components/MarkBank/cards/pictures/jc-english.json), render the cut from the paper at the size the
app's page pictures are made (1300 px across the page) and count the ink pixels in the outermost three rows and
columns. Writes jc_english_edges.json: one entry per region with its four counts. test/markBankJuniorEnglishPictures
fails when a card shows a region that is not in the receipt, or one whose print runs off an edge (unless it is
listed in LOOKED_AT, a photograph that fills its own cut, seen by eye).

    python3 scripts/markbank/authoring/jc_english_edges.py          # write the receipt
    python3 scripts/markbank/authoring/jc_english_edges.py --check  # print the regions with ink at an edge
"""
import json
import os
import sys

import fitz
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
AUTHORED = os.path.join(ROOT, 'scripts', 'markbank', 'authored', 'jc-english.json')
PICTURES = os.path.join(ROOT, 'components', 'MarkBank', 'cards', 'pictures', 'jc-english.json')
RECEIPT = os.path.join(os.path.dirname(__file__), 'jc_english_edges.json')
ZOOM = 1300 / 595.28
STRIP = 3          # outermost rows and columns looked at
INK = 215          # grey below this is print (a pale table rule included)
LOOKED_AT = {
    '2022-hl-p11-0.1503': 'The complete cartoon border begins in the third row. Both white rows above it are included. A wider cut picks up descenders from the question.',
}


def regions():
    seen = {}
    for card in json.load(open(AUTHORED)):
        year, lv = card['id'].split('-')[2:4]
        for src in ([card['sourceMaterial']] if card.get('sourceMaterial') else []) + (card.get('additionalSourceMaterials') or []):
            for r in src.get('regions') or []:
                seen.setdefault((year, lv, r['p'], tuple(r['r'])), set()).add(card['id'])
    # The pictures build's own cuts ([page, x0, y0, x1, y1, blanks?]) replace or add a source's regions on load.
    if os.path.exists(PICTURES):
        pictures = json.load(open(PICTURES))
        for card_id, entries in pictures.get('cards', {}).items():
            year, lv = card_id.split('-')[2:4]
            for entry in entries:
                for i in entry[1]:
                    cut = pictures['cuts'][i]
                    seen.setdefault((year, lv, cut[0], tuple(cut[1:5])), set()).add(card_id)
    return seen


def edges(page, r):
    w, h = page.rect.width, page.rect.height
    clip = fitz.Rect(r[0] * w, r[1] * h, r[2] * w, r[3] * h)
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip, colorspace=fitz.csGRAY)
    im = Image.frombytes('L', (pix.width, pix.height), pix.samples)
    px, (W, H) = im.load(), im.size

    def ink(xs, ys):
        return sum(1 for x in xs for y in ys if px[x, y] < INK)
    return {'top': ink(range(W), range(STRIP)), 'bottom': ink(range(W), range(H - STRIP, H)),
            'left': ink(range(STRIP), range(H)), 'right': ink(range(W - STRIP, W), range(H))}


def main():
    out, docs, bad = [], {}, []
    for (year, lv, p, r), cards in sorted(regions().items()):
        path = os.path.join(ROOT, 'examiner-reports', 'jc-english', 'papers', f'{year}-{lv}-paper.pdf')
        doc = docs.setdefault(path, fitz.open(path))
        e = edges(doc[p - 1], r)
        key = f'{year}-{lv}-p{p}-{r[1]}'
        out.append({'key': key, 'page': p, 'r': list(r), 'ink': e, 'lookedAt': LOOKED_AT.get(key), 'cards': len(cards)})
        if any(e.values()) and key not in LOOKED_AT:
            bad.append(f'{key} {r} ink at {dict((k, v) for k, v in e.items() if v)}')
    print(f'{len(out)} regions, {len(bad)} with print at an edge')
    for line in bad:
        print('  ' + line)
    if '--check' not in sys.argv:
        with open(RECEIPT, 'w') as f:
            json.dump({'about': __doc__.split('\n\n')[0], 'strip': STRIP, 'ink': INK, 'regions': out}, f, indent=1, ensure_ascii=False)
            f.write('\n')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
