#!/usr/bin/env python3
"""Pictures of the printed Hebrew for Hebrew Studies cards.

    python3 scripts/markbank/authoring/heb_crops.py            # report
    python3 scripts/markbank/authoring/heb_crops.py --write    # PNGs + catalogue

The Hebrew on these papers is vocalised and cantillated, and the text layer
cannot carry it (heb_paper.py), so a card shows the SEC's print of it, as the
Arabic lane shows its Qur'an verses (#557). Two kinds of picture:

  * <question>-passage: the question's passage, from its printed number down
    to the line above its (a). Every (a) and (b) card shows it, and a (c)
    card whose words point at "the passage" does too; a (c) essay on the
    section's theme does not need it and does not get it (CARD-STANDARD 11:
    a card holds only its own question and what it needs).
  * <question>-<letter>-printed: the passage, then the part itself as printed,
    stacked: for a part that prints Hebrew of its own (the three words to
    parse, a term, a phrase), which the typed question cannot carry. The
    picture then stands in for the typed words (includesPrompt), whose Hebrew
    is shown as "…".

Every crop is checked to have paper on all four edges, so it never cuts a
printed line, and to stop above the next printed marker, so it never takes
the neighbouring question.
"""
import argparse
import hashlib
import io
import json
import os
import re
import sys

import pymupdf
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import heb_paper as H                                           # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
FIG_DIR = os.path.join(ROOT, 'public', 'exam-figures', 'hebrew-studies')
MANIFEST = os.path.join(ROOT, 'components', 'MarkBank', 'figures-hebrew-studies.json')
DPI = 200
PAD = 5.0
GAP_PX = 28


def qkey(year, level, a):
    return f'heb-{year}-{level}-{a.section.lower()}-q{a.question}'


def needs_passage(a):
    return a.letter in ('a', 'b') or re.search(r'\bpassage\b|\bPsalm above\b', a.text, re.I)


def _render(page, top, bottom, start):
    """The printed band between two y's, cut on the page's own white rows.

    `top` is the middle of the English line above the band and `bottom` the
    middle of the next marker's line, so the band starts and ends INSIDE a
    neighbour. Rendered, its ink falls into runs separated by white rows; the
    run touching the top is the line above (and its underline: 2018 sets the
    passage under an underlined "OR" with a point to spare), the run touching
    the bottom is the next line, and both are dropped. Line boxes cannot do
    this: a vowel mark under a passage's last line reaches below the box top
    of the "(a)" printed under it (2019 HL page 5). Refused when no white row
    separates a neighbour from the Hebrew."""
    rect = page.rect
    band = pymupdf.Rect(rect.x0 + 30, top, rect.x1 - 30, bottom)
    pix = page.get_pixmap(dpi=DPI, clip=band, colorspace=pymupdf.csGRAY, alpha=False)
    img = Image.frombytes('L', (pix.width, pix.height), pix.samples)
    # The rule under an underlined "OR" (2019) is the line above's, and stands
    # clear of it as a run of its own: a thin horizontal rule ending above the
    # crop's first line is whitened before the runs are read.
    k = DPI / 72
    for d in page.get_drawings():
        r = d['rect']
        if r.height <= 2 and r.y1 <= start and r.y1 > top and r.width < 120:
            img.paste(255, (max(0, int((r.x0 - band.x0) * k) - 2), max(0, int((r.y0 - band.y0) * k) - 2),
                            min(pix.width, int((r.x1 - band.x0) * k) + 3), min(pix.height, int((r.y1 - band.y0) * k) + 3)))
    w, h, smp = img.width, img.height, img.tobytes()
    inked = [any(smp[y * w + x] < 200 for x in range(0, w)) for y in range(h)]
    runs, y = [], 0
    while y < h:
        if inked[y]:
            y0 = y
            while y < h and inked[y]:
                y += 1
            runs.append([y0, y])
        else:
            y += 1
    lower, upper = 0, h
    if runs and runs[0][0] == 0:
        lower = runs[0][1]
        runs = runs[1:]
    if runs and runs[-1][1] == h:
        upper = runs[-1][0]
        runs = runs[:-1]
    if not runs:
        return None, 'nothing printed between the neighbours, or no white row to cut on'
    pad = int(PAD * DPI / 72)
    y0 = max(lower, runs[0][0] - pad)
    y1 = min(upper, runs[-1][1] + pad)
    if inked[y0] or inked[y1 - 1]:
        return None, 'no white row to cut on'
    img = img.crop((0, y0, w, y1))
    if any(img.getpixel((0, yy)) < 200 or img.getpixel((w - 1, yy)) < 200 for yy in range(img.height)):
        return None, 'ink on the left or right edge'
    return img, None


