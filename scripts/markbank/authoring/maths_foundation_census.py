#!/usr/bin/env python3
"""Mathematics Foundation booklets, read by where the SEC sets its markers.

    from maths_foundation_census import read_booklet
    parts, texts, pages = read_booklet('paper-trail-corpus/exampapers/2013/LC003BLP130EV.pdf')

The block reader (paper.py) names a part by the ORDER it meets markers in the
text layer. That order is not the printed order in the older Foundation
booklets, and on 14 December 2026 it had mis-keyed 17 of the 29:

- a head lost in a table's text ("Question 9" of 2013 Paper 1 and
  "Question 10" of 2013 Paper 2), so one question's parts were filed under the
  question before it;
- "Question 8A" and "Question 8B" folded into one Question 8 (six booklets),
  which counted eight printed parts as five;
- a marker welded mid-block ("... midpoint of [AB]. (b) P(2, 4) and ...",
  2010 Paper 2 Question 4), so (b) and (c) were never opened and their romans
  were filed under (a);
- the letter "(i)" that follows "(h)" read as a roman under (h) (2011 and 2012);
- a table heading read as a part: "Mass (g)" gave 2019 a Question 7(g),
  "Number of posts (x)" gave 2013 a Question 10(x).

The ledger then reported 35 printed parts with no card and 108 cards citing a
part "the paper does not print", when every one of those 108 citations is the
address on the printed page (each page was rendered and looked at). What each
booklet prints, with the page of every part, is pinned in
tests/fixtures/maths-foundation-census.json (tests/test_maths_foundation_census.py).

What settles each of those is the same thing: POSITION and WEIGHT. The SEC
sets a question head and every part marker in bold, and a marker OPENS its
line: nothing is printed to its left but the head or the letter it sits under.
"Test your expression in (b) above" has words to the left of its bold "(b)";
"Mass (g)" has "Mass". So this reader takes a marker only where a bold
"Question N", "N." or "(x)" opens a printed line, and nothing else. A bare
"(i)" is the LETTER i only where it sits in the column of the "(h)" before it;
everywhere else it is a roman.

Only Mathematics Foundation booklets are read this way
(paper_census.census_maths_reviewed_booklets). No other subject, and no Higher
or Ordinary Mathematics paper, is read by this module.
"""
import re

ROMANS = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii']
LETTERS = 'abcdefghijkl'
# The foot of the page holds the furniture: the "page / running" boxes (y 766
# of 842), the footer line, the 2019 barcode, "This question continues on the
# next page". It also holds asks: the older booklets print parts down to y 792
# (2010 Paper 2 page 5, Question 6(c)(iv)). So a marker is read wherever it is
# printed, and in the foot only a line that opens with a marker (or wraps on
# from one) is kept as a part's wording.
FOOT = 85
NUMBER = re.compile(r'\d{1,2}[AB]?')
MARKER = re.compile(r'\(([a-z]{1,4})\)')
OLD_HEAD = re.compile(r'(\d{1,2})\.')


def _words(page):
    """Printed words as dicts (y, x, x1, t, bold), in no particular order.

    A word is cut at a space. Fragments that touch are one word whatever their
    font: 2018 Paper 1 page 7 sets "(b" in bold and its ")" in the regular
    weight, and the marker is still "(b)". A word is bold when its first
    character is.
    """
    words = []
    for block in page.get_text('rawdict')['blocks']:
        for line in block.get('lines', []):
            if abs(line['dir'][0] - 1) > 1e-3:
                continue                    # a rotated axis title
            for span in line['spans']:
                bold = 'Bold' in span['font'] or bool(span['flags'] & 16)
                word = []
                for ch in span['chars'] + [None]:
                    if ch is None or ch['c'].isspace():
                        if word:
                            words.append({'y': word[0]['origin'][1], 'x': word[0]['bbox'][0],
                                          'x1': word[-1]['bbox'][2], 't': ''.join(c['c'] for c in word),
                                          'bold': bold})
                        word = []
                    else:
                        word.append(ch)
    return words


def _lines(page):
    """The page's printed lines, top to bottom, each left to right."""
    words = sorted(_words(page), key=lambda w: (w['y'], w['x']))
    lines = []
    for w in words:
        if lines and abs(lines[-1][0]['y'] - w['y']) < 2.5:
            lines[-1].append(w)
        else:
            lines.append([w])
    out = []
    for line in lines:
        line.sort(key=lambda w: (w['x'], -len(w['t'])))
        merged = []
        for w in line:
            last = merged[-1] if merged else None
            if last and abs(w['x'] - last['x']) < 0.6 and last['t'].startswith(w['t']):
                # The same word set twice, or a shorter copy under it: 2013
                # Paper 2 page 16 prints "1" and "10" at one x after "Question".
                # The sort put the longer first; it is the one that is kept.
                # (Two different words at one x are a table cell sharing the
                # marker's baseline, and both stay.)
                continue
            if last and -1.0 <= w['x'] - last['x1'] < 0.6 and not last['t'].endswith(')'):
                last['t'] += w['t']         # "(b" + ")"
                last['x1'] = w['x1']
                continue
            merged.append(dict(w))
        out.append(merged)
    return out


