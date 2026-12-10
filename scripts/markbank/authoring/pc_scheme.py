#!/usr/bin/env python3
"""Physics and Chemistry (LC023): the marking scheme read as the SEC prints it.

    python3 scripts/markbank/authoring/pc_scheme.py 2026 hl [--dump]

Every LC023 scheme REPRINTS each question above its answers and prices each
answer in a mark cell at the right margin. Two printed eras, told apart by the
type the reprint is set in (measured over all 33 schemes, 8 December 2026):

  * 2010-2023 and the 2022 deferred sitting: the reprint is BOLD and carries the
    ask's tariff at the right ("2×3", "4, 2", "5, 1 or 6", "6"); the answers are
    regular type, each priced at its line's end ("…3"), or by a closing line
    "first correct …4, second correct …2" under a list of accepted answers.
  * 2024-2026: the reprint is regular type with no tariff; the answers are BOLD
    and a cell closes each run of them ("[4+2]", "(4 + 2)", "[6]", "(6)").

This module only READS. Each unit is one printed address -- question, letter,
roman, and the sub-letter a roman may hold ("(i) Calculate (a) ...") -- with the
lines of its reprint, its answer lines (each with the cell printed beside it),
its notes ("[...]" lines) and, in the older era, the tariff printed beside the
reprint. Every string is a line of the scheme's own text layer, rebuilt by
phys_review_lib (raised and lowered type as Unicode super- and subscripts, the
maths font's doubled glyphs dropped); nothing is typed.
"""
import argparse
import os
import re
import sys
from dataclasses import dataclass, field

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import phys_review_lib as PRL  # noqa: E402

ROOT = PRL.ROOT
SUBJECT = 'physics-and-chemistry'

ROMANS = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii']
ROMAN_RE = r'(?:i{1,3}|iv|vi{0,3}|ix|xi{0,2})'
LETTER_RE = r'[a-r]'
MARKER = re.compile(rf'^\(\s*({ROMAN_RE}|{LETTER_RE})\s*\)\s*')
# A marker printed without its opening bracket ("b)", 2025 Higher scheme p24), read only where it stands alone.
BARE_MARKER = re.compile(rf'^({ROMAN_RE}|{LETTER_RE})\)$')
QHEAD = re.compile(r'^(?:QUESTION|Question)\s+(\d{1,2})\b\.?\s*|^(\d{1,2})\s*\.\s*(?=\(|[A-Z]|$)')
# ... a closing alone on its row: "Any one method", "Any one other use", "Any two" (2024 Ordinary). A criterion
# ("Any six points plotted correctly  [6]", 2024 Ordinary Q5(a)(ii)) names more than the thing counted.
ANY_LINE = re.compile(r'^(?:\.{0,2}etc\.?\s+)?any\s+(?:\d|one|two|three|four|five|six)\b(?:\s+[a-z]+){0,2}$', re.I)
# Era A cells: "…3", "...3", "…(–1)", and the ordered closing line.
DOT_CELL = re.compile(r'(?:…|\.{2,4})\s*\(?\s*([–-]?\d{1,2})\s*\)?\s*$')
# ... and in the older era also a count of items at a price, "any two reflected rays correctly drawn …2×6"
# (2023 Ordinary p10).
DOT_CELL_A = re.compile(r'(?:…|\.{2,4})\s*\(?\s*([–-]?\d{1,2}(?:\s*[×x]\s*\d{1,2})?)\s*\)?\s*$')
ORDERED = re.compile(r'(first|1st)\s+correct\s*(?:…|\.{2,4})\s*(\d{1,2})', re.I)
ORDERED_ALL = re.compile(r'(first|second|third|fourth|fifth|sixth|next|1st|2nd|3rd|4th|other|each other|remaining)'
                         r'\s+(?:two\s+|three\s+)?correct\s*(?:…|\.{2,4})\s*(\d{1,2})', re.I)
# The closing line as the older schemes also word it (era A only): "first part correct...4, second part correct
# …2" (2016 Higher p19), "= 50 (J) first correct …4, second …2" (2023 Ordinary p5, the answer before it on the
# same line), "first correct from either …6" over "second correct from other …3" (2023 Higher p16).
# ... and "any two …4, 2", the steps listed in order (2023 Ordinary p17, Q7(a), at the answer line's right).
ANY_CLOSE_A = re.compile(r'\bany\s+(one|two|three|four|five|six|\d)(?:\s+correct)?\s*(?:…\.?|\.{2,4})\s*'
                         r'(?:\d\s*[×x]\s*)?(\d{1,2}(?:\s*,\s*\d{1,2})*)$', re.I)
ORDERED_A = re.compile(r'\b(first|1st)(?:\s+part)?\s+correct\b[^…\d]{0,25}?(?:…|\.{2,4})\s*(\d{1,2})', re.I)
ORDERED_ALL_A = re.compile(r'\b(first|second|third|fourth|fifth|sixth|next|1st|2nd|3rd|4th|other|each other|remaining)'
                           r'(?:\s+(?:two|three))?(?:\s+part)?(?:\s+correct\b)?[^…\d]{0,25}?(?:…|\.{2,4})\s*(\d{1,2})',
                           re.I)
# Era B cells: "[4+2]", "(4 + 2)", "[6]", "[any 2]" (a menu tally, not a price),
# "[2 × 3]", "[3 + 3 + 2 + 2]".
SUMCELL = re.compile(r'^[\[(]\s*(\d{1,2}(?:\s*[+×x]\s*\d{1,2})*)\s*[\])]$')
ANYCELL = re.compile(r'^[\[(]\s*any\s+(\d|one|two|three|four|five|six)\s*[\])]$', re.I)
# Era B: a menu's closing set in the answer's own text object, its cell glued on: "/magnified any 3[6 + 2 + 1]"
# (2024 Higher p9), "the walls of the container any 2[4+2]" (p11), "any 2 [4+2]" on a row of its own, "/ etc any one
# use[6]", "any one law[6]" (2024 Ordinary pp6, 9). The closing words and the cell are the row's cell, as printed.
GLUED_MENU = re.compile(r'(?:^|(?<=[\s/]))((?:\.{0,2}etc\.?\s+)?any\s+(?:\d|one|two|three|four|five|six)\b'
                        r'(?:\s+[a-z]+){0,2}\s*\[\s*\d{1,2}(?:\s*[+×x]\s*\d{1,2})*\s*\])\s*$', re.I)
