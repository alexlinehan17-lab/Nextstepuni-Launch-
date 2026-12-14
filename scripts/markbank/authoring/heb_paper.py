#!/usr/bin/env python3
"""The Hebrew Studies question paper, read as the SEC prints it.

    python3 scripts/markbank/authoring/heb_paper.py 2019 hl
    python3 scripts/markbank/authoring/heb_paper.py --report

Hebrew Studies (SEC subject 009) is ONE booklet at each level, the same shape
in every sitting on disk (2010, 2011, 2014, 2015, 2018 and 2019, Higher and
Ordinary): four sections, A to D, each worth 100 marks and each setting TWO
questions, "1." and "2.", of which a candidate answers ONE ("Candidates must
answer on ONE passage only."). Each question prints a passage of Biblical or
Mishnaic Hebrew and three parts under it, in English: (a) 25, (b) 25, (c) 50.
So a sitting prints 4 x 2 x 3 = 24 asks, and the numbering restarts in every
section: an ask is cited "2019 HL Section A Q1(a)".

WHAT THE TEXT LAYER CAN AND CANNOT CARRY
The English is printed in an ordinary font and reads cleanly, but it is set in
fragments: 2011 splits a line into five-character spans out of order ("(b",
"b)   Write a", "brief note o", "n each of t", ...), so a line is rebuilt here
from its spans' positions, never read off one span. The Hebrew is another
matter. It is vocalised and cantillated, and the SEC sets it three ways: as
text whose marks come apart and out of order (2014 on), as one picture per
passage or word (2010), or as a column of glyph strips (2011). None of those
gives words a card could carry, so the Hebrew is NEVER read here: every line
holding a Hebrew letter is dropped from the English, and what the card shows of
the Hebrew is a crop of the printed page (heb_crops.py). This reader only says
WHERE the Hebrew is: the passage between a question's number and its (a), and
any Hebrew printed inside a part (the three words to parse, a term to comment
on), so the crop can take it.
"""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field

import pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paper as PP                                              # noqa: E402

SUBJECT = 'hebrew-studies'
LEVELS = {'hl': 'Higher', 'ol': 'Ordinary'}
HEBREW = re.compile(r'[֐-׿יִ-ﭏ]')
SECTION = re.compile(r'^SECTION\s+([A-D])\b')
QNUM = re.compile(r'^([12])\s*\.\s*(.*)$')
PART = re.compile(r'^\(\s*([abc])\s*\)\s*(.*)$')
TARIFF = re.compile(r'\s*\((25|50)\)?(?=\s|$)')
# Page furniture the walker never reads as question text.
FURNITURE = re.compile(r'^(?:\d+|Leaving Certificate \d{4}.*|Hebrew Studies\s*[–-].*'
                       r'|(?:Page \d+ of \d+\s*)?(?:\x01\s*)?(?:OVER\s*→?)?'
                       r'|_+|OR|Candidates must answer on ONE\s+passage only\.?)$')
# The fonts the SEC sets Hebrew in. A glyph in one of them is Hebrew whatever
# the text layer maps it to: 2019 maps two of SBLHebrew's glyphs to "Y" and
# "´", which read as English otherwise.
HEBREW_FONT = re.compile(r'Hebrew|David|Ezra|Narkis|Frank|Miriam|Keter|Taamey|Cardo', re.I)
# The baseline tolerance for spans of one printed line: 2011 sets a line's
# fragments on baselines a tenth of a point apart.
SAME_LINE = 2.5


@dataclass
class Line:
    page: int                     # 1-based
    text: str
    bbox: tuple


@dataclass
class Ask:
    section: str
    question: int
    letter: str
    text: str
    marks: int | None
    page: int
    bbox: tuple                   # the ask's printed English, union of its lines
    region: tuple                 # the band of the page the ask owns: its first line to the next marker
    hebrew_in_part: bool = False  # Hebrew printed inside the part (words to parse, a term)
    passage: tuple | None = None  # (page, bbox) of the question's passage
    # Romans the paper prints under the letter, each a leaf of the census:
    # 2011 OL Section C Q2(a) sets "(i) What feast ..." and "(ii) What events
    # ..." under one (25). Empty everywhere else.
    romans: list = field(default_factory=list)

    @property
    def key(self):
        return (self.section, self.question, self.letter, None)

    @property
    def ref(self):
        return f'Section {self.section} Q{self.question}({self.letter})'


