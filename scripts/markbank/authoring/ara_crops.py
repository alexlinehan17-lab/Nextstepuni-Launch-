#!/usr/bin/env python3
"""The printed line of every Arabic vowelling ask, cropped from the paper.

    python3 scripts/markbank/authoring/ara_crops.py 2025 hl [--write]
    python3 scripts/markbank/authoring/ara_crops.py --all [--write]

A vowelling ask ("اضبط بالشكل آخر ما تحته خط ..." — set the vowel on the last
letter of what is UNDERLINED, and give the reason) is answered about one word
of a printed sentence, and the paper says which word only by underlining it.
The text layer carries no underline, so a card that types the sentence cannot
say which word is asked (coordinator ruling, 29 Nov 2026). The card keeps its
typed text and gains a crop of the printed line, the underline exactly as the
SEC drew it (questionFigureKey, questionFigureIncludesPrompt false).

The line is found by its printed part letter and its own words (the ask text
ara_paper lifts from the same text layer); the crop is that line's ink with a
few points of margin — enough for the underline, which the SEC draws as a thin
rule just under the baseline, and never as far as the line above or below.
Each crop's alt text quotes the printed line and names the underlined word,
read off the page as the glyphs that stand over the drawn rule.
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

import pymupdf                                                # noqa: E402
import ara_text                                               # noqa: E402
from ara_paper import AraPaper, LETTERS                       # noqa: E402

FIG_DIR = os.path.join(ROOT, 'public', 'exam-figures', 'arabic')
MANIFEST = os.path.join(ROOT, 'components', 'MarkBank', 'figures-arabic.json')
UNDERLINED = ('تحته خط', 'تحتها خط')
LEVEL_TITLE = {'hl': 'Higher', 'ol': 'Ordinary'}
DPI = 220
# Measured over all 60 vowelling lines 2021-2026: no gap inside a printed sentence
# is wider than 38 pt (the tab after "(ب)" in 2021 Higher), and none before the
# tariff narrower than 96 pt (2026 Ordinary).
GAP_PT = 60.0
TARIFF = re.compile(r'[()]\s*[٠-٩0-9]{1,3}\s*(?:درجة|درجات)\s*[()]')
PAD_X, PAD_TOP, PAD_BOTTOM = 6.0, 3.0, 5.0


def key_for(year, level, question, letter):
    return f'ara-{year}-{level}-q{question}-{letter}-line'


def vowelling_asks(P):
    """(ask, stem) for every lettered ask under a stem that names an underline."""
    stems = {a.question: a.text for a in P.asks if a.letter is None}
    return [(a, stems[a.question]) for a in P.leaves
            if a.letter and any(u in stems.get(a.question, '') for u in UNDERLINED)]


def _rules(page):
    out = []
    for dr in page.get_drawings():
        for it in dr['items']:
            if it[0] == 're':
                r = pymupdf.Rect(it[1])
                if r.height < 1.5 and r.width > 3:
                    out.append(r)
            elif it[0] == 'l' and abs(it[1].y - it[2].y) < 0.5:
                out.append(pymupdf.Rect(min(it[1].x, it[2].x), it[1].y - 0.2,
                                        max(it[1].x, it[2].x), it[1].y + 0.2))
    return out


def crop(P, ask):
    """(png bytes, the printed line, the underlined words, the clip) or a refusal string."""
    doc = pymupdf.open(P.path)
    try:
        page = doc[ask.page - 1]
        if page.rotation:
            return 'the page is rotated'
        lines = ara_text.page_lines(page)
        want = f'({ask.arabic_letter})'
        hits = [i for i, l in enumerate(lines)
                if l['text'].startswith(want) and ask.text[:12] in l['text']]
        if len(hits) != 1:
            return f'{len(hits)} printed lines open with {want} and the ask\'s words'
        i = hits[0]
        group = [lines[i]]
        # A sentence that wraps: the next line belongs to it only where it sits
        # right under it (a wrapped line, not the tariff or the page foot below)
        # and is not the next part.
        while i + len(group) < len(lines):
            prev, nxt = group[-1], lines[i + len(group)]
            height = prev['bbox'][3] - prev['bbox'][1]
            if (re.match(r'^\((أ|ا|ب|ج|د|هـ|ه)\)', nxt['text'])
                    or nxt['bbox'][1] - prev['bbox'][3] > 0.6 * height
                    or TARIFF.search(nxt['text']) or not any(ara_text.is_arabic(c) for c in nxt['text'])):
                break
            group.append(nxt)
        # The question's tariff, "(١٥ درجة)", is set on the last part's baseline at
        # the far left of the measure; it is the question's, not this part's, and
        # it would shrink the sentence to a sliver at phone width. Cut the line at
        # the wide gap before it, measured on the page's own word boxes.
        y0 = min(l['bbox'][1] for l in group); y1 = max(l['bbox'][3] for l in group)
        x1 = max(l['bbox'][2] for l in group)
        # A "word" of brackets alone can span the measure (2025 Ordinary pairs the
        # "(" of "(ه)" with the tariff's ")"), so only words with a letter or digit count.
        words = sorted((w for w in page.get_text('words')
                        if y0 - 1 <= (w[1] + w[3]) / 2 <= y1 + 1
                        and any(ch.isalnum() for ch in w[4])), key=lambda w: -w[2])
        kept = []
        for w in words:
            if kept and kept[-1][0] - w[2] > GAP_PT:
                break
            kept.append(w)
        x0 = min(w[0] for w in kept) if kept else min(l['bbox'][0] for l in group)
        # A separate punctuation word can stand just left of the last Arabic
        # word (2016 Higher Q11(a): the question mark after الدراجة). Keep it,
        # while still rejecting the measure-wide bracket boxes described above.
        ending = [w for w in page.get_text('words')
                  if y0 - 1 <= (w[1] + w[3]) / 2 <= y1 + 1
                  and not any(ch.isalnum() for ch in w[4])
                  and w[2] - w[0] < GAP_PT
                  and -1 <= x0 - w[2] < GAP_PT]
        if ending:
            x0 = min(x0, min(w[0] for w in ending))
        above = max((l['bbox'][3] for l in lines if l['bbox'][3] <= y0 + 0.5), default=0)
        below = min((l['bbox'][1] for l in lines if l['bbox'][1] >= y1 - 0.5), default=page.rect.y1)
        clip = pymupdf.Rect(x0 - PAD_X, max(y0 - PAD_TOP, above + 0.5),
                            x1 + PAD_X, min(y1 + PAD_BOTTOM, below - 0.5))
        rules = [r for r in _rules(page) if clip.y0 <= r.y0 <= clip.y1 and clip.x0 <= r.x0 and r.x1 <= clip.x1]
        if not rules:
            return 'no underline is drawn under the line'
        words = []
        for r in rules:
            under = [l['text'] for l in ara_text.page_lines(page, clip=(r.x0 - 1, r.x1 + 1))
                     if y0 - 1 <= (l['bbox'][1] + l['bbox'][3]) / 2 <= y1 + 1]
            if len(under) != 1:
                return f'the underline at x {r.x0:.0f}-{r.x1:.0f} stands under {len(under)} lines'
            words.append(under[0])
        pix = page.get_pixmap(dpi=DPI, clip=clip, alpha=False)
        # Some detached hamzas rise above the text layer's logical box (2016
        # Ordinary Q12(e)). Widen only a top edge that actually cuts ink, and
        # never cross the midpoint of the space to the preceding line.
        top_limit = max(page.rect.y0, y0 - 12, (above + y0) / 2)
        while any(pix.samples[x * pix.n] < 200 for x in range(pix.width)) and clip.y0 > top_limit:
            clip.y0 = max(top_limit, clip.y0 - 1)
            pix = page.get_pixmap(dpi=DPI, clip=clip, alpha=False)
        # A cropped question mark still looks almost plausible. Require paper
        # at every edge so a missing fragment cannot silently reach a card.
        w, h, n = pix.width, pix.height, pix.n
        edges = {'top': [(x, 0) for x in range(w)], 'bottom': [(x, h - 1) for x in range(w)],
                 'left': [(0, y) for y in range(h)], 'right': [(w - 1, y) for y in range(h)]}
        pixels = pix.samples
        for side, points in edges.items():
            if any(pixels[(y * w + x) * n] < 200 for x, y in points):
                return f'ink on the crop\'s {side} edge'
        png = pix.tobytes('png')
        # What the crop shows: the line without the question's tariff, which it cuts off.
        line = TARIFF.sub('', ' '.join(l['text'] for l in group)).strip()
        words = [w.strip(' ٬،.؟?!:') for w in words]
        return png, line, words, clip
    finally:
        doc.close()


# A literature ask that quotes a vowelled Qur'an verse: the text layer cannot carry the verse (its
# marks come apart and out of order, and a ligature is left unnamed), so the card shows the SEC's
# print of the whole question in place of its typed words (Alex, 8 December 2026: "Show the three
# arabic Qur'an verses as a picture of the printed paper"). Named, not detected. Each entry
# says whether the crop also takes the unlabelled line printed just above the ask: in 2019
# Ordinary that line ("أكتب ما يقارب ٧٠ كلمة عن كل من السؤالين (٧) و (٨) ...") sets the
# length for Q7 and Q8 alike and belongs to no other question.
PRINTED_QUESTIONS = {
    (2019, 'ol', 7, None): {'lead_in': True},
    (2022, 'ol', 7, 'a'): {'lead_in': False},
    (2023, 'ol', 7, 'a'): {'lead_in': False},
}
LABEL = re.compile(r'^[٠-٩]+\s*(?:\.|\()')
QUESTION_PAD = 6.0


def question_key(year, level, question, letter):
    return f'ara-{year}-{level}-q{question}' + (f'-{letter}' if letter else '') + '-printed'


def verse_elided(text):
    """The ask's words with the quoted verse left out ("…"): what a line of text can carry
    without the damage. Quoted between straight quotes (2022, 2023), or set after the
    colon up to its verse number (2019)."""
    if text.count('"') == 2:
        return re.sub(r'"[^"]*"', '"…"', text, count=1)
    m = re.match(r'^(.*?:)\s*.*?(\s*﴿[^﴾]*﴾)?\s*$', text)
    return (m.group(1) + ' …' + (m.group(2) or '')) if m else None


def question_crop(P, ask, lead_in):
    """(png bytes, the lead-in's words or None) of the whole printed ask, or a refusal string.

    The crop runs from the ask's first line (or the lead-in above it) to its last, stopping
    before the next labelled question, a line holding only the tariff, or the page foot. A
    tariff printed on the ask's own last line ("(٣٥ درجة)", 2022) is the ask's own and stays;
    one standing on a line of its own is left out, as the picture cutter drops a strip that
    holds only a marks total (#539)."""
    doc = pymupdf.open(P.path)
    try:
        page = doc[ask.page - 1]
        if page.rotation:
            return 'the page is rotated'
        lines = ara_text.page_lines(page)
        hits = [i for i, l in enumerate(lines) if LABEL.match(l['text']) and ask.text[:12] in l['text']]
        if len(hits) != 1:
            return f'{len(hits)} labelled printed lines carry the ask\'s words'
        first = hits[0]
        last = first
        while last + 1 < len(lines):
            nxt = lines[last + 1]['text'].strip()
            if (LABEL.match(nxt) or TARIFF.fullmatch(nxt) or TARIFF.sub('', nxt).strip() == ''
                    or not any(ara_text.is_arabic(c) for c in nxt)):
                break
            last += 1
        if lead_in:
            if first == 0 or LABEL.match(lines[first - 1]['text']):
                return 'no unlabelled line stands above the ask'
            first -= 1
        group = lines[first:last + 1]
        y0 = min(l['bbox'][1] for l in group); y1 = max(l['bbox'][3] for l in group)
        x0 = min(l['bbox'][0] for l in group); x1 = max(l['bbox'][2] for l in group)
        above = lines[first - 1]['bbox'][3] if first > 0 else page.rect.y0
        below = lines[last + 1]['bbox'][1] if last + 1 < len(lines) else page.rect.y1
        clip = pymupdf.Rect(x0 - QUESTION_PAD, max(y0 - QUESTION_PAD, (above + y0) / 2),
                            x1 + QUESTION_PAD, min(y1 + QUESTION_PAD, (y1 + below) / 2))
        pix = page.get_pixmap(dpi=DPI, clip=clip, alpha=False)
        # The vowel marks stand above and below the line boxes: every edge of the crop must be paper.
        w, h, n = pix.width, pix.height, pix.n
        edges = {'top': [(x, 0) for x in range(w)], 'bottom': [(x, h - 1) for x in range(w)],
                 'left': [(0, y) for y in range(h)], 'right': [(w - 1, y) for y in range(h)]}
        for side, points in edges.items():
            if any(pix.samples[(y * w + x) * n] < 200 for x, y in points):
                return f'ink on the crop\'s {side} edge'
        return pix.tobytes('png'), (lines[first]['text'].strip() if lead_in else None)
    finally:
        doc.close()


# An Ordinary Q10 ask offers three endings of one word, "(التلميذُ - التلميذَ - التلميذِ)", and
# the text layer drops the endings that tell them apart, so typed they can read alike. The card
# shows the printed line, the three choices exactly as the examination set them (Alex, 8 December
# 2026: "Yes" to showing all twelve "with a picture of the printed line"). Named, not detected.
CHOICE_LINES = frozenset(
    [(2017, 'ol', 10, x) for x in 'be']
    + [(y, 'ol', 10, x) for y in (2018, 2019) for x in 'abcde'])
CHOICES_AT_END = re.compile(r'\s*\([^()]*\)?\s*$')


def choices_elided(text):
    """The part's words with its bracketed choices left out ("(…)"), and any vowel mark the
    reader set on a dot of the blank dropped: what typed text can carry of a Q10 line."""
    text = re.sub(r'(?<=[.…])[\u064b-\u0652]+', '', text)
    return CHOICES_AT_END.sub(' (…)', text, count=1)


def choices_key(year, level, question, letter):
    return f'ara-{year}-{level}-q{question}-{letter}-choices'


def choice_line_crop(P, ask):
    """(png bytes) of the three printed choices of one Q10 part, or a refusal string.

    The paper sets the choices at the left of the measure, apart from the sentence by a tab
    (141 to 243 pt in 2017-2019, where no other gap on the line passes 20 pt). The sentence
    is typed on the card; cropped alone, the choices print large enough on a phone for their
    final vowels to be read, which a crop of the whole measure is not."""
    doc = pymupdf.open(P.path)
    try:
        page = doc[ask.page - 1]
        if page.rotation:
            return 'the page is rotated'
        lines = ara_text.page_lines(page)
        want = f'({ask.arabic_letter})'
        hits = [i for i, l in enumerate(lines)
                if l['text'].startswith(want) and ask.text.strip(') ')[:10] in l['text']]
        if len(hits) != 1:
            return f'{len(hits)} printed lines open with {want} and the ask\'s words'
        i = hits[0]
        line = lines[i]
        if TARIFF.search(line['text']):
            return 'the tariff is printed on the line'
        y0, y1 = line['bbox'][1], line['bbox'][3]
        words = sorted((w for w in page.get_text('words') if y0 - 1 <= (w[1] + w[3]) / 2 <= y1 + 1),
                       key=lambda w: -w[2])
        gaps = sorted(((words[k][0] - words[k + 1][2], k) for k in range(len(words) - 1)), reverse=True)
        if len(gaps) < 2 or gaps[0][0] < GAP_PT or gaps[1][0] > 40:
            return 'no single wide gap sets the choices apart from the sentence'
        left = words[gaps[0][1] + 1:]
        above = lines[i - 1]['bbox'][3] if i > 0 else page.rect.y0
        below = lines[i + 1]['bbox'][1] if i + 1 < len(lines) else page.rect.y1
        clip = pymupdf.Rect(min(w[0] for w in left) - QUESTION_PAD, max(y0 - QUESTION_PAD, (above + y0) / 2),
                            max(w[2] for w in left) + QUESTION_PAD, min(y1 + QUESTION_PAD, (y1 + below) / 2))
        pix = page.get_pixmap(dpi=DPI, clip=clip, alpha=False)
        w, h, n = pix.width, pix.height, pix.n
        edges = {'top': [(x, 0) for x in range(w)], 'bottom': [(x, h - 1) for x in range(w)],
                 'left': [(0, y) for y in range(h)], 'right': [(w - 1, y) for y in range(h)]}
        for side, points in edges.items():
            if any(pix.samples[(y * w + x) * n] < 200 for x, y in points):
                return f'ink on the crop\'s {side} edge'
        return pix.tobytes('png')
    finally:
        doc.close()


def choice_line_entries(write=False):
    out, refused = {}, []
    for (year, level, question, letter) in sorted(CHOICE_LINES):
        P = AraPaper(year, level)
        asks = [a for a in P.leaves if a.question == question and a.letter == letter]
        ref = f'{year} {level.upper()} Q{question}({letter})'
        if len(asks) != 1:
            refused.append((ref, f'{len(asks)} asks read'))
            continue
        got = choice_line_crop(P, asks[0])
        if isinstance(got, str):
            refused.append((ref, got))
            continue
        words = f'({asks[0].arabic_letter}) ' + choices_elided(asks[0].text.strip(') '))
        if '\ufffd' in words:
            refused.append((ref, 'the line\'s own words do not read clean'))
            continue
        key = choices_key(year, level, question, letter)
        if write:
            os.makedirs(FIG_DIR, exist_ok=True)
            with open(os.path.join(FIG_DIR, f'{key}.png'), 'wb') as fh:
                fh.write(got)
        out[key] = {
            'src': f'/exam-figures/arabic/{key}.png',
            'md5': hashlib.md5(got).hexdigest(),
            'alt': (f'The three choices of {ref}, exactly as the examination printed them for the '
                    f'line "{words}": the same word with three different final vowels.'),
            'attribution': (f'SEC Leaving Certificate Arabic {year} {LEVEL_TITLE[level]} Level '
                            f'examination paper — © State Examinations Commission'),
        }
    return out, refused


# A scheme cell that is a PICTURE in the scheme's own file: 2021 Ordinary sets the lists of
# Q7(ب) and Q7(ج), with the three rows under each, as pasted images (pp5-6), so nothing in the
# cell can be lifted as words. The card shows the cell as the SEC printed it, with the marking
# scheme (a solution crop, as German 2014 Ordinary's model answer is shown). Named, not
# detected; `rows` is the three row names read on the picture (14 Dec 2026), which the marks
# column beside it prices in type (20, 10, 5 and the total they make).
SCHEME_PICTURES = {
    (2021, 'ol', 7, 'b'): {'rows': ('Communication and Content',
                                    'Knowledge and Application of Language',
                                    'Accuracy of Language')},
    (2021, 'ol', 7, 'c'): {'rows': ('Communication and Content',
                                    'Knowledge and Application of Language',
                                    'Accuracy of Language')},
}


def scheme_key(year, level, question, letter):
    return f'ara-{year}-{level}-q{question}' + (f'-{letter}' if letter else '') + '-scheme'


def scheme_picture_crop(year, level, question, letter):
    """PNG bytes of the answer cell of the ask's row in the scheme, or a refusal string.

    The cell is found by the table's own rules (ara_grid): the ask's row, the column left of the
    marks. It must hold a picture and no type, and the crop is drawn in to the picture's ink."""
    import ara_grid
    G = ara_grid.AraGrid(year, level)
    block = next((b for b in G.blocks if b.key == (question, letter)), None)
    if block is None or len(block.pages) != 1:
        return 'the ask\'s row was not found on one page of the scheme'
    if block.answer:
        return 'the cell holds type, not only a picture'
    pno = block.pages[0]
    doc = pymupdf.open(G.path)
    try:
        page = doc[pno - 1]
        y0, y1 = block.spans[pno]
        own = [cols for cols, rows in ara_grid.tables(page) if rows[0] - 2 <= y0 and y1 <= rows[-1] + 2]
        if not own or len(own[0]) < 4:
            return 'the table\'s columns were not found'
        cols = own[0]
        cell = pymupdf.Rect(cols[-4] + 1.5, y0 + 1.5, cols[-3] - 1.5, y1 - 1.5)
        mat = page.rotation_matrix
        if not any((pymupdf.Rect(i['bbox']) * mat).intersects(cell) for i in page.get_image_info()):
            return 'no picture stands in the cell'
        pix = page.get_pixmap(dpi=DPI, clip=cell, alpha=False)
        w, h, n = pix.width, pix.height, pix.n
        rows = [any(pix.samples[(y * w + x) * n] < 200 for x in range(w)) for y in range(h)]
        colsink = [any(pix.samples[(y * w + x) * n] < 200 for y in range(0, h, 2)) for x in range(w)]
        if not any(rows):
            return 'the cell is blank'
        k = DPI / 72.0
        top, bottom = rows.index(True), h - 1 - rows[::-1].index(True)
        left, right = colsink.index(True), w - 1 - colsink[::-1].index(True)
        pad = 5.0
        clip = pymupdf.Rect(max(cell.x0, cell.x0 + left / k - pad), max(cell.y0, cell.y0 + top / k - pad),
                            min(cell.x1, cell.x0 + right / k + pad), min(cell.y1, cell.y0 + bottom / k + pad))
        return page.get_pixmap(dpi=DPI, clip=clip, alpha=False).tobytes('png'), pno
    finally:
        doc.close()


def scheme_picture_entries(write=False):
    out, refused = {}, []
    for (year, level, question, letter) in sorted(SCHEME_PICTURES):
        ref = f'{year} {level.upper()} Q{question}' + (f'({letter})' if letter else '')
        got = scheme_picture_crop(year, level, question, letter)
        if isinstance(got, str):
            refused.append((ref, got))
            continue
        png, pno = got
        key = scheme_key(year, level, question, letter)
        if write:
            os.makedirs(FIG_DIR, exist_ok=True)
            with open(os.path.join(FIG_DIR, f'{key}.png'), 'wb') as fh:
                fh.write(png)
        out[key] = {
            'src': f'/exam-figures/arabic/{key}.png',
            'md5': hashlib.md5(png).hexdigest(),
            'alt': (f'The marking scheme\u2019s printed cell for {ref}: its list in Arabic, headed '
                    f'"تجدر الإشارة إلى:", over the three rows it marks on, '
                    f'{", ".join(SCHEME_PICTURES[(year, level, question, letter)]["rows"])}, cropped from '
                    f'page {pno} of the scheme as the State Examinations Commission set it.'),
            'attribution': (f'SEC Leaving Certificate Arabic {year} {LEVEL_TITLE[level]} Level '
                            f'marking scheme — © State Examinations Commission'),
            'solution': True,
        }
    return out, refused


def question_entries(write=False):
    out, refused = {}, []
    for (year, level, question, letter), how in PRINTED_QUESTIONS.items():
        P = AraPaper(year, level)
        asks = [a for a in P.leaves if a.question == question and a.letter == letter]
        ref = f'{year} {level.upper()} Q{question}' + (f'({letter})' if letter else '')
        if len(asks) != 1:
            refused.append((ref, f'{len(asks)} asks read'))
            continue
        got = question_crop(P, asks[0], how['lead_in'])
        if isinstance(got, str):
            refused.append((ref, got))
            continue
        png, lead = got
        words = verse_elided(asks[0].text)
        if (lead and '\ufffd' in lead) or not words or '\ufffd' in words:
            refused.append((ref, 'the ask\'s own words do not read clean around the verse'))
            continue
        key = question_key(year, level, question, letter)
        if write:
            os.makedirs(FIG_DIR, exist_ok=True)
            with open(os.path.join(FIG_DIR, f'{key}.png'), 'wb') as fh:
                fh.write(png)
        out[key] = {
            'src': f'/exam-figures/arabic/{key}.png',
            'md5': hashlib.md5(png).hexdigest(),
            'alt': (f'The printed question {ref}, exactly as the examination set it'
                    + (f', under the line printed above it, "{lead}"' if lead else '')
                    + f': "{words}", where "…" stands for the vowelled Qur’an verse it quotes, '
                      'printed in full.'),
            'attribution': (f'SEC Leaving Certificate Arabic {year} {LEVEL_TITLE[level]} Level '
                            f'examination paper — © State Examinations Commission'),
        }
    return out, refused


def entries(year, level, write=False):
    P = AraPaper(year, level)
    out, refused = {}, []
    for ask, _stem in vowelling_asks(P):
        got = crop(P, ask)
        ref = f'{year} {level.upper()} Q{ask.question}({ask.letter})'
        if isinstance(got, str):
            refused.append((ref, got))
            continue
        png, line, words, _clip = got
        key = key_for(year, level, ask.question, ask.letter)
        rel = f'/exam-figures/arabic/{key}.png'
        if write:
            os.makedirs(FIG_DIR, exist_ok=True)
            with open(os.path.join(FIG_DIR, f'{key}.png'), 'wb') as fh:
                fh.write(png)
        underlined = ' and '.join(f'"{w}"' for w in words)
        out[key] = {
            'src': rel,
            'md5': hashlib.md5(png).hexdigest(),
            'alt': (f'The printed line of {ref}, exactly as the examination set it: "{line}". '
                    f'The paper underlines {underlined}.'),
            'attribution': (f'SEC Leaving Certificate Arabic {year} {LEVEL_TITLE[level]} Level '
                            f'examination paper — © State Examinations Commission'),
        }
    return out, refused


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('year', nargs='?', type=int)
    ap.add_argument('level', nargs='?')
    ap.add_argument('--all', action='store_true', help='every sitting 2021-2026')
    ap.add_argument('--questions', action='store_true',
                    help='the whole printed asks named in PRINTED_QUESTIONS (the Qur’an verses)')
    ap.add_argument('--choice-lines', action='store_true',
                    help='the printed line of each Ordinary Q10 part named in CHOICE_LINES')
    ap.add_argument('--scheme-pictures', action='store_true',
                    help='the scheme cells named in SCHEME_PICTURES (a picture in the scheme\'s own file)')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    if args.questions or args.choice_lines or args.scheme_pictures:
        manifest = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
        got, refused = (question_entries if args.questions else choice_line_entries if args.choice_lines
                        else scheme_picture_entries)(write=args.write)
        manifest.update(got)
        print(f'{"printed questions" if args.questions else "choice lines" if args.choice_lines else "scheme pictures"}: {len(got)} crops, {len(refused)} refused')
        for ref, why in refused:
            print(f'   REFUSED {ref}: {why}')
        if args.write:
            with open(MANIFEST, 'w') as fh:
                fh.write(json.dumps(dict(sorted(manifest.items())), ensure_ascii=False, indent=1) + '\n')
            print(f'{len(manifest)} entries -> {MANIFEST}')
        return 1 if refused else 0
    sittings = ([(y, l) for y in range(2021, 2027) for l in ('hl', 'ol')]
                if args.all else [(args.year, args.level)])
    manifest = json.load(open(MANIFEST)) if os.path.exists(MANIFEST) else {}
    total_refused = 0
    for year, level in sittings:
        got, refused = entries(year, level, write=args.write)
        manifest.update(got)
        total_refused += len(refused)
        print(f'{year} {level.upper()}: {len(got)} crops, {len(refused)} refused')
        for ref, why in refused:
            print(f'   REFUSED {ref}: {why}')
    if args.write:
        with open(MANIFEST, 'w') as fh:
            fh.write(json.dumps(dict(sorted(manifest.items())), ensure_ascii=False, indent=1) + '\n')
        print(f'{len(manifest)} entries -> {MANIFEST}')
    return 1 if total_refused else 0


if __name__ == '__main__':
    sys.exit(main())