# Era A tariffs beside the reprint: "2×3", "4, 2", "5, 1 or 6", "6", "11×6", "3×2".
TARIFF = re.compile(r'^\d{1,2}(?:\s*[×x]\s*\d{1,2})?(?:\s*,\s*\d{1,2})*(?:\s*or\s*\d{1,2})?(?:\s*,\s*\d{1,2})*$')
# The same tariffs as one alternation of terms, for the older era's split below ("6 or 2×3", 2023 Higher
# scheme p13, which TARIFF does not read).
_TERM = r'\d{1,2}(?:\s*[×x]\s*\d{1,2})?'
TARIFF_A = re.compile(rf'^{_TERM}(?:\s*,\s*{_TERM})*(?:\s+or\s+{_TERM}(?:\s*,\s*{_TERM})*)*$')
# An older-era reprint line whose tariff is set in the SAME text object, padded out to the right margin
# with spaces ("State the principle of conservation of momentum.            2×3", 2023 Higher scheme p5):
# the words, a run of four or more spaces, the tariff.
GLUED = re.compile(r'^(.*?\S)?\s{4,}(\S(?:.*\S)?)\s*$')
FURNITURE = re.compile(r'^(?:Leaving Certificate Examination|Leaving Certificate,? \d{4}\s*$|Marking Scheme|Physics (?:and|&) Chemistry|Page \d+'
                       r'|page \d+|\d{1,2}|Higher Level|Ordinary Level)\b')
WORD = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}


def _subject_glyphs():
    """derive_glyphs.py --subject physics-and-chemistry: id-derived repairs for this subject's own
    subset fonts, applied on top of the bank's map (which phys_review_lib already applies). A real
    Greek letter is never remapped, and nothing is mapped INTO the private use area."""
    path = os.path.join(HERE, 'glyphmap-physics-and-chemistry.json')
    if not os.path.exists(path):
        return {}
    import json
    out = {}
    for k, v in json.load(open(path, encoding='utf-8')).items():
        if len(k) != 1 or re.match(r'[\u0391-\u03a9\u03b1-\u03c9]', k) or re.search(r'[\ue000-\uf8ff]', v):
            continue
        out[k] = v
    return out


SUBJECT_GLYPHS = _subject_glyphs()
# Survivors the id-derived map cannot name, each settled by cropping the glyph at
# 200 dpi and looking (2026 Higher scheme p11, CambriaMath, "≈24 °", "≈90 s").
SUBJECT_GLYPHS.update({'\u0d4e': '≈'})
BROKEN = re.compile(r'[\u0100-\u1fff]')
# The older schemes and papers (2010-2023) set their maths signs in the Symbol font, which reaches the text
# layer at 0xF000 + the character's Symbol-encoding code. Read by the font they are set in (the bank's own
# glyph map would read 0xF06C as a bullet, which Symbol prints as lambda), each code cropped at 200 dpi and
# looked at, 8 December 2026: "\u21d2 v = 12 cm" (2010 Higher scheme p9), "400 \u03a9" (2010 Higher paper p4),
# "F \u221d m\u2081m\u2082" (2010 Higher scheme p6), "288 \u00f7 96485" (2013 Higher scheme p27), "c = f\u03bb" (2010 Higher scheme
# p16), "where n \u2265 1" (2023 Higher paper p7), "HC\u2261CH" (2022 deferred paper p10). Wingdings 0xE0 is the
# reaction arrow ("HCl \u2192 ", 2010 Ordinary paper p7). No 2024-2026 scheme or paper uses either font.
SYMBOL_PUA = {0xF02B: '+', 0xF02D: '\u2212', 0xF03D: '=', 0xF044: '\u0394', 0xF053: '\u03a3', 0xF057: '\u03a9', 0xF061: '\u03b1',
              0xF065: '\u03b5', 0xF066: '\u03c6', 0xF06C: '\u03bb', 0xF06D: '\u03bc', 0xF070: '\u03c0', 0xF071: '\u03b8', 0xF0A3: '\u2264',
              0xF0AE: '\u2192', 0xF0B0: '\u00b0', 0xF0B3: '\u2265', 0xF0B4: '\u00d7', 0xF0B5: '\u221d', 0xF0B8: '\u00f7', 0xF0BA: '\u2261',
              0xF0DE: '\u21d2'}


def symbol_text(text, font):
    """A span's text with its Symbol-font (and Wingdings reaction-arrow) characters read as printed."""
    f = font.replace(' ', '')
    if f.startswith('Symbol'):
        return ''.join(SYMBOL_PUA.get(ord(c), c) for c in text)
    if 'Wingdings' in f and 'Wingdings2' not in f and 'Wingdings3' not in f:
        return text.replace('\uf0e0', '\u2192')
    return text


def fix_glyphs(text):
    if not BROKEN.search(text):
        return text
    return ''.join(SUBJECT_GLYPHS.get(c, c) if BROKEN.match(c) else c for c in text)


def scheme_path(year, level, deferred=False):
    name = f'{year}-{level}{"-deferred" if deferred else ""}.pdf'
    return os.path.join(ROOT, 'examiner-reports', SUBJECT, 'schemes', name)


def paper_path(year, level, deferred=False):
    name = f'{year}-{level}{"-deferred" if deferred else ""}-paper.pdf'
    return os.path.join(ROOT, 'examiner-reports', SUBJECT, 'papers', name)


@dataclass
class Seg:
    page: int
    x0: float
    y0: float
    x1: float
    y1: float
    base: float
    text: str
    bold: bool
    size: float
    math: bool = False
    cell: bool = False    # a tariff split off the end of its reprint line (older era, see GLUED)


@dataclass
class Row:
    """One printed row: the segments that share a baseline, left to right."""
    page: int
    segs: list

    @property
    def y(self):
        return min(s.y0 for s in self.segs)

    @property
    def base(self):
        return self.segs[0].base

    @property
    def x0(self):
        return min(s.x0 for s in self.segs)

    @property
    def text(self):
        return ' '.join(s.text for s in self.segs).strip()

    @property
    def y1(self):
        return max(s.y1 for s in self.segs)


def _bold(spans):
    n = b = 0
    for sp in spans:
        k = len(sp['text'].strip())
        n += k
        if k and ('Bold' in sp['font'] or sp['flags'] & 16):
            b += k
    return n > 0 and b * 2 >= n


def _split_tariff(spans, text, underlined=False):
    """(words, tariff) for a bold older-era line that ends in a tariff padded out to the right margin, else
    None. A table row set in the reprint's type ("Force (N)    0    15 ...    80") is not split: its last
    number follows another number, never words."""
    raw = ''.join(s['text'] for s in spans)
    m = GLUED.match(raw)
    if not m:
        if not underlined or TARIFF_A.match(text):
            return None
        # A long reprint line reaches the margin with ONE space before its tariff ("... 0.8 moles of potassium
        # dioxide? 2×3", 2016 Higher scheme p29): told by the tariff's underline, which ends where the line does.
        toks = [text[i + 1:] for i in range(len(text)) if text[i] == ' ' and TARIFF_A.match(text[i + 1:])]
        if not toks:
            return None
        tok = toks[0]
        body = text[:-len(tok)]
        if re.search(r'(?:^|\s)[\d.,]+$', body.strip()) or not re.search(r'[A-Za-z]{2,}', body) \
                or re.search(r'\b(?:or|and)$', body.strip()):
            return None
        return body.strip(), tok
    tok = PRL._norm(m.group(2))
    if not (TARIFF_A.match(tok) or DOT_CELL.fullmatch(tok)) or not text.endswith(tok):
        return None
    body = m.group(1) or ''
    if re.search(r'(?:^|\s)[\d.,]+$', body.strip()) and re.search(r'\s{3,}', body.strip()):
        return None
    return text[:-len(tok)].strip(), tok


