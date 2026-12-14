#!/usr/bin/env python3
"""Where each photograph sits on Classical Studies Paper X (the photographs booklet of the ten-topic paper).

    python3 scripts/markbank/authoring/clt_photos.py 2020 hl --draw /tmp/x.png     # every cut drawn on its page

Paper X prints one or two photographs to a page, each behind its letter ("B.", "C."), and its questions name them
"Photograph B". A card shows its own photograph: the letter and the picture it labels, and nothing of the other
picture on the page, the page's header or the booklet's credit lines (the credit goes on the card as words).

The cut is measured on the page, never typed: the letter's own printed position, then the picture (the placed image
and the frame drawn round it) that starts beside or under that letter.
"""
import argparse
import os
import re
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SUBJECT = 'classical-studies'
LETTER = re.compile(r'^([A-Z])\.?$')
FILEID = {'hl': 'LC008ALP004EV', 'ol': 'LC008GLP004EV'}


def booklet(year, level):
    return os.path.join(ROOT, 'examiner-reports', SUBJECT, 'papers', f'{year}-{level}-004-paper.pdf')


def _pictures(page):
    """Rectangles of the things to look at on a page: placed images and drawn frames, joined where they overlap."""
    rects = []
    for info in page.get_image_info():
        r = pymupdf.Rect(info['bbox'])
        if r.width > 40 and r.height > 40:
            rects.append(r)
    for d in page.get_drawings():
        r = pymupdf.Rect(d['rect'])
        if r.width > 60 and r.height > 60 and r.width < page.rect.width * 0.98:
            rects.append(r)
    # One picture is often placed as a stack of strips, and its frame is drawn round it: join what overlaps, and
    # join strips that sit exactly on one another with the same left and right edges.
    out = [pymupdf.Rect(r) for r in rects]
    changed = True
    while changed:
        changed = False
        for i in range(len(out)):
            for j in range(i + 1, len(out)):
                a, b = out[i], out[j]
                inter = a & b
                small = min(a.width * a.height, b.width * b.height)
                overlap = (not inter.is_empty) and inter.width * inter.height > 0.5 * small
                stacked = (abs(a.x0 - b.x0) < 2.5 and abs(a.x1 - b.x1) < 2.5
                           and min(abs(a.y1 - b.y0), abs(b.y1 - a.y0)) < 2.5)
                beside = (abs(a.y0 - b.y0) < 2.5 and abs(a.y1 - b.y1) < 2.5
                          and min(abs(a.x1 - b.x0), abs(b.x1 - a.x0)) < 2.5)
                if overlap or stacked or beside:
                    out[i] = a | b
                    del out[j]
                    changed = True
                    break
            if changed:
                break
    return out


def photographs(year, level):
    """{letter: (page number, [x0, y0, x1, y1] as fractions of the page)}; a letter it cannot place is left out."""
    path = booklet(year, level)
    out = {}
    if not os.path.exists(path):
        return out
    for number, page in enumerate(pymupdf.open(path), start=1):
        W, H = page.rect.width, page.rect.height
        labels = []
        image_rects = [pymupdf.Rect(info['bbox']) for info in page.get_image_info()]
        foot_top = H
        for block in page.get_text('dict')['blocks']:
            for ln in block.get('lines', []):
                text = ''.join(s['text'] for s in ln['spans']).replace(' ', ' ').strip()
                if re.fullmatch(r'Page\s+\d+\s+of\s+\d+', text, re.I) and ln['bbox'][1] > 0.85 * H:
                    foot_top = min(foot_top, ln['bbox'][1])
                m = LETTER.match(text)
                bold = any(s['flags'] & 16 or 'bold' in s['font'].lower() for s in ln['spans'] if s['text'].strip())
                if m and (text.endswith('.') or bold) and ln['bbox'][1] < 0.93 * H:
                    # A map can print bold keys A, B, ... over its bitmap. They
                    # are part of that photograph, not later photograph labels.
                    lab = pymupdf.Rect(ln['bbox'])
                    if not text.endswith('.') and any(r.contains(lab) for r in image_rects):
                        continue
                    labels.append((m.group(1), lab))
        pics = _pictures(page)
        taken = []
        for letter, lab in sorted(labels, key=lambda x: (x[1].y0, x[1].x0)):
            best = None
            for r in pics:
                if any(r is t for t in taken):
                    continue
                # The picture starts beside the letter or under it, never above it.
                if r.y1 < lab.y0 or r.y0 < lab.y0 - 0.12 * H:
                    continue
                dx = max(r.x0 - lab.x1, 0, lab.x0 - r.x1)
                dy = max(r.y0 - lab.y1, 0, lab.y0 - r.y1)
                d = dx + dy
                if best is None or d < best[0]:
                    best = (d, r)
            if best is None or best[0] > 0.25 * H or letter in out:
                continue
            r = best[1]
            taken.append(r)
            u = pymupdf.Rect(min(r.x0, lab.x0), min(r.y0, lab.y0), max(r.x1, lab.x1), max(r.y1, lab.y1))
            pad = 5
            following = [other.y0 for name, other in labels if name != letter and other.y0 > lab.y1
                         and other.x1 >= u.x0 - pad and other.x0 <= u.x1 + pad]
            following += [other.y0 for other in pics if other is not r and other.y0 > lab.y1
                          and other.x1 > u.x0 and other.x0 < u.x1]
            bottom = min(u.y1 + pad, foot_top - 2, *(y - 2 for y in following))
            # Side-by-side portraits may have only a few points between their
            # labels and frames. Padding must not admit a strip of the neighbour,
            # and a neighbour beside the label is not a photograph below it.
            neighbours = [other for name, other in labels if name != letter] + [other for other in pics if other is not r]
            beside = [other for other in neighbours if other.y1 > u.y0 and other.y0 < bottom]
            left = max(0, u.x0 - pad, *(other.x1 + 2 for other in beside if other.x1 <= u.x0))
            right = min(W, u.x1 + pad, *(other.x0 - 2 for other in beside if other.x0 >= u.x1))
            box = [left / W, max(0, u.y0 - pad) / H, right / W, bottom / H]
            out[letter] = (number, [round(v, 4) for v in box])
    return out


def draw(year, level, path):
    """Every page of the booklet with each cut drawn on it, for looking at."""
    doc = pymupdf.open(booklet(year, level))
    cuts = photographs(year, level)
    n = len(doc)
    cols = 4
    W, H = 300, 424
    sheet = pymupdf.open()
    page = sheet.new_page(width=W * cols, height=H * ((n + cols - 1) // cols))
    for i in range(n):
        cell = pymupdf.Rect((i % cols) * W, (i // cols) * H, (i % cols + 1) * W, (i // cols + 1) * H)
        page.show_pdf_page(cell, doc, i)
        for letter, (p, box) in cuts.items():
            if p != i + 1:
                continue
            r = pymupdf.Rect(cell.x0 + box[0] * W, cell.y0 + box[1] * H, cell.x0 + box[2] * W, cell.y0 + box[3] * H)
            page.draw_rect(r, color=(0.9, 0.1, 0.1), width=1.5)
            page.insert_text((r.x1 - 16, r.y0 + 14), letter, fontsize=13, color=(0.9, 0.1, 0.1))
    page.get_pixmap(dpi=110).save(path)
    return cuts


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('year', type=int)
    ap.add_argument('level')
    ap.add_argument('--draw')
    a = ap.parse_args()
    cuts = draw(a.year, a.level, a.draw) if a.draw else photographs(a.year, a.level)
    for letter, (p, box) in sorted(cuts.items()):
        print(letter, 'page', p, box)
    sys.exit(0)