def paper_path(year, level, subject=SUBJECT):
    return os.path.join(PP.papers_dir(subject), f'{year}-{level}-paper.pdf')


MARKER_TOKEN = re.compile(r'^(?:[12]\.|\([abc]\))$')


def _tokens(chars):
    """A baseline's characters, left to right, cut into words at the gaps.

    2011 sets its English as strips, and a strip's edge glyph is painted twice
    at the same place ("(b" + "b) Write a"): a character identical to the one
    before it and starting within half a point of it is that repeat, dropped.
    """
    chars = sorted(chars, key=lambda c: c[0])
    kept = []
    for c in chars:
        if kept and c[2] == kept[-1][2] and abs(c[0] - kept[-1][0]) < 0.5:
            continue
        kept.append(c)
    words, cur = [], []
    for c in kept:
        x0, x1, ch, size = c[:4]
        if ch.isspace():
            if cur:
                words.append(cur); cur = []
            continue
        if cur and x0 - cur[-1][1] > 0.2 * size:
            words.append(cur); cur = []
        cur.append(c)
    if cur:
        words.append(cur)
    out = []
    for w in words:
        text = ''.join(c[2] for c in w)
        hebrew = bool(HEBREW.search(text)) or any(HEBREW_FONT.search(c[4]) for c in w)
        out.append((w[0][0], w[-1][1], text, hebrew, max(c[3] for c in w)))
    return out