def _underlines(page):
    """The short rules under the older era's tariffs at the right margin (each tariff is underlined)."""
    out = []
    for d in page.get_drawings():
        for item in d['items']:
            if item[0] == 'l':
                a, b = item[1:3]
                r = fitz.Rect(min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y))
            elif item[0] == 're':
                r = fitz.Rect(item[1])
            else:
                continue
            if r.height < 2 and 3 < r.width < 70 and r.x0 > 0.6 * page.rect.width:
                out.append(r)
    return out


def _closes_at(text):
    """The index of the bracket that closes the one `text` opens with (None if it never closes)."""
    depth = 0
    for i, c in enumerate(text):
        depth += (c == '(') - (c == ')')
        if depth == 0:
            return i
    return None


def page_segments(page, pno, glyphs=None, split_tariff=False):
    """Every printed line object on the page as a Seg, text rebuilt by phys_review_lib.
    `split_tariff` (older-era schemes only): a tariff glued to its reprint line becomes a cell Seg of its own."""
    segs = []
    height = page.rect.height
    unders = _underlines(page) if split_tariff else []
    for blk in PRL._page_dict(page, glyphs)['blocks']:
        for ln in blk.get('lines', []):
            spans = [s for s in ln['spans'] if s['text'].strip()]
            if not spans:
                continue
            # A raised minus set as an em dash ("10—4", "m s—1" in the 2025 papers) is a minus sign: in
            # small type only, so the raised span reads as a power (⁻⁴) the way an en dash does.
            big = max(s['size'] for s in spans)
            for sp in ln['spans']:
                if '—' in sp['text'] and sp['size'] < 0.85 * big:
                    sp['text'] = sp['text'].replace('—', '–')
                sp['text'] = symbol_text(sp['text'], sp.get('font', ''))
            text = PRL._norm(fix_glyphs(PRL._line_text(ln)))
            if not text:
                continue
            main = max(spans, key=lambda s: (s['size'], len(s['text'].strip())))
            x0, y0, x1, y1 = ln['bbox']
            if y0 > height - 80 and FURNITURE.match(text):
                continue
            nmath = sum(len(s['text'].strip()) for s in spans if 'Math' in s['font'])
            nall = sum(len(s['text'].strip()) for s in spans)
            split = None
            if split_tariff and _bold(spans):
                base = main['origin'][1]
                under = any(abs(u.x1 - x1) < 8 and base - 2 <= u.y0 <= base + 5 for u in unders)
                split = _split_tariff(ln['spans'], text, under)
            if split:
                words, tok = split
                if words:
                    segs.append(Seg(pno, x0, y0, x1, y1, main['origin'][1], words, True, main['size'],
                                    math=nmath * 2 >= nall))
                # The tariff stands at the line's right end; it is a cell, wherever its padding starts.
                segs.append(Seg(pno, x1, y0, x1, y1, main['origin'][1], tok, True, main['size'], cell=True))
                continue
            segs.append(Seg(pno, x0, y0, x1, y1, main['origin'][1], text, _bold(spans), main['size'],
                            math=nmath * 2 >= nall))
    return segs


def rows_of(segs, tol=2.6):
    """Segments grouped into printed rows by baseline, rows top to bottom."""
    segs = sorted(segs, key=lambda s: (s.base, s.x0))
    rows = []
    for s in segs:
        if rows and abs(rows[-1].segs[0].base - s.base) <= tol and rows[-1].page == s.page:
            rows[-1].segs.append(s)
        else:
            rows.append(Row(s.page, [s]))
    for r in rows:
        r.segs.sort(key=lambda s: s.x0)
    return rows


@dataclass
class Answer:
    text: str
    cell: str = None      # the cell printed beside this line, as printed
    page: int = 0
    bbox: tuple = None
    note: bool = False    # a bracketed note line ("[...]"), not an answer
    ordered: list = None  # [4, 2] for "first correct …4, second correct …2"
    reprint_like: bool = False  # set in the reprint's type AFTER answers: the next part's lead-in, or a stray answer
    math: bool = False    # holds maths-font type or subscripts
    stacked: bool = False  # rebuilt from several rows by region_text
    brk: bool = False     # a further ask's words follow this line on the page: a run of lines stops here


@dataclass
class Unit:
    key: tuple                      # (q, letter, roman, sub)
    reprint: list = field(default_factory=list)   # [(page, text)]
    tariff: str = None              # era A: the cell beside the reprint
    tariffs: list = field(default_factory=list)   # era A: every ask's tariff, a further ask's included
    further: list = field(default_factory=list)   # era A: (reprint index, answers before, tariff) per further ask
    lead_tariff: str = None         # era A: a tariff printed on the lead-in above this part (and its siblings)
    repeated: bool = False          # era A: its roman is printed again under the same letter (a second run)
    answers: list = field(default_factory=list)
    pages: set = field(default_factory=set)

    @property
    def label(self):
        q, a, r, s = self.key
        return f'Q{q}' + ''.join(f'({x})' for x in (a, r, s) if x)