def _image(pix):
    return pix if isinstance(pix, Image.Image) else Image.frombytes('L', (pix.width, pix.height), pix.samples)


def _png(img):
    buf = io.BytesIO()
    # Sixteen greys: the print is black on white, and the palette keeps every
    # mark while taking a third off the scanned 2014 pages.
    img.quantize(16, dither=Image.Dither.NONE).save(buf, format='PNG', optimize=True)
    return buf.getvalue()


def _stack(pixes):
    imgs = [_image(p) for p in pixes]
    w = max(i.width for i in imgs)
    h = sum(i.height for i in imgs) + GAP_PX * (len(imgs) - 1)
    out = Image.new('L', (w, h), 255)
    y = 0
    for i in imgs:
        out.paste(i, (0, y))
        y += i.height + GAP_PX
    return out


def _part_has_hebrew(page, a, stop):
    """Hebrew printed inside the part: text in a Hebrew font, or a picture,
    whose CENTRE falls between the part's first line and the next marker. A
    box test is wrong here: 2014 sets a term's picture a few points above its
    part's own line, so its box reaches into the part above."""
    top = a.region[1] - 2
    if a.hebrew_in_part:
        return True
    for img in page.get_image_info():
        r = pymupdf.Rect(img['bbox'])
        if top <= (r.y0 + r.y1) / 2 < stop:
            return True
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].strip() and (H.HEBREW.search(s['text']) or H.HEBREW_FONT.search(s['font'])):
                    r = pymupdf.Rect(s['bbox'])
                    if top <= (r.y0 + r.y1) / 2 < stop:
                        return True
    return False


def _mid_above(lines, y):
    """The middle of the lowest printed line, English or Hebrew, that ends
    above y. A part's crop starts under the passage's last line, never at the
    question number above the passage (2015 HL Section C Q2(a) repeated the
    whole passage that way)."""
    # By the line's MIDDLE: 2019 sets "Candidates must answer on ONE passage
    # only." with a box reaching two points below the top of the "1." under it.
    above = [l for l in lines if (l.bbox[1] + l.bbox[3]) / 2 < y - 0.5]
    if not above:
        return 40.0
    l = max(above, key=lambda l: (l.bbox[1] + l.bbox[3]) / 2)
    return (l.bbox[1] + l.bbox[3]) / 2


def _mid_of_line_at(lines, y, fallback):
    """The middle of the English line whose top is y (the next marker's line)."""
    for l in lines:
        if l.text != '\x00HEBREW\x00' and abs(l.bbox[1] - y) < 0.6:
            return (l.bbox[1] + l.bbox[3]) / 2
    return fallback


def _foot(page):
    """The top of the page's foot line ("Page 2 of 5"), or the page bottom."""
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            if re.match(r'^(?:Page \d+ of \d+|\d+|OVER\s*→?)$', t) and l['bbox'][1] > page.rect.y1 * 0.85:
                return l['bbox'][1]
    return page.rect.y1 - 20