def page_lines(page, pno):
    """The page's lines, top to bottom, each rebuilt from its characters.

    A line is English, Hebrew, or English with Hebrew set inside it ("(b) Write
    a short note on the important role given to [Hebrew] in the Bible."). The
    Hebrew is never read: a Hebrew word becomes one placeholder, U+0001, and a
    line with no English word of three letters is a HEBREW line whose box is
    all that is kept. A question number or part marker printed on the same
    baseline as a passage line ("1." beside the first line of 2019's passage)
    is split off as an English line of its own, which is how the paper reads.
    """
    chars = []
    for b in page.get_text('rawdict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                for c in s['chars']:
                    bx = c['bbox']
                    chars.append((c['origin'][1], bx[0], bx[2], bx[1], bx[3], c['c'], s['size'], s['font']))
    pictures = [tuple(i['bbox']) for i in page.get_image_info()]
    chars.sort(key=lambda c: c[0])
    rows = []
    for c in chars:
        if rows and abs(rows[-1]['base'] - c[0]) <= SAME_LINE:
            rows[-1]['chars'].append(c)
        else:
            rows.append({'base': c[0], 'chars': [c]})
    out = []
    for r in rows:
        cs = r['chars']
        y0 = min(c[3] for c in cs); y1 = max(c[4] for c in cs)
        toks = _tokens([(c[1], c[2], c[5], c[6], c[7]) for c in cs])
        if not toks:
            continue
        heb = [t for t in toks if t[3]]
        eng = [t for t in toks if not t[3]]
        english_line = any(re.search(r'[A-Za-z]{3,}', t[2]) for t in eng) or \
            (eng and re.fullmatch(r'\(\d{2}\)?', eng[-1][2]) and not heb)
        if heb and not english_line:
            lead = [t for t in eng if MARKER_TOKEN.match(t[2]) and t[0] < 100]
            for t in lead:
                out.append(Line(pno, t[2], (t[0], y0, t[1], y1)))
            rest = [t for t in toks if t not in lead]
            marks = [t for t in rest if re.fullmatch(r'\(\d{2}\)', t[2])]
            for t in marks:
                out.append(Line(pno, t[2], (t[0], y0, t[1], y1)))
            rest = [t for t in rest if t not in marks]
            if rest:
                out.append(Line(pno, '\x00HEBREW\x00', (min(t[0] for t in rest), y0, max(t[1] for t in rest), y1)))
            continue
        # A Hebrew word set as a picture, or on a baseline of its own, leaves a
        # wide blank inside the English sentence ("why is the [Hebrew]
        # considered so important", 2015 HL): marked as a gap like a Hebrew
        # word in the line. The blank after a part marker and before the
        # tariff is the paper's layout, not a word.
        words = []
        # A picture on the line's band, left of its first word: 2010 HL C2(b)
        # sets "שִׁבְעַת יָמִים" as a picture and only its "?" as text.
        mid = (y0 + y1) / 2
        if not toks[0][3] and any(b[1] < mid < b[3] and b[2] <= toks[0][0] + 1 and b[2] > toks[0][0] - 60
                                   for b in pictures):
            words.append('\x01')
        for i, t in enumerate(toks):
            if i and not t[3] and not toks[i - 1][3]:
                prev = toks[i - 1]
                gap = t[0] - prev[1]
                if gap > 2.5 * t[4] and not MARKER_TOKEN.match(prev[2]) \
                        and not re.fullmatch(r'\(\s*\d\s*\d?\s*\)?|\(|\d\)?|\)', t[2]) \
                        and not (i == 1 and re.fullmatch(r'\(?[abc]\)?|\(i{1,3}\)', prev[2])):
                    words.append('\x01')
            words.append(t[2] if not t[3] else '\x01')
        text = re.sub(r'(?:\x01\s*)+', '\x01 ', ' '.join(words)).replace('\x01', ' \x01 ')
        text = re.sub(r'\s+', ' ', text).strip()
        # "( a)" when 2011's strip falls inside the marker
        text = re.sub(r'^\(\s+([abc])\s*\)', r'(\1)', text)
        # A letterspaced tariff, "( 2 5 )" (2014 HL page 2).
        text = re.sub(r'\(\s*(\d)\s*(\d)\s*\)', r'(\1\2)', text)
        out.append(Line(pno, text, (min(t[0] for t in toks), y0, max(t[1] for t in toks), y1)))
    return out


def ink_boxes(page):
    """Everything painted that is not English text: images and drawings."""
    boxes = [tuple(i['bbox']) for i in page.get_image_info()]
    for d in page.get_drawings():
        r = d['rect']
        boxes.append((r.x0, r.y0, r.x1, r.y1))
    return boxes


class HebPaper:
    def __init__(self, year, level, subject=SUBJECT):
        self.year, self.level, self.subject = year, level, subject
        self.path = paper_path(year, level, subject)
        if not os.path.exists(self.path):
            raise FileNotFoundError(self.path)
        self.flags = []
        self._asks = None
        self.cover = None

    def lines(self):
        doc = pymupdf.open(self.path)
        try:
            self.page_rects = [tuple(p.rect) for p in doc]
            self.inks = {i + 1: ink_boxes(p) for i, p in enumerate(doc)}
            out = []
            for i, page in enumerate(doc):
                if i == 0:
                    m = re.search(r'Total Marks\s*(\d{3})', page.get_text())
                    self.cover = int(m.group(1)) if m else None
                    continue
                out += page_lines(page, i + 1)
            # The SEC's own misprinted part letters, listed per sitting in
            # paper.py's MISPRINTS table (never inferred here).
            fixes = PP.MISPRINTS.get((self.subject, self.year, self.level), [])
            for line in out:
                for prefix, fn in fixes:
                    if line.text.startswith(prefix):
                        line.text = fn(line.text)
            return out
        finally:
            doc.close()

    def asks(self):
        if self._asks is not None:
            return self._asks
        lines = self.lines()
        asks, section, question = [], None, None
        qline = None                       # the question number's line
        current = None
        heb_lines = []

        def close(at_line):
            nonlocal current
            if current is None:
                return
            a = current
            body = ' '.join(t for t in a['texts']).strip()
            # The tariff is printed at the end of the part's last English line,
            # which is not always its last line: a part that prints Hebrew
            # words under its ask ("Parse and translate the following three
            # words:") sets the (25) beside the ask and the words below it.
            found = TARIFF.findall(body)
            marks = int(found[-1]) if found else None
            body = TARIFF.sub('', body).strip()
            body = body.replace(' \x01 ', ' … ').replace('\x01', '…')
            body = re.sub(r'\s+', ' ', body).strip()
            boxes = a['boxes']
            bbox = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                    max(b[2] for b in boxes), max(b[3] for b in boxes))
            top = a['first'].bbox[1]
            stop = None
            if at_line is not None and at_line.page == a['page']:
                stop = at_line.bbox[1]
            romans = re.findall(r'(?:^|\s)\((i{1,3})\)\s', body + ' ')
            asks.append(Ask(section, question, a['letter'], body, marks, a['page'], bbox,
                            (a['page'], top, stop), a['hebrew'], a['passage'],
                            romans if romans and romans == ['i', 'ii', 'iii'][:len(romans)] else []))
            current = None

        passage = None
        for idx, line in enumerate(lines):
            t = line.text
            if t == '\x00HEBREW\x00':
                if current is not None:
                    current['hebrew'] = True
                    current['boxes'].append(line.bbox)
                else:
                    heb_lines.append(line)
                continue
            ms = SECTION.match(t)
            if ms:
                close(line)
                section, question, qline = ms.group(1), None, None
                continue
            mq = QNUM.match(t)
            if mq and section and (question is None or int(mq.group(1)) == question + 1) \
                    and not PART.match(t) and not mq.group(2).strip():
                close(line)
                question, qline = int(mq.group(1)), line
                heb_lines = []
                passage = None
                continue
            mp = PART.match(t)
            if mp and section and question:
                letter = mp.group(1)
                close(line)
                if letter == 'a' and qline is not None:
                    # The passage: from the question number to the (a) line.
                    passage = (qline.page, qline.bbox[1], line.bbox[1] if line.page == qline.page else None)
                current = {'letter': letter, 'texts': [mp.group(2)] if mp.group(2) else [],
                           'boxes': [line.bbox], 'page': line.page, 'first': line,
                           'hebrew': ' \x01 ' in t, 'passage': passage}
                continue
            if FURNITURE.match(t):
                if t == 'OR' or t.startswith('Page ') or t.startswith('Leaving Certificate'):
                    close(line)
                continue
            if current is not None:
                if line.page != current['page']:
                    close(None)
                    continue
                current['texts'].append(t)
                current['boxes'].append(line.bbox)
                if ' \x01 ' in t:
                    current['hebrew'] = True
        close(None)
        self._asks = asks
        self._check(asks)
        return asks

    def _check(self, asks):
        want = [(s, q, l) for s in 'ABCD' for q in (1, 2) for l in 'abc']
        got = [(a.section, a.question, a.letter) for a in asks]
        if got != want:
            missing = [w for w in want if w not in got]
            extra = [g for g in got if g not in want]
            self.flags.append({'type': 'shape', 'where': f'{self.year} {self.level}',
                               'detail': f'expected 4 sections x 2 questions x (a)(b)(c); '
                                         f'missing {missing}, extra {extra}'})
        for a in asks:
            want_marks = {'a': 25, 'b': 25, 'c': 50}[a.letter]
            if a.marks != want_marks:
                self.flags.append({'type': 'unpriced-ask', 'where': a.ref,
                                   'detail': f'the paper prints {a.marks} for this part, the shape says {want_marks}'})
            if len(a.text) < 20:
                self.flags.append({'type': 'short-ask', 'where': a.ref, 'detail': repr(a.text)})
        total = sum(a.marks or 0 for a in asks) // 2       # one question of two per section
        if self.cover and total != self.cover:
            self.flags.append({'type': 'marks-checksum', 'where': f'{self.year} {self.level}',
                               'detail': f'one question per section sums to {total}, the cover prints {self.cover}'})


def sittings(subject=SUBJECT):
    out = []
    root = PP.papers_dir(subject)
    for f in sorted(os.listdir(root)):
        m = re.fullmatch(r'(\d{4})-(hl|ol)-paper\.pdf', f)
        if m:
            out.append((int(m.group(1)), m.group(2)))
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('year', nargs='?', type=int)
    ap.add_argument('level', nargs='?')
    ap.add_argument('--report', action='store_true')
    args = ap.parse_args()
    todo = sittings() if args.report or not args.year else [(args.year, args.level)]
    total = 0
    for y, l in todo:
        P = HebPaper(y, l)
        asks = P.asks()
        total += len(asks)
        print(f'{y} {l.upper()}: {len(asks)} asks, cover {P.cover}, flags {len(P.flags)}')
        if not args.report:
            for a in asks:
                print(f'  {a.ref:<18} ({a.marks}) p{a.page} heb={int(a.hebrew_in_part)} passage={a.passage} {a.text[:110]}')
        for f in P.flags:
            print('   FLAG', f)
    print(f'total {total}')


if __name__ == '__main__':
    main()