def read_booklet(pdf):
    """(parts, texts, pages) for one Foundation booklet.

    parts: a set of (question, letter, roman) keys, shaped as paper.py's are; a
    lettered alternative keeps its printed name ('8A', 'a', None).
    texts: the words printed after each marker, up to the next one.
    pages: the PDF page (from 1) each key's marker is printed on.
    """
    import fitz

    doc = fitz.open(pdf)
    parts, texts, pages, heads = [], {}, {}, []
    q = letter = letter_x = open_key = None
    old_number = 0
    for page_number, page in enumerate(doc, 1):
        foot = page.rect.height - FOOT
        kept_y = None                       # the last foot line kept as wording
        for line in _lines(page):
            i = 0
            while i < len(line):
                w = line[i]
                if not w['bold']:
                    break
                token = w['t']
                if token == 'Question' and i + 1 < len(line) and line[i + 1]['bold'] \
                        and NUMBER.fullmatch(line[i + 1]['t']):
                    name = line[i + 1]['t']
                    q = int(name) if name.isdigit() else name
                    letter = letter_x = None
                    open_key = (q, None, None)
                    heads.append(q)
                    pages.setdefault(open_key, page_number)
                    i += 2
                    continue
                old = OLD_HEAD.fullmatch(token)
                if old and i == 0 and int(old.group(1)) == old_number + 1:
                    # The older booklets head a question "4." at the margin.
                    # Taken only as the next number due, so a bold figure in a
                    # diagram cannot open a question.
                    q = old_number = int(old.group(1))
                    letter = letter_x = None
                    open_key = (q, None, None)
                    heads.append(q)
                    pages.setdefault(open_key, page_number)
                    i += 1
                    continue
                mark = MARKER.fullmatch(token)
                if not mark or q is None:
                    break
                value = mark.group(1)
                letter_i = (value == 'i' and letter == 'h' and letter_x is not None
                            and abs(w['x'] - letter_x) < 4)
                if value in ROMANS and not letter_i:
                    key = (q, letter, value)
                elif len(value) == 1 and value in LETTERS:
                    letter, letter_x = value, w['x']
                    key = (q, letter, None)
                else:
                    break
                if key not in pages or key == (q, None, None):
                    pages.setdefault(key, page_number)
                    if key not in parts:
                        parts.append(key)
                open_key = key
                i += 1
            y = line[0]['y']
            if y > foot and i == 0 and not (kept_y is not None and y - kept_y < 16):
                continue                    # furniture
            if y > foot:
                kept_y = y
            if open_key is not None and i < len(line):
                texts.setdefault(open_key, []).append(' '.join(w['t'] for w in line[i:]))
    keys = set(parts)
    # A question that prints no parts is one ask, as in paper_census: the head
    # is a leaf only when nothing is lettered or numbered beneath it. The
    # umbrella "Question 8" over "Question 8A" and "Question 8B" is neither.
    alternatives = {str(k[0])[:-1] for k in keys if isinstance(k[0], str)}
    for head in heads:
        if not any(k[0] == head for k in keys) and str(head) not in alternatives \
                and ' '.join(texts.get((head, None, None), [])).strip():
            keys.add((head, None, None))
    joined = {k: re.sub(r'\s+', ' ', ' '.join(texts.get(k, []))).strip() for k in keys}
    return keys, joined, {k: pages[k] for k in keys}


def main():
    import argparse
    import glob
    import json
    import os
    ap = argparse.ArgumentParser(description='Print the parts a Foundation booklet prints, with their pages.')
    ap.add_argument('pdf', nargs='*')
    args = ap.parse_args()
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    pdfs = args.pdf
    if not pdfs:
        for path in sorted(glob.glob(os.path.join(root, 'scripts', 'markbank', 'mathematics', 'reviews',
                                                   '*-foundation-*.json'))):
            with open(path, encoding='utf-8') as fh:
                review = json.load(fh)
            pdfs.append(os.path.join(root, 'paper-trail-corpus', 'exampapers', str(review['year']),
                                     review['paperFileid']))
    for pdf in pdfs:
        parts, texts, pages = read_booklet(pdf)
        print(f'{pdf}: {len(parts)} keys')
        for key in sorted(parts, key=lambda k: (pages[k], tuple(str(x) for x in k))):
            print(f'  p{pages[key]:<3} {key}  {texts[key][:90]}')


if __name__ == '__main__':
    main()