def region_text(page, clip, lines=False, inside=False):
    """The text inside `clip` read as one line: every stacked fraction written
    numerator/denominator (bracketed when either holds more than one term),
    raised type as superscript, lowered as subscript. Built from the page's
    own glyphs (phys_review_lib._page_dict drops the maths font's doubled
    glyphs); nothing is typed."""
    rect = fitz.Rect(*clip)
    bars = []
    for d in page.get_drawings():
        for item in d['items']:
            if item[0] == 'l':
                a, b = item[1:3]
                r = fitz.Rect(min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y))
            elif item[0] == 're':
                r = fitz.Rect(item[1])
            else:
                continue
            if r.height < 1.8 and 3 < r.width < 220 and rect.contains(fitz.Rect(r.x0 + 0.5, r.y0, r.x1 - 0.5, r.y1)):
                bars.append(r)
    bars = sorted({(round(b.x0, 1), round(b.y0, 1), round(b.x1, 1)): b for b in bars}.values(), key=lambda b: b.width)
    spans = []
    for blk in PRL._page_dict(page, clip=rect)['blocks']:
        for ln in blk.get('lines', []):
            for sp in ln['spans']:
                t = ''.join(PRL._GLYPHMAP.get(c, c) for c in symbol_text(sp['text'], sp.get('font', '')))
                if not t.strip():
                    continue
                b = fitz.Rect(sp['bbox'])
                if inside and not rect.y0 <= (b.y0 + b.y1) / 2 <= rect.y1:
                    # `inside` (older era): the clip also catches the descenders of the line above it, read
                    # as a line of their own ("( ) g p p (y ) g" under "Plot a graph of potential difference
                    # V (y-axis) ...", 2016 Higher scheme p13). Type centred outside the clip is not in it.
                    continue
                spans.append({'t': t, 'x0': b.x0, 'x1': b.x1, 'y0': b.y0, 'y1': b.y1,
                              'base': sp['origin'][1], 'size': sp['size']})
    used = set()
    tokens = []

    def line_of(items):
        if not items:
            return ''
        main = max(items, key=lambda s: (s['size'], len(s['t'].strip())))
        base, size = main['base'], main['size']
        out = []
        prev = None
        for s in sorted(items, key=lambda s: s['x0']):
            t = s['t']
            if s.get('frac') is None and s['size'] < 0.85 * size:
                if s['base'] < base - 0.8:
                    t = PRL._script(t, PRL.SUP_MAP) or t
                elif s['base'] > base + 0.8:
                    t = PRL._script(t, PRL.SUB_MAP) or t
            if prev is not None and s['x0'] - prev > 1.2 and not out[-1].endswith(' ') and not t.startswith(' '):
                out.append(' ')
            out.append(t)
            prev = s['x1']
        return PRL._norm(fix_glyphs(''.join(out)))

    def wrap(t):
        t = t.strip()
        return f'({t})' if re.search(r'[\s+\-–−×=]', t) and not (t.startswith('(') and t.endswith(')')) else t

    for bar in bars:
        cx = lambda s: (s['x0'] + s['x1']) / 2  # noqa: E731
        num = [i for i, s in enumerate(spans) if i not in used and bar.x0 - 1.5 <= cx(s) <= bar.x1 + 1.5
               and s['y1'] <= bar.y0 + 2.0 and bar.y0 - s['y1'] < 14]
        den = [i for i, s in enumerate(spans) if i not in used and bar.x0 - 1.5 <= cx(s) <= bar.x1 + 1.5
               and s['y0'] >= bar.y1 - 2.0 and s['y0'] - bar.y1 < 14]
        if not num or not den:
            continue
        # Only the nearest row above and below belongs to this bar.
        top = max(spans[i]['y1'] for i in num)
        num = [i for i in num if spans[i]['y1'] >= top - 4]
        bot = min(spans[i]['y0'] for i in den)
        den = [i for i in den if spans[i]['y0'] <= bot + 4]
        n_text = line_of([spans[i] for i in num])
        d_text = line_of([spans[i] for i in den])
        if not n_text or not d_text:
            continue
        used.update(num)
        used.update(den)
        spans.append({'t': f'{wrap(n_text)}/{wrap(d_text)}', 'x0': bar.x0, 'x1': bar.x1, 'y0': bar.y0 - 4,
                      'y1': bar.y1 + 4, 'base': bar.y1 + 3.5, 'size': max(spans[i]['size'] for i in num + den) + 3,
                      'frac': True})
    rest = [s for i, s in enumerate(spans) if i not in used]
    # Printed lines are made by the full-size type (and the fractions); raised
    # and lowered type then joins the line whose baseline is nearest.
    big = max((s['size'] for s in rest if s.get('frac') is None), default=0)
    mains = [s for s in rest if s.get('frac') or s['size'] >= 0.85 * big]
    small = [s for s in rest if not (s.get('frac') or s['size'] >= 0.85 * big)]
    rows = []
    for s in sorted(mains, key=lambda s: s['base']):
        if rows and abs(rows[-1][-1]['base'] - s['base']) <= 2.6 + (3.5 if s.get('frac') or rows[-1][-1].get('frac') else 0):
            rows[-1].append(s)
        else:
            rows.append([s])
    for s in small:
        if rows:
            best = min(rows, key=lambda r: min(abs(x['base'] - s['base']) for x in r))
            if min(abs(x['base'] - s['base']) for x in best) <= 8:
                best.append(s)
                continue
        rows.append([s])
    rows.sort(key=lambda r: min(x['base'] for x in r))
    if lines:
        return [{'text': line_of(r), 'y0': min(x['y0'] for x in r), 'y1': max(x['y1'] for x in r),
                 'base': max(r, key=lambda x: x['size'])['base']} for r in rows]
    return ' '.join(line_of(r) for r in rows).strip()