def crops(year, level):
    """{key: (png bytes, catalogue entry)}, [refusals], {ask ref: {passage, printed}}."""
    P = H.HebPaper(year, level)
    asks = P.asks()
    doc = pymupdf.open(P.path)
    out, refused, binding = {}, [], {}
    lv = H.LEVELS[level]
    attribution = f'SEC Leaving Certificate Hebrew Studies {year} {lv} Level examination paper — © State Examinations Commission'
    try:
        passages, tried = {}, set()
        for a in asks:
            k = qkey(year, level, a)
            if k in tried:
                continue
            tried.add(k)
            if not a.passage or a.passage[2] is None:
                refused.append((a.ref, 'the passage is not on one page with its (a)'))
                continue
            page = doc[a.passage[0] - 1]
            lines = H.page_lines(page, a.passage[0])
            pix, why = _render(page, _mid_above(lines, a.passage[1]),
                               _mid_of_line_at(lines, a.passage[2], a.passage[2] - 0.5), a.passage[1])
            if why:
                refused.append((f'Section {a.section} Q{a.question} passage', why))
                continue
            passages[k] = pix
            ref = f'{year} {level.upper()} Section {a.section} Q{a.question}'
            png = _png(_image(pix))
            out[f'{k}-passage'] = (png, {
                'src': f'/exam-figures/hebrew-studies/{k}-passage.png',
                'md5': hashlib.md5(png).hexdigest(),
                'alt': (f'The Hebrew passage printed for {ref}, exactly as the examination set it, '
                        'vocalised and with its cantillation marks.'),
                'attribution': attribution,
            })
        for a in asks:
            k = qkey(year, level, a)
            page = doc[a.page - 1]
            stop = a.region[2]
            if stop is None:
                stop = _foot(page)
            entry = {'passage': None, 'printed': None}
            if _part_has_hebrew(page, a, stop):
                if k not in passages:
                    refused.append((a.ref, 'no passage picture to stack the printed part under'))
                    continue
                lines = H.page_lines(page, a.page)
                part, why = _render(page, _mid_above(lines, a.region[1]),
                                    _mid_of_line_at(lines, stop, stop - 0.5), a.region[1])
                if why:
                    refused.append((a.ref, f'printed part: {why}'))
                    continue
                png = _png(_stack([passages[k], part]))
                key = f'{k}-{a.letter}-printed'
                ref = f'{year} {level.upper()} {a.ref}'
                out[key] = (png, {
                    'src': f'/exam-figures/hebrew-studies/{key}.png',
                    'md5': hashlib.md5(png).hexdigest(),
                    'alt': (f'The Hebrew passage printed for {ref.rsplit("(", 1)[0]}, and below it part '
                            f'({a.letter}) exactly as the examination set it: "{a.text}", where "…" stands '
                            'for the Hebrew the part prints, shown in the picture.'),
                    'attribution': attribution,
                })
                entry['printed'] = key
            elif needs_passage(a) and k in passages:
                entry['passage'] = f'{k}-passage'
            binding[(a.section, a.question, a.letter)] = entry
    finally:
        doc.close()
    return out, refused, binding


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    manifest = {}
    total_bytes, n_refused = 0, 0
    for y, l in H.sittings():
        got, refused, binding = crops(y, l)
        n_refused += len(refused)
        printed = sum(1 for e in binding.values() if e['printed'])
        shown = sum(1 for e in binding.values() if e['passage'])
        size = sum(len(png) for png, _ in got.values())
        total_bytes += size
        print(f'{y} {l.upper()}: {len(got)} pictures ({size // 1024} KB); cards: {printed} printed part, '
              f'{shown} passage, {len(binding) - printed - shown} words only; {len(refused)} refused')
        for ref, why in refused:
            print(f'   REFUSED {ref}: {why}')
        for key, (png, entry) in got.items():
            manifest[key] = entry
            if args.write:
                os.makedirs(FIG_DIR, exist_ok=True)
                with open(os.path.join(FIG_DIR, f'{key}.png'), 'wb') as fh:
                    fh.write(png)
    print(f'{len(manifest)} pictures, {total_bytes // 1024} KB, {n_refused} refused')
    if args.write:
        with open(MANIFEST, 'w') as fh:
            fh.write(json.dumps(dict(sorted(manifest.items())), ensure_ascii=False, indent=1) + '\n')
        print(f'-> {MANIFEST}')
    return 1 if n_refused else 0


if __name__ == '__main__':
    sys.exit(main())