class Scheme:
    def __init__(self, year, level, deferred=False, glyphs=None, roman_under=None):
        """`roman_under`: the census keys, used to tell letter (i) from roman (i)."""
        self.year, self.level, self.deferred = year, level, deferred
        self.path = scheme_path(year, level, deferred)
        self.doc = fitz.open(self.path)
        self.width = self.doc[0].rect.width
        self.census = roman_under or set()
        segs = []
        for pno in range(self.doc.page_count):
            segs += page_segments(self.doc[pno], pno + 1, glyphs)
        self.rows = []
        for pno in range(1, self.doc.page_count + 1):
            self.rows += rows_of([s for s in segs if s.page == pno])
        self.era_hint = None
        self.era = self._era()
        self.era_hint = self.era
        if self.era == 'A':
            # The older era: read again with each glued tariff split off its reprint line (GLUED).
            segs = []
            for pno in range(self.doc.page_count):
                segs += page_segments(self.doc[pno], pno + 1, glyphs, split_tariff=True)
            self.rows = []
            for pno in range(1, self.doc.page_count + 1):
                self.rows += rows_of([s for s in segs if s.page == pno])
        self.units = self._units()

    # ------------------------------------------------------------------ era --
    def _era(self):
        for r in self.rows:
            if MARKER.match(r.text) and r.text.startswith('(a)'):
                body = [s for s in r.segs if not MARKER.fullmatch(s.text.strip()) and not self._is_cell_seg(s)]
                if body:
                    return 'A' if body[0].bold else 'B'
        raise ValueError(f'{self.path}: no "(a)" found to tell the era')

    def _is_cell_seg(self, s, row=None):
        t = s.text.strip()
        if s.cell:
            return True
        if s.x0 < 0.55 * self.width:
            return False
        if SUMCELL.match(t) or ANYCELL.match(t) or DOT_CELL.fullmatch(t) \
                or re.fullmatch(r'\[\s*any\s+\w+\s*\]\s*\[[^\]]+\]', t, re.I):
            return True
        # A bare tariff ("2×3", "4, 2", "6") stands alone in the far-right marks
        # column, and only in the older era; a row holding several numbers is a
        # TABLE row ("r (degrees) 20 26 33 38 42 44"), never a cell.
        if self.era_hint == 'A' and (TARIFF.match(t) or TARIFF_A.match(t)) and s.x0 >= 0.5 * self.width:
            if row is not None and sum(1 for o in row.segs if re.fullmatch(r'[\d.,\s×x]+', o.text.strip())) > 1:
                return False
            if s.x0 >= 0.8 * self.width:
                return True
            # A page set in two columns, a figure on the right, puts the marks column mid-page ("3×3" at
            # x 345 beside "Identify pieces of apparatus A, B and C.", 2023 Ordinary p22): a bold tariff
            # standing clear of the words before it is still the tariff.
            before = [o for o in (row.segs if row is not None else []) if o.x1 <= s.x0 and o.text.strip()]
            return s.bold and bool(before) and s.x0 - max(o.x1 for o in before) >= 30
        return False

    def _in_image(self, s):
        """Whether a segment's centre lies on a picture embedded in the scheme page (a figure's own labels,
        "C" on the wash-bottle drawing of 2023 Ordinary p22). A picture covering half the page or more (a
        scanned page) holds no labels this way."""
        if not hasattr(self, '_imgs'):
            self._imgs = {}
        if s.page not in self._imgs:
            pg = self.doc[s.page - 1]
            self._imgs[s.page] = [fitz.Rect(i['bbox']) for i in pg.get_image_info()
                                  if abs(fitz.Rect(i['bbox'])) < 0.5 * abs(pg.rect)]
        cx, cy = (s.x0 + s.x1) / 2, (s.y0 + s.y1) / 2
        return any(r.x0 <= cx <= r.x1 and r.y0 <= cy <= r.y1 for r in self._imgs[s.page])

    # ---------------------------------------------------------------- units --
    def _units(self):
        units = {}
        order = []
        q = letter = roman = sub = None
        started = False
        roman_x = None
        letter_x = None                 # the column the open letter's marker is printed at

        def unit():
            k = (q, letter, roman, sub)
            if k not in units:
                units[k] = Unit(k)
                order.append(k)
            return units[k]

        # The marking pages start at the first "Question 1" whose rubric or
        # first item follows it; the numbered "points to note" before it
        # ("1. In many instances only key words are given") are not questions.
        first = None
        for i, r in enumerate(self.rows):
            m = QHEAD.match(r.segs[0].text.strip())
            if m and int(m.group(1) or m.group(2)) == 1 and r.segs[0].x0 < 0.2 * self.width:
                ahead = ' '.join(x.text for x in self.rows[i:i + 4])
                if re.search(r'eleven|\(a\)', ahead, re.I) and not re.search(r'key words|instances', ahead):
                    first = i
                    break
        if first is None:
            raise ValueError(f'{self.path}: no Question 1 found')
        rows = self.rows[first:]
        for idx, r in enumerate(rows):
            segs = list(r.segs)
            text = r.text
            nxt = rows[idx + 1] if idx + 1 < len(rows) else None
            if self.era == 'A' and nxt is not None and nxt.page == r.page and 0 < nxt.base - r.base < 10 \
                    and len(text) <= 12 and r.x0 > nxt.x0 + 20 \
                    and (MARKER.match(nxt.segs[0].text.strip()) or nxt.segs[0].text.strip().startswith('[')) \
                    and not any(self._is_cell_seg(s, r) for s in segs):
                # The numerator of a fraction in the next part's reprint, set above its line ("GM" over
                # "(c) In the equation g = d² what does G represent?", 2013 Ordinary p4), or in a note ("W" over
                # "[Allow P = ₜ for …(3) ...]", 2021 Higher p5): not this part's answer.
                continue
            if self.era == 'B' and q is not None and segs and segs[0].x0 < 0.1 * self.width:
                # The later schemes re-head a letter with its question's number and no dot: "6(b)The diagram
                # shows the electric field ...", "12(c)(i) Define heat of combustion.", "12 (d) In crystalline
                # solids ..." (2024 Higher pp16-32, at the head column, x 22-36). QHEAD wants "6." and the
                # letters were read into Q6(a) and Q12(a). The number is the open question's; the letter opens.
                nh = re.match(rf'^(\d{{1,2}})\s*(?=\(\s*{LETTER_RE}\s*\))', segs[0].text.strip())
                if nh and int(nh.group(1)) == q:
                    segs[0] = Seg(**{**segs[0].__dict__, 'text': segs[0].text.strip()[nh.end():]})
            # A question head: "QUESTION 1", "Question 1", "1.", "3. (a) (i)".
            m = QHEAD.match(segs[0].text.strip()) if segs else None
            if m and segs[0].x0 < 0.2 * self.width:
                n = int(m.group(1) or m.group(2))
                rest = segs[0].text.strip()[m.end():].strip()
                plausible = (q is None and n == 1) or (q is not None and n in (q + 1, q + 2))
                if self.era == 'A' and q is not None and n == q and re.match(rf'^\(\s*{LETTER_RE}\s*\)', rest):
                    # The older Higher schemes head each part of a choice question with its own line
                    # ("Question 6 (a)", "Question 12(c)", 2010-2023 Q6 and Q12): the letter opens there.
                    letter, roman, sub, roman_x = None, None, None, None
                    segs[0] = Seg(**{**segs[0].__dict__, 'text': rest})
                    plausible = False
                if plausible:
                    q, letter, roman, sub, started = n, None, None, None, True
                    roman_x = None
                    if rest:
                        segs[0] = Seg(**{**segs[0].__dict__, 'text': rest})
                    else:
                        segs = segs[1:]
                    if not segs:
                        continue
            if not started:
                continue
            # Part markers at the start of the row (each may be its own segment).
            restart = None
            while segs:
                head = segs[0].text.strip()
                if BARE_MARKER.match(head) and segs[0].x0 < 0.2 * self.width:
                    head = '(' + head
                mm = MARKER.match(head)
                if not mm:
                    break
                tok = mm.group(1)
                is_roman = re.fullmatch(ROMAN_RE, tok) is not None
                is_letter = re.fullmatch(LETTER_RE, tok) is not None
                if is_roman and is_letter and self.era == 'A' and letter == 'h':
                    # Older era: the census (read here, not passed in) says. Romans never run backwards, so
                    # an "(i)" after (h)'s "(ii)" is the letter (2023 Higher Q7: "(h) Identify (i) the
                    # conjugate acid, (ii) the conjugate base" then "(i) Copy, complete and balance", p21).
                    leaves = self._leaves()
                    is_roman = roman is None and not ((q, 'i', None) in leaves and (q, 'h', 'i') not in leaves)
                elif is_roman and is_letter and self.era == 'B' and letter == 'h' and letter_x is not None:
                    # The later schemes set a letter's own romans indented from its marker: (h)'s "(i) amplitude
                    # = 8 (m)" and "(ii) frequency" at x 64 under "(h)" at x 36, then the letter "(i) What
                    # thermometric property ..." back at x 36 (2024 Higher pp5-6). The column says which.
                    is_roman = segs[0].x0 > letter_x + 15
                elif is_roman and is_letter:          # "(i)": letter i or roman i
                    is_roman = not (letter == 'h' and roman is None and (q, 'h', 'i') not in self.census) \
                        and not (letter == 'h' and (q, 'i', None) in self.census and (q, 'h', 'i') not in self.census)
                if is_roman and letter is not None or (is_roman and letter is None and tok != 'i'):
                    if roman is not None and tok == 'a':
                        pass
                    if self.era == 'A' and roman in ROMANS and tok in ROMANS \
                            and ROMANS.index(tok) <= ROMANS.index(roman) and (q, letter, tok, None) in units:
                        restart = tok
                    roman, sub = tok, None
                    roman_x = segs[0].x0
                elif tok in 'abcd' and roman is not None and roman_x is not None and segs[0].x0 > roman_x + 5 \
                        and ((sub is None and tok == 'a') or (sub is not None and tok == chr(ord(sub) + 1))):
                    # A sub-letter run inside a roman opens at (a); a "(b)" with no (a) before it under
                    # this roman is the next LETTER, however far it is indented (2026 OL Q5(b), p10).
                    sub = tok
                elif is_roman and letter is None:
                    roman, sub = tok, None
                    roman_x = segs[0].x0
                else:
                    letter, roman, sub = tok, None, None
                    roman_x = None
                    letter_x = segs[0].x0
                rest = head[mm.end():].strip()
                if rest:
                    segs[0] = Seg(**{**segs[0].__dict__, 'text': rest})
                else:
                    segs = segs[1:]
            if not segs:
                continue
            if self.era == 'A':
                # A figure's own lettering, bold or not: on an embedded picture, or (on a row with no mark)
                # inside a drawn graph, diagram or ruled table ("W", "Z  Y", "Figure 18" on the reaction scheme
                # reprinted in 2021 Higher p29; the axis numbers of a specimen graph).
                priced = any(self._is_cell_seg(s, r) for s in segs) or DOT_CELL_A.search(text)
                segs = [s for s in segs if not self._in_image(s)
                        and (priced or not self._in_figure(r.page, (s.x0, s.y0, s.x1, s.y1)))]
                if not segs:
                    continue
                if restart and segs[0].bold:
                    # The romans start again under the same letter with NEW asks in the reprint's type ("(i) is
                    # used to define the ampere, (ii) causes a filament bulb to produce incandescent light?" then
                    # "(i) a 100 W filament bulb, (ii) a 25 W CFL", 2016 Higher Q6(c), p17): the second run has no
                    # address of its own and its lines would be read into the first. Every roman of the letter
                    # from that one on is marked; pc_cards refuses them. (A roman repeated before its ANSWER, in
                    # regular type, is the scheme labelling the answer, and is read into its unit as before.)
                    for k in [k for k in order if k[:2] == (q, letter) and k[2] in ROMANS
                              and ROMANS.index(k[2]) >= ROMANS.index(restart)]:
                        units[k].repeated = True
            u = unit()
            u.pages.add(r.page)
            body = [s for s in segs if not self._is_cell_seg(s, r)]
            cells = [s for s in segs if self._is_cell_seg(s, r)]
            btext = ' '.join(s.text for s in body).strip()
            ctext = ' '.join(s.text for s in cells).strip() or None
            if not ctext and SUMCELL.match(btext):
                # A cell set at the left on a row of its own ("[6]", 2026 OL Q1(k)) is still a cell.
                btext, ctext = '', btext
                cells = [body[0]]
            gm = GLUED_MENU.search(btext) if self.era == 'B' and not ctext and any(s.bold for s in body) else None
            if gm:
                # (See GLUED_MENU.) The options keep their words; "any N" makes pc_cards read the run as a menu.
                btext, ctext = btext[:gm.start()].rstrip(' /'), gm.group(1)
                cells = [body[-1]]
            elif self.era == 'B' and ctext and ANY_LINE.match(btext) and any(s.bold for s in body):
                # ... and the closing on a row of its own beside its cell: "Any one method  [6]" under "Geiger Muller
                # tube / ... / scintillations..etc" (2024 Ordinary Q1(q)). The closing and the cell are the cell.
                btext, ctext = '', f'{btext} {ctext}'
            if not btext and ctext:
                # A cell printed on a row of its own: it belongs to the line above.
                if self.era == 'A' and cells[0].bold:
                    if u.answers and u.answers[-1].reprint_like:
                        # ... the tariff of a further ask printed after this part's answers (below).
                        self._further_ask(u, [], ctext)
                        continue
                    u.tariff = ctext if u.tariff is None else u.tariff
                    u.tariffs.append(ctext)
                elif u.answers and u.answers[-1].cell is None:
                    u.answers[-1].cell = ctext
                else:
                    u.answers.append(Answer('', ctext, r.page, (r.x0, r.y, r.x0, r.y)))
                continue
            # A reprint row is in the reprint's type; in the later era it may hold a
            # formula in the maths font ("... in a ⁴⁰₂₀Ca²⁺ ion?") as long as its WORDS are regular type.
            words = ' '.join(s.text for s in body if not s.math)
            reprint = body and (body[0].bold if self.era == 'A'
                                else not any(s.bold for s in body)
                                and (not any(s.math for s in body) or len(re.findall(r'[A-Za-z]{3,}', words)) >= 3))
            # A reprint line may open on a bracket in the older era, where its bold type alone tells it from
            # the answers ("(converging) lens.", 2023 Higher scheme p13).
            if reprint and not u.answers and not re.match(r'^\[' if self.era == 'A' else r'^[\[(]', btext):
                inline = re.search(r'\s\(i\)\s', btext) if self.era == 'A' and roman is None else None
                if inline and '(ii)' not in btext and (q, letter, 'i') in self._leaves():
                    # A lead-in that runs into its first roman on the same line ("Define (i) force," over
                    # "(ii) work.", 2023 Higher p7) where the paper's census counts each roman an ask: the
                    # words before "(i)" are the letter's lead-in, the rest roman (i)'s own ask.
                    u.reprint.append((r.page, btext[:inline.start()].strip()))
                    roman, sub, roman_x = 'i', None, None
                    u = unit()
                    u.pages.add(r.page)
                    btext = btext[inline.end():].strip()
                u.reprint.append((r.page, btext))
                if ctext:
                    u.tariff = ctext
                    if self.era == 'A':
                        u.tariffs.append(ctext)
                continue
            mid = re.search(rf'\s\(({ROMAN_RE})\)\s', btext) if self.era == 'A' and reprint and u.answers \
                and roman in ROMANS[:-1] else None
            if mid and mid.group(1) == ROMANS[ROMANS.index(roman) + 1] and (q, letter, mid.group(1)) in self._leaves():
                # The next roman printed mid-line after a lead-in it shares with the romans after it: "What is meant
                # by (ii) the frequency,  3" under (i)'s answers, then "(iii) the wavelength, of a wave?" (2023 Higher
                # scheme p18). The words before it are the next part's lead-in (pc_cards carries them); the rest, with
                # the tariff, is roman (ii)'s own ask. (S3, narrow: the census must count that roman.)
                if btext[:mid.start()].strip():
                    u.answers.append(Answer(btext[:mid.start()].strip(), None, r.page, None, reprint_like=True))
                roman, sub, roman_x = mid.group(1), None, None
                u = unit()
                u.pages.add(r.page)
                u.reprint.append((r.page, btext[mid.end():].strip()))
                if ctext:
                    u.tariff = ctext
                    u.tariffs.append(ctext)
                continue
            if self.era == 'A' and reprint and u.answers and ctext and cells[0].bold and not btext.startswith('['):
                # A further ask printed inside the same part after its answers, with its own tariff ("What is
                # the SI unit of potential difference?  3" under (a)'s answers, 2016 Higher scheme p11; the
                # paper prints both asks in (a) with one total).
                self._further_ask(u, [(r.page, btext)], ctext)
                continue
            box = (min(s.x0 for s in body), min(s.y0 for s in body), max(s.x1 for s in body), max(s.y1 for s in body))
            mathy = any(s.math for s in body) or bool(re.search(r'[₀-₉]', btext)) \
                or bool(re.fullmatch(r'[\d\s+\-−–⁻⁺]{1,4}', btext))
            if reprint and u.answers and not ctext and not re.match(r'^[\[(]', btext):
                u.answers.append(Answer(btext, None, r.page, box, reprint_like=True))
                continue
            # A note is a bracketed remark in WORDS ("[maximum of 4 marks if graph not used]", "(method must
            # match setup described in (i))"); a bracketed line of working ("(0.310 + 0.230)(0.471)", 2025 HL
            # Q2(b)(v)) or one opening on a bracketed quantity ("[H₃O⁺] = ...", 2026 HL Q12(c)(v)) is an answer.
            wordy = len(re.findall(r'[A-Za-z]{3,}', btext)) >= 1
            note = wordy and '=' not in btext and (btext.startswith('[') or (
                btext.startswith('(') and btext.endswith(')') and not re.match(r'^\(\s*[\w.]{1,6}\s*\)', btext)))
            if note and self.era == 'B' and btext.startswith('(') and _closes_at(btext) != len(btext) - 1:
                # ... only where ONE bracket holds the whole line: "(It provides) oxygen (to breathe)" (2024 Ordinary
                # Q12(b)(iv)) and "(in a closed system ) momentum before equals momentum after / (in a closed
                # system)" (Q6(a)(i)) are answers with their optional words bracketed.
                note = False
            ordered = None
            if self.era == 'A':
                full = btext + (' ' + ctext if ctext else '')
                first = ORDERED_A.search(full)
                prev = u.answers[-1] if u.answers else None
                anyk = ANY_CLOSE_A.search(full)
                if anyk:
                    k = anyk.group(1).lower()
                    k = int(k) if k.isdigit() else WORD[k]
                    steps = [int(x) for x in re.split(r'\s*,\s*', anyk.group(2))]
                    ordered = steps if len(steps) == k else [steps[0]] * k if len(steps) == 1 else None
                    anyk = anyk if ordered else None
                if anyk:
                    # "any two… 6" closing a list of accepted answers (2013 Ordinary p13, tariff "2×6"; also
                    # "any two…. 2×6" and, at the end of the list's last line, "..., etc any one…. 6"): a menu of
                    # the lines above, each of the correct ones earning the price, as an ordered closing does.
                    if full[:anyk.start()].strip():
                        u.answers.append(Answer(full[:anyk.start()].strip(), None, r.page, box))
                    u.answers.append(Answer(full[anyk.start():], None, r.page, box, ordered=ordered))
                    continue
                if first:
                    ordered = [int(m.group(2)) for m in ORDERED_ALL_A.finditer(full[first.start():])]
                    note = False
                    if full[:first.start()].strip():
                        # The answer printed before the closing words on the same line is a line of the list.
                        pre = [s for s in body if not ORDERED_ALL_A.search(s.text)] or body
                        u.answers.append(Answer(full[:first.start()].strip(), None, r.page,
                                                (min(s.x0 for s in pre), min(s.y0 for s in pre),
                                                 max(s.x1 for s in pre), max(s.y1 for s in pre)),
                                                math=any(s.math for s in pre)))
                    btext, ctext = full[first.start():].strip(), None
                elif prev is not None and prev.ordered and ORDERED_ALL_A.match(full) \
                        and not ORDERED_ALL_A.sub('', full).strip(' ,;'):
                    # The closing line's next step printed on a line of its own: the list's closing continues.
                    prev.ordered += [int(m.group(2)) for m in ORDERED_ALL_A.finditer(full)]
                    prev.text += ' ' + full
                    continue
                if not ordered and prev is not None and prev.note and prev.text.count('[') > prev.text.count(']'):
                    # A note wrapped onto a second line ("[if 80 km per hour given instead of km per minute, allow
                    # calculation based on 1.3, 1.33, 1.333," / "to give 3.462, 3.383, 3.376, respectively]",
                    # 2023 Higher p5): one note.
                    prev.text += ' ' + full
                    continue
                dm = DOT_CELL_A.search(btext)
                if dm and not ctext and not ordered:
                    ctext = dm.group(0).strip()
                    btext = btext[:dm.start()].strip()
                if not btext and ctext and not ordered:
                    # A mark set on a line of its own under its answer, indented like the text ("…6" under
                    # "force × displacement / ... potential energy", 2023 Higher p7): the line above's cell.
                    if prev is not None and not prev.note and prev.cell is None and not prev.reprint_like:
                        prev.cell = ctext
                        continue
                if btext.startswith('[') and not ctext and not ordered:
                    # A bracketed remark in words is a note in this era even where it quotes a formula ("[allow
                    # …3 for C = εA/d]", 2023 Higher p6); a bracketed QUANTITY ("[H⁺] = ...") is not one.
                    inner = re.match(r'\[([^\]]*)', btext).group(1)
                    if len(re.findall(r'[A-Za-z]{3,}', inner)) >= 2:
                        note = True
                    elif btext.endswith(']') and (re.search(r'(?:…|\.{2,})\s*\(?\s*\d', inner)
                                                  or re.search(r'\(\s*[–−-]\s*\d\s*\)', inner)):
                        # ... and so is a bracketed alternative with the marks it earns ("[15 ÷ 2.2 = 6.8……3]",
                        # "[6 (kW h) …5]", 2013 Ordinary p4; "[4F ….(3)]", 2021 Higher p6) or loses ("[9 × 10²²
                        # (–1)]", 2021 Higher p19).
                        note = True
                if not ctext and not note and not ordered and self._in_figure(r.page, box):
                    # Type inside a drawn graph or table with no mark beside it is the figure's own lettering
                    # (the axis numbers and titles of the scheme's specimen graph, "2500" ... "Force (N)", 2023
                    # Higher p8; the question's table reprinted in a ruled grid), never an answer line.
                    continue
                if ctext and not btext.startswith('['):
                    # A line with a mark at its end is an answer, never a note, whatever bracket opens it
                    # ("(heat change) when one mole of hydrogen (or of a substance) ...3", 2023 Ordinary p17).
                    note = False
                if not note and u.answers and u.answers[-1].reprint_like:
                    # Lines in the reprint's type with an answer under them are a further ask of the same part
                    # that prints no tariff of its own ("Justify your answer." between the two priced answers
                    # of 2023 Higher Q3(a)(iv), p11): question words, never an answer. Only such lines at the
                    # END of a unit may be the next part's lead-in (pc_cards carries those).
                    self._further_ask(u, [], None)
            u.answers.append(Answer(btext, ctext, r.page, box, note=note, ordered=ordered, math=mathy))
        out = [units[k] for k in order]
        for n, u in enumerate(out):
            while u.further and u.further[-1][1] == len(u.answers):
                # A "further ask" with no answer under it before the next part opens is that part's lead-in
                # after all, its tariff the next parts' ("State  9, 3" over "(iv) one similarity, and" and
                # "(v) one difference", 2023 Ordinary p10): back to the tail, where pc_cards carries it on.
                start, _, tariff = u.further.pop()
                for page, text in u.reprint[start:]:
                    u.answers.append(Answer(text, None, page, None, reprint_like=True))
                del u.reprint[start:]
                if tariff:
                    u.tariffs.remove(tariff)
                    if n + 1 < len(out):
                        out[n + 1].lead_tariff = tariff
        for u in out:
            u.answers = self._stack_fractions(u.answers)
            if self.era != 'A':
                continue
            for a in u.answers:
                closing = (ORDERED_A.search(a.text) or ANY_CLOSE_A.search(a.text)) if a.stacked else None
                if closing:
                    # A re-read line that also took in the list's closing words beside it on the page.
                    a.text = a.text[:closing.start()].strip()
                    continue
                # A line re-read with its stacked fractions (or printed with its dots typed twice) still ends
                # in its mark ("1/R = ... / 1/R = 4/9 …4", 2023 Higher p6): the mark is the cell, not words.
                m = DOT_CELL_A.search(a.text) if a.text and not a.note and not a.ordered else None
                if m and (a.cell is None or re.sub(r'\D', '', a.cell) == re.sub(r'\D', '', m.group(0))):
                    a.cell = a.cell or m.group(0).strip()
                    a.text = a.text[:m.start()].strip()
        return out

    def _leaves(self):
        """The paper census's leaves as (q, letter, roman), read once (older era only)."""
        if not hasattr(self, '_leaf3'):
            import paper_census as CEN
            parts, _, _ = CEN.census_merged(SUBJECT, self.year, self.level)
            self._leaf3 = {tuple(k[-3:]) for k in CEN.leaves_of(parts)}
        return self._leaf3

    def _in_figure(self, page, box):
        """Whether `box` sits inside a drawn figure on the scheme page: a cluster of eight or more vector
        drawings at least 60 x 40 points (a graph's grid and axes, a ruled table)."""
        if not hasattr(self, '_figs'):
            self._figs = {}
        if page not in self._figs:
            pg = self.doc[page - 1]
            # A page-sized background fill (2013 Ordinary p13) is not a figure.
            drawings = [d for d in pg.get_drawings() if abs(fitz.Rect(d['rect'])) < 0.5 * abs(pg.rect)]
            figs = []
            for r in pg.cluster_drawings(drawings=drawings):
                if r.width >= 60 and r.height >= 40 and \
                        sum(1 for d in drawings if fitz.Rect(d['rect']).intersects(r)) >= 8:
                    figs.append(r)
            self._figs[page] = figs
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        return any(r.x0 - 2 <= cx <= r.x1 + 2 and r.y0 - 2 <= cy <= r.y1 + 2 for r in self._figs[page])

    def _further_ask(self, u, lines, tariff):
        """A further ask inside unit u: the reprint-type lines just above it (its opening lines, filed as
        lead-in candidates) and `lines` join the reprint, after the asks already there."""
        head = []
        while u.answers and u.answers[-1].reprint_like:
            a = u.answers.pop()
            head.insert(0, (a.page, a.text))
        if u.answers:
            u.answers[-1].brk = True
        u.further.append((len(u.reprint), len(u.answers), tariff))
        u.reprint += head + lines
        if tariff:
            u.tariffs.append(tariff)

    def _stack_fractions(self, answers):
        """A formula set with a stacked fraction is printed as several rows a
        few points apart ("1" over "s = ut + ₂at²"). Where a unit's answers on
        a page hold maths, that stretch of the page is read again by
        region_text, which writes each fraction numerator/denominator on its
        own line, and each cell goes back to the line it was printed beside.
        Notes, ordered lines and lead-ins are kept as they were."""
        if not any(a.math for a in answers):
            return answers
        out = []
        i = 0
        while i < len(answers):
            a = answers[i]
            if a.note or a.ordered or a.reprint_like or not a.text or not a.bbox:
                out.append(a)
                i += 1
                continue
            run = [a]
            j = i + 1
            while j < len(answers):
                b = answers[j]
                if b.note or b.ordered or b.reprint_like or not b.text or not b.bbox or b.page != a.page \
                        or answers[j - 1].brk:
                    break
                run.append(b)
                j += 1
            if not any(x.math for x in run):
                out += run
                i = j
                continue
            x0 = min(x.bbox[0] for x in run)
            y0 = min(x.bbox[1] for x in run)
            x1 = max(x.bbox[2] for x in run)
            y1 = max(x.bbox[3] for x in run)
            lines = region_text(self.doc[a.page - 1], (x0 - 1, y0 - 1, x1 + 1, y1 + 1), lines=True,
                                inside=self.era == 'A')
            rebuilt = [Answer(ln['text'], None, a.page, (x0, ln['y0'], x1, ln['y1']), math=True, stacked=True)
                       for ln in lines if ln['text']]
            if rebuilt and run[-1].brk:
                rebuilt[-1].brk = True
            for x in run:
                if not x.cell:
                    continue
                cy = (x.bbox[1] + x.bbox[3]) / 2
                near = min(rebuilt, key=lambda r: 0 if r.bbox[1] - 1 <= cy <= r.bbox[3] + 1
                           else min(abs(cy - r.bbox[1]), abs(cy - r.bbox[3]))) if rebuilt else None
                if near is None:
                    out.append(Answer('', x.cell, a.page, x.bbox))
                elif near.cell:
                    near.cell = near.cell + ' ' + x.cell
                else:
                    near.cell = x.cell
            out += rebuilt
            i = j
        return out

    def dump(self):
        print(f'{self.year} {self.level} era {self.era}: {len(self.units)} units')
        for u in self.units:
            print(f'{u.label:16} p{sorted(u.pages)} tariff={u.tariff!r}')
            for p, t in u.reprint:
                print(f'      Q| {t[:100]}')
            for a in u.answers:
                tag = 'N' if a.note else ('O' if a.ordered else 'A')
                print(f'      {tag}| {a.text[:90]!s:90} || {a.cell or ""}{" " + str(a.ordered) if a.ordered else ""}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('year', type=int)
    ap.add_argument('level')
    ap.add_argument('--deferred', action='store_true')
    args = ap.parse_args()
    Scheme(args.year, args.level, args.deferred).dump()


if __name__ == '__main__':
    main()


START = '<!-- markbank:physics-and-chemistry-lines -->'
END = '<!-- /markbank:physics-and-chemistry-lines -->'


def md_path(year, level, deferred=False):
    return os.path.join(ROOT, 'examiner-reports', SUBJECT, 'schemes',
                        f'{year}-{level}{"-deferred" if deferred else ""}.md')


def append_md(scheme, extra_lines=()):
    """Append this reader's lines to the scheme's .md, the text the provenance gate reads.

    APPEND-ONLY and idempotent, as append-scheme-fractions.py is: the block is
    replaced on a re-run, and every line in it is a line of the scheme's own
    text layer as pc_scheme reads it (stacked fractions written a/b, raised type
    as superscript, the subset fonts' glyphs repaired by id). Nothing is typed.
    The .md itself is written by extract-scheme.py first."""
    path = md_path(scheme.year, scheme.level, scheme.deferred)
    md = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    if START in md:
        md = md[:md.index(START)].rstrip() + '\n'
    out = [START]
    for u in scheme.units:
        out.append('')
        out += [t for _, t in u.reprint]
        for a in u.answers:
            if a.text:
                out.append(a.text)
    out += ['', *extra_lines, END]
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(md.rstrip() + '\n\n' + '\n'.join(out) + '\n')
