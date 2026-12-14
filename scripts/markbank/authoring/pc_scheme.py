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
# ("Question7", printed with no space, heads the 2010 Ordinary scheme's page 13: read as "Question 6"'s tail it
# filed all fifteen items of Question 7 as Q6(a)-(o).)
QHEAD = re.compile(r'^(?:QUESTION|Question)\s*(\d{1,2})\b\.?\s*|^(\d{1,2})\s*\.\s*(?=\(|[A-Z]|$)')
# ... a closing alone on its row: "Any one method", "Any one other use", "Any two" (2024 Ordinary). A criterion
# ("Any six points plotted correctly  [6]", 2024 Ordinary Q5(a)(ii)) names more than the thing counted.
ANY_LINE = re.compile(r'^(?:\.{0,2}etc\.?\s+)?any\s+(?:\d|one|two|three|four|five|six)\b(?:\s+[a-z]+){0,2}$', re.I)
# The older schemes' dot leaders before a mark: "…", "...", and (D6) an ellipsis with a stop or two after it or the
# ellipsis set twice: "second correct….3" (2022 Higher p17, Q5(a)), "composition of the two particles … second correct….3"
# (2021 Ordinary p16, Q6(b)), "third correct ……3" (2022 Ordinary p25). Read as words, the mark was lost.
DOTS = r'(?:…+\.{0,4}|\.{2,5})'
# Era A cells: "…3", "...3", "…(–1)", and the ordered closing line.
DOT_CELL = re.compile(DOTS + r'\s*\(?\s*([–-]?\d{1,2})\s*\)?\s*$')
# ... and in the older era also a count of items at a price, "any two reflected rays correctly drawn …2×6"
# (2023 Ordinary p10).
DOT_CELL_A = re.compile(DOTS + r'\s*\(?\s*([–-]?\d{1,2}(?:\s*[×x]\s*\d{1,2})?)\s*\)?\s*$')
ORDERED = re.compile(r'(first|1st)\s+correct\s*(?:…|\.{2,4})\s*(\d{1,2})', re.I)
ORDERED_ALL = re.compile(r'(first|second|third|fourth|fifth|sixth|next|1st|2nd|3rd|4th|other|each other|remaining)'
                         r'\s+(?:two\s+|three\s+)?correct\s*(?:…|\.{2,4})\s*(\d{1,2})', re.I)
# The closing line as the older schemes also word it (era A only): "first part correct...4, second part correct
# …2" (2016 Higher p19), "= 50 (J) first correct …4, second …2" (2023 Ordinary p5, the answer before it on the
# same line), "first correct from either …6" over "second correct from other …3" (2023 Higher p16).
# ... and "any two …4, 2", the steps listed in order (2023 Ordinary p17, Q7(a), at the answer line's right).
ANY_CLOSE_A = re.compile(r'\bany\s+(one|two|three|four|five|six|\d)(?:\s+correct)?\s*(?:…\.?|\.{2,4})\s*'
                         r'(?:\d\s*[×x]\s*)?(\d{1,2}(?:\s*,\s*\d{1,2})*)$', re.I)
# (D5) ... and across the parts it names: "first part of (iii), (iv) and (v) correct …6, second part …2, last part …1"
# (2021 Ordinary p8, under Q2(b)(v)): read as an answer line, the three parts' joint card was scored on its "…1".
ORDERED_A = re.compile(r'\b(first|1st)(?:\s+part)?(?:\s+of\s+[^…\d.]{0,40}?)?\s+correct\b[^…\d]{0,25}?' + DOTS
                       + r'\s*(\d{1,2})', re.I)
# (E4) ... and a first step that counts its items, no dots before them: "first two correct 2×6, third correct …3"
# (2018 Ordinary p13, under Q6(c)'s (i), (ii) and the detection). Read as an answer line, the three asks' closing was
# lost. Outside 2023.
# (E13) ... and a closing that names what is counted, opening its line: "first ray drawn correctly …6, second ray drawn
# correctly …3" over the two rays (2019 Ordinary p9, Q3), "first line correct …5, second line correct …1" under the
# table of the images' properties (p10). Read as answer lines, they ran into the next part's cell. Outside 2023.
ORDERED_A_NAMED = re.compile(r'^\s*\[?\s*(first|1st)(?:\s+[a-z]+){1,2}\s+correct(?:ly)?\s*' + DOTS + r'\s*(\d{1,2})', re.I)
ORDERED_A_COUNT = re.compile(r'\b(first|1st)\s+(?:two|three)\s+correct\s*(?:' + DOTS + r')?\s*(\d\s*[×x]\s*\d{1,2})',
                             re.I)
# (A later step may price several items, count × price: "subsequent …3×2" three more at 2 (2023 Ordinary p26, "any
# six: first correct …9, second …6, third …3, subsequent …3×2"), "other three ...3×3" (2016 Higher p23); and a last
# step printed with no dots, "third correct ……3, fourth correct 3" (2022 Ordinary p25, D17).)
ORDERED_ALL_A = re.compile(r'\b(first|second|third|fourth|fifth|sixth|next|1st|2nd|3rd|4th|other|each other|remaining|'
                           r'subsequent|last)'
                           r'(?:\s+(?:two|three))?(?:\s+part)?(?:\s+of\s+[^…\d.]{0,40}?)?(?:\s+correct\b)?'
                           r'(?:[^…\d]{0,25}?' + DOTS + r'|(?<=correct)\s+(?=\d))\s*'
                           r'(\d{1,2}(?:\s*[×x]\s*\d{1,2})?)',
                           re.I)


def _steps(tok):
    """[3, 3] for "2×3" (count × price), [6] for "6"."""
    m = re.fullmatch(r'(\d{1,2})\s*[×x]\s*(\d{1,2})', tok.strip())
    return [int(m.group(2))] * int(m.group(1)) if m else [int(tok)]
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
# scheme p13, which TARIFF does not read), a comma allowed before the "or" ("4×3, or 2×6", 2023 Higher p18, Q6(b)(iv):
# read as reprint words, it hid the part's tariff).
_TERM = r'\d{1,2}(?:\s*[×x]\s*\d{1,2})?'
TARIFF_A = re.compile(rf'^{_TERM}(?:\s*,\s*{_TERM})*(?:\s*,?\s+or\s+{_TERM}(?:\s*,\s*{_TERM})*)*$')
# An older-era reprint line whose tariff is set in the SAME text object, padded out to the right margin
# with spaces ("State the principle of conservation of momentum.            2×3", 2023 Higher scheme p5):
# the words, a run of four or more spaces, the tariff.
GLUED = re.compile(r'^(.*?\S)?\s{4,}(\S(?:.*\S)?)\s*$')
# ... or after the LAST such run where the line's own marker is padded too ("(ii)       the shape,          3", 2023
# Ordinary p20: split at the first run, "the shape, 3" read as words and the tariff was lost).
GLUED_LAST = re.compile(r'^(.*\S)\s{4,}(\S+)\s*$')
# (... and the older footers "marking scheme 2011" (2011, both levels) and "Physics & Chemistry2015", its year set
# with no space (2015 Higher): read as answer lines, they priced nothing and refused the part they ended.)
# A page number is a bare number, never the whole part of a decimal: "0.08 M sodium carbonate solution." printed low on
# 2016 Higher p8 is the second line of Q9(d)(iii), not page furniture.
FURNITURE = re.compile(r'^(?:Leaving Certificate Examination|Leaving Certificate,? \d{4}\s*$|Marking Scheme|Physics (?:and|&) Chemistry|Page \d+'
                       r'|page \d+|\d{1,2}(?![.,]\d)|Higher Level|Ordinary Level|marking scheme \d{4}'
                       r'|Physics & Chemistry\s*\d{4})\b')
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
        # (E16) The maths italic letters are counted from U+1D44E, but italic h has no code there: U+1D455 is a gap,
        # and the letter is U+210E. Read so, "E = hf" (2018 Ordinary Q7(h)) showed an empty box for h. No live card
        # holds the gap (checked 11 Dec 2026).
        out[k] = v.replace('\U0001D455', '\u210e')
    return out


SUBJECT_GLYPHS = _subject_glyphs()
# Survivors the id-derived map cannot name, each settled by cropping the glyph at
# 200 dpi and looking (2026 Higher scheme p11, CambriaMath, "≈24 °", "≈90 s").
SUBJECT_GLYPHS.update({'\u0d4e': '≈'})
# ... and three Cambria glyphs drawn with no ToUnicode, reported as chr(glyph id), cropped at 200 dpi and looked at,
# 10 December 2026, each where the font's own glyph order puts it among the map's entries (𝐶 3004 ... 𝑧 3053,
# 𝜃 3087, 𝜋 3095): 3034 𝑔 ("T = 2π√(l/g)", 2021 Ordinary scheme p9; it reads 𝑔 where its ToUnicode is sane, 2016
# Higher), 3084 𝜀 ("C = εA/d", 2022 Higher p7), 3090 𝜆 ("T½ = ln2/λ", 2019 Higher p7). No 2024-2026 PDF holds them.
SUBJECT_GLYPHS.update({'\u0bda': '𝑔', '\u0c0c': '𝜀', '\u0c12': '𝜆'})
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


# The 2011 and 2012 Ordinary schemes embed SymbolMT with no ToUnicode: the text layer reports each glyph's id as the
# character (chr(117) "u" for ×). Each id cropped at 150 dpi and looked at, 10 December 2026: "28 ÷ 230" (2011 OL p3),
# "[1/5 + 1/5" (p4), "F ∝ ma" (p5), "1/4 − 1/12" (p7), "temperature θ" (p9), "3 Ω" (p10), "14/(152−5) × 100" (p14),
# "4πε d²" (2012 OL p5), "ΔH = −" (p18). No other scheme or paper sets ASCII codes in a Symbol font.
SYMBOL_CID = {'\x0e': '+', '\x10': '\u2212', "'": '\u0394', ':': '\u03a9', 'H': '\u03b5', 'S': '\u03c0', 'T': '\u03b8',
              'u': '\u00d7', 'v': '\u221d', 'y': '\u00f7'}


def symbol_text(text, font):
    """A span's text with its Symbol-font (and Wingdings reaction-arrow) characters read as printed."""
    f = font.replace(' ', '')
    if f.startswith('Symbol'):
        return ''.join(SYMBOL_PUA.get(ord(c), SYMBOL_CID.get(c, c)) for c in text)
    if 'Wingdings' in f and 'Wingdings2' not in f and 'Wingdings3' not in f:
        # (The 2012 Ordinary scheme's Wingdings-Regular reaches the text layer as "Æ" for the same arrow, cropped
        # at 110 dpi and looked at, 10 December 2026: "CaCO₃ + 2HCl → CaCl₂ + CO₂ + H₂O", p13; six in that scheme,
        # in no other paper or scheme. Wingdings prints no letters.)
        return text.replace('\uf0e0', '\u2192').replace('\u00c6', '\u2192')
    return text


def _toks(text):
    """Word and number tokens, lower case (the census check of D1/D15)."""
    return re.findall(r'[0-9]+|[a-z][a-z0-9]*', text.lower())


def _word_bullet(spans):
    """A word-processor bullet set as an ASCII "o" in Courier New at a line's start ("o mass is the amount of matter
    in an object / ...", 2023 Higher scheme p17; "o sodium loses an electron ...", p28; the only four in the
    2010-2026 schemes and papers): not the line's words. Blanked in place; the spans left are returned."""
    if spans and 'Courier' in spans[0].get('font', '') and spans[0]['text'].strip() == 'o' and len(spans) > 1:
        spans[0]['text'] = ''
        return spans[1:]
    return spans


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
    tail: tuple = None    # (x0, x1) of its last glyph (page_segments' `chunks`)
    lead: bool = False    # its first glyph is a space: a word begins here (page_segments' `chunks`)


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
    if m and not (TARIFF_A.match(PRL._norm(m.group(2))) or DOT_CELL.fullmatch(PRL._norm(m.group(2)))):
        m = GLUED_LAST.match(raw) or m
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


def _join_chunks(segs):
    """The 2011 papers set every line in short chunks, each opening on the glyph the chunk before it closed on, at
    the same x ("Describe ho" + "ow the liquid" + "d level in the", 2011 Higher paper p7; 349 such joins in the
    Higher paper, 81 in the Ordinary), or straight after it mid-word ("the ma" + "ss number", p6): read apart, the
    lift saw "Describe ho ow the liquid d level" and lost the ask. A segment on the same baseline whose first glyph
    stands where the one before it ends goes on in it: the same character at the same x once, or, on a page set in
    such chunks, a letter set against a letter with no gap (0.1 pt) with no space between (elsewhere a nuclide's
    symbol may touch the next word, "⁶⁶₃₃Ga and", 2017 Ordinary paper).
    (Pass 9, 14 Dec 2026, 2011 Higher paper pp6-7.) In that no-gap rule a digit counts as a letter ("Figure 1" + "2,"
    read "Figure 1 2,"), the chunks may overlap by a hair (0.13 pt: "chlor" + "ine"), a closing mark set against a
    letter or digit goes on in it ("carbonate" + ", supplied"), and a chunk that OPENS on a space glyph begins a new
    word and is never glued ("fill" + " the pipette" read "fillthe")."""
    def pairs(rows):
        for i in range(1, len(rows)):
            p, s = rows[i - 1], rows[i]
            if p.tail is not None and p.page == s.page and abs(p.base - s.base) < 0.6 and p.text and s.text:
                yield i, p, s
    order = sorted(segs, key=lambda s: (round(s.base, 1), s.x0))
    chunked = any(abs(s.x0 - p.tail[0]) < 0.6 and p.text[-1] == s.text[0] and s.text[0].strip()
                  for _, p, s in pairs(order))
    if not chunked:
        return segs
    out = []
    for s in order:
        p = out[-1] if out else None
        join = None
        if p is not None and p.tail is not None and p.page == s.page and abs(p.base - s.base) < 0.6 \
                and p.text and s.text:
            if abs(s.x0 - p.tail[0]) < 0.6 and p.text[-1] == s.text[0] and s.text[0].strip():
                join = p.text + s.text[1:]
            elif -0.2 < s.x0 - p.tail[1] < 0.1 and not s.lead and p.text[-1].isalnum() \
                    and (s.text[0].isalnum() or s.text[0] in ',.;:?)'):
                join = p.text + s.text
        if join is not None:
            out[-1] = Seg(**{**p.__dict__, 'x1': s.x1, 'y0': min(p.y0, s.y0), 'y1': max(p.y1, s.y1),
                             'text': join, 'tail': s.tail})
            continue
        out.append(s)
    return out


def _page_dict(page, glyphs=None, **kw):
    """PRL._page_dict, with a span the PDF stores right to left read in printed order: its glyphs' origins run
    leftwards, so "1.5" read "5.1", "3.12" ".312" and "41.8" "418." (2010-2016 schemes: 2014 Higher pp9-24, 2013
    Higher, 2016 Higher p12; reader pass 7). A span with one glyph, or glyphs in reading order, is untouched."""
    raw = PRL._page_dict(page, glyphs, **kw)
    for b in raw['blocks']:
        for ln in b.get('lines', []):
            for sp in ln['spans']:
                xs = [ch['origin'][0] for ch in sp.get('chars', []) if ch['c'].strip()]
                g = sp.get('glyphs') or []
                if len(xs) >= 2 and all(xs[i] > xs[i + 1] + 0.5 for i in range(len(xs) - 1)) \
                        and len(g) == len(sp.get('text', '')):
                    order = sorted(range(len(g)), key=lambda i: g[i][0])
                    sp['text'] = ''.join(sp['text'][i] for i in order)
                    sp['glyphs'] = [g[i] for i in order]
    return raw


def page_segments(page, pno, glyphs=None, split_tariff=False, chunks=False):
    """Every printed line object on the page as a Seg, text rebuilt by phys_review_lib.
    `split_tariff` (older-era schemes only): a tariff glued to its reprint line becomes a cell Seg of its own.
    `chunks` (the 2010-2023 papers): a line set in chunks that repeat their boundary glyph is one line
    (_join_chunks)."""
    segs = []
    height = page.rect.height
    unders = _underlines(page) if split_tariff else []
    for blk in _page_dict(page, glyphs)['blocks']:
        for ln in blk.get('lines', []):
            spans = _word_bullet([s for s in ln['spans'] if s['text'].strip()])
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
            tail = None
            if chunks:
                ink = [c for sp in spans for c in sp.get('chars', [])
                       if c['c'].strip() and c['bbox'][2] - c['bbox'][0] > 0.05]
                tail = (ink[-1]['bbox'][0], ink[-1]['bbox'][2]) if ink else None
                first = next((c for sp in ln['spans'] for c in sp.get('chars', [])), None)
                lead = bool(first and not first['c'].strip())
            segs.append(Seg(pno, x0, y0, x1, y1, main['origin'][1], text, _bold(spans), main['size'],
                            math=nmath * 2 >= nall, tail=tail, lead=lead if chunks else False))
    return _join_chunks(segs) if chunks else segs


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
    stray: bool = False   # older era: a stray piece of a formula, maths only by its shape (S9, _units)


@dataclass
class Unit:
    key: tuple                      # (q, letter, roman, sub)
    reprint: list = field(default_factory=list)   # [(page, text)]
    tariff: str = None              # era A: the cell beside the reprint
    tariffs: list = field(default_factory=list)   # era A: every ask's tariff, a further ask's included
    further: list = field(default_factory=list)   # era A: (reprint index, answers before, tariff) per further ask
    lead_tariff: str = None         # era A: a tariff printed on the lead-in above this part (and its siblings)
    repeated: bool = False          # era A: its roman is printed again under the same letter (a second run)
    table: bool = False             # era A: its priced lines are cells of a drawn table (S13)
    span: str = None                # era A: the last roman printed inline in this roman's own line (E7), "ii"
    answers: list = field(default_factory=list)
    pages: set = field(default_factory=set)

    @property
    def label(self):
        q, a, r, s = self.key
        return f'Q{q}' + ''.join(f'({x})' for x in (a, r, s) if x)



def region_text(page, clip, lines=False, inside=False, stats=None, glyphs=None, own_line=False, single_line=False):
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
    for blk in _page_dict(page, glyphs, clip=rect, glyph_baselines=single_line)['blocks']:
        for ln in blk.get('lines', []):
            region_spans = []
            for sp in ln['spans']:
                # Equation Editor can store both parentheses in one Symbol
                # span around an italic letter from a different span (2012
                # Ordinary p7, '(n)'). Read those glyphs at their own x positions.
                if single_line and sp.get('font', '').startswith('Symbol') and len(sp.get('glyphs', [])) > 1:
                    region_spans.extend(dict(sp, text=c, bbox=ch['bbox'], origin=ch['origin'])
                                        for ch, c in sp.get('positioned', [])
                                        if round(ch['origin'][1], 2) == round(sp['origin'][1], 2))
                else:
                    region_spans.append(sp)
            for sp in region_spans:
                t = ''.join(PRL._GLYPHMAP.get(c, c) for c in symbol_text(sp['text'], sp.get('font', '')))
                if not t.strip() or ('Courier' in sp.get('font', '') and t.strip() == 'o'):
                    # (... and a word-processor bullet, _word_bullet.)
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
        bodies = [s for s in items if not s.get('frac')] if single_line else items
        main = max(bodies or items, key=lambda s: (s['size'], len(s['t'].strip())))
        base, size = main['base'], main['size']
        if single_line and bodies:
            base = max(s['base'] for s in bodies if s['size'] >= 0.85 * size)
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
        if own_line:
            # (E9, `own_line`: older era, outside 2023) A numerator stands over its bar alone: type on a line of the
            # working above, with full-size type on its baseline either side of the bar that is no numerator itself,
            # is that line's ("× 18 ×" of "20.25 = ½ × 18 × v²" over the root's bar in "v = √(20.25 × 2 / 18)", 2018
            # Higher p15, Q6(a)(i): read as the root's numerator, the line above lost it).
            def over_bar(o):
                return any(b is not bar and b.x0 - 1.5 <= cx(o) <= b.x1 + 1.5 and o['y1'] <= b.y0 + 2.0
                           and b.y0 - o['y1'] < 14 for b in bars)
            # (Full-size type only: a stacked fraction's own small type shares a baseline with a power's raised
            # figure, "v²" before "(y₂ − y₁)/(x₂ − x₁)", 2019 Higher p6.)
            full = 0.85 * max((o['size'] for o in spans if not o.get('frac')), default=0)
            num = [i for i in num if spans[i]['size'] < full or not any(
                j not in num and abs(o['base'] - spans[i]['base']) < 1.5 and o['size'] >= full
                and (o['x1'] < bar.x0 - 1.5 or o['x0'] > bar.x1 + 1.5) and not over_bar(o)
                for j, o in enumerate(spans) if not o.get('frac'))]
        den = [i for i, s in enumerate(spans) if i not in used and bar.x0 - 1.5 <= cx(s) <= bar.x1 + 1.5
               and s['y0'] >= bar.y1 - 2.0 and s['y0'] - bar.y1 < 14]
        if not num or not den:
            continue
        # Only the nearest row above and below belongs to this bar.
        top = max(spans[i]['y1'] for i in num)
        if not single_line:
            num = [i for i in num if spans[i]['y1'] >= top - 4]
        bot = min(spans[i]['y0'] for i in den)
        den = [i for i in den if spans[i]['y0'] <= bot + 4]
        n_text = line_of([spans[i] for i in num])
        d_text = line_of([spans[i] for i in den])
        if not n_text or not d_text:
            continue
        used.update(num)
        used.update(den)
        if stats is not None:
            stats['fracs'] = stats.get('fracs', 0) + 1
        spans.append({'t': f'{wrap(n_text)}/{wrap(d_text)}', 'x0': bar.x0, 'x1': bar.x1, 'y0': bar.y0 - 4,
                      'y1': bar.y1 + 4, 'base': bar.y1 + 3.5, 'size': max(spans[i]['size'] for i in num + den) + 3,
                      'frac': True})
    rest = [s for i, s in enumerate(spans) if i not in used]
    if single_line:
        # Explicit ledger regions contain ONE typeset formula line. Its fraction
        # baselines need not match the surrounding equals signs. Read in x order,
        # keeping the fraction tokens already reconstructed from the PDF's bars.
        # Word's Equation Editor draws a radical as three connected strokes;
        # it has no text glyph. Recognise that shape beside a fraction only.
        strokes = [item[1:] for d in page.get_drawings() for item in d['items']
                   if item[0] == 'l' and rect.contains(item[1]) and rect.contains(item[2])]
        near = lambda a, b: abs(a.x - b.x) < 0.7 and abs(a.y - b.y) < 0.7
        for a, b in strokes:
            if not (0 < b.x - a.x < 4 and -3 < b.y - a.y < 0):
                continue
            for c, d in strokes:
                if not (near(b, c) and 0 < d.x - c.x < 5 and d.y - c.y > 4):
                    continue
                for e, f in strokes:
                    if not (near(d, e) and 0 < f.x - e.x < 6 and e.y - f.y > d.y - c.y):
                        continue
                    for s in rest:
                        if s.get('frac') and 0 <= s['x0'] - f.x < 5 and f.y < s['y0'] < s['y1'] < e.y:
                            s['t'] = '√(' + s['t'] + ')'
                            s['x0'] = a.x
        return line_of(rest)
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
                 'x0': min(x['x0'] for x in r), 'x1': max(x['x1'] for x in r),
                 'base': max(r, key=lambda x: x['size'])['base']} for r in rows]
    return ' '.join(line_of(r) for r in rows).strip()


class Scheme:
    def __init__(self, year, level, deferred=False, glyphs=None, roman_under=None, letters=None):
        """`roman_under`: the census keys, used to tell letter (i) from roman (i). `letters`: a sitting ledger's
        LETTERS, {question: {scheme letter: paper letter}} (F1)."""
        self.letters = letters or {}
        self.year, self.level, self.deferred = year, level, deferred
        self.path = scheme_path(year, level, deferred)
        self.doc = fitz.open(self.path)
        self.width = self.doc[0].rect.width
        self.census = roman_under or set()
        # A sitting ledger's GLYPHS, {font: {glyph id: character}}: glyphs a subset font's ToUnicode gets WRONG, each
        # named after looking at it (phys_review_lib._page_dict), for every read of the page, fractions included.
        self.glyphs = glyphs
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
            # 2010 Higher, scheme p28 Q12(d): the printed tariff uses a dot between
            # two count-by-mark groups, "2×3. 3×2". It is a list of awards, not
            # a decimal; the five working lines beneath it print 3, 3, 2, 2, 2.
            # Keep this source repair confined to that inspected sitting and cell.
            if (year, level, deferred) == (2010, 'hl', False):
                repaired = [s for s in segs if s.page == 28 and s.bold and s.x0 > 400
                            and s.text == '2×3.3×2']
                assert len(repaired) == 1, '2010 HL Q12(d): expected the inspected dotted tariff'
                repaired[0].text = '2×3, 3×2'
            if (year, level, deferred) == (2010, 'ol', False):
                # Inspected scheme pp8/11/16: these right-hand tariffs sit too
                # close to the reprint for the generic whitespace rule.
                for page, text in [(8, '5×3'), (11, '2×3'), (16, '5, 2×2, 3×1')]:
                    found = [s for s in segs if s.page == page and s.bold and s.x0 > 430 and s.text == text]
                    assert len(found) == 1, (page, text)
                    found[0].cell = True
                # Q6(b)'s question and its tariff are printed in regular type.
                found = [s for s in segs if s.page == 11 and 429 < s.y0 < 432
                         and s.text in ('Explain the underlined term.', '6')]
                assert len(found) == 2, '2010 OL Q6(b): expected question and tariff'
                for s in found:
                    s.bold = True
                # Q6(c)(i)'s three working lines and cells use bold type, but
                # are answers. Preserve their words and the three printed 3s.
                found = [s for s in segs if s.page == 12 and 179 < s.y0 < 207]
                assert len(found) == 6, '2010 OL Q6(c)(i): expected three working lines and cells'
                for s in found:
                    s.bold = False
                # Q8's table instruction is likewise a regular-type reprint.
                found = [s for s in segs if s.page == 15 and s.text.startswith('Copy the following table')]
                assert len(found) == 1, '2010 OL Q8: expected the inspected table instruction'
                found[0].bold = True
            self.rows = []
            for pno in range(1, self.doc.page_count + 1):
                self.rows += rows_of([s for s in segs if s.page == pno])
        self.units = self._units()
        if (year, level, deferred) == (2010, 'hl', False):
            # Q8(b)(iii), scheme p20: the flame-test heading says 4×3,
            # but exactly three answer lines carry …3. Those nine marks make
            # the paper's Q8(b) total of 24. Expose the actual printed cells
            # so the three separately priced asks can remain separate cards.
            u = next(u for u in self.units if u.label == 'Q8(b)(iii)')
            priced = [a for a in u.answers if not a.note][2:]
            assert u.tariffs == ['3', '6', '4×3'] and [a.cell for a in priced] == ['…3'] * 3
            u.tariffs[-1] = ', '.join(a.cell.removeprefix('…') for a in priced)
            # Q6(d), scheme p17: the definition heading says 3, while
            # its two answer lines each print …3. The next ask prints 3;
            # together they make the paper's subtotal of 9.
            u = next(u for u in self.units if u.label == 'Q6(d)')
            priced = [a for a in u.answers if not a.note][:2]
            assert u.tariffs[:2] == ['3', '3'] and [a.cell for a in priced] == ['…3'] * 2
            u.tariffs[0] = ', '.join(a.cell.removeprefix('…') for a in priced)
        if (year, level, deferred) == (2010, 'ol', False):
            # Q8(ii) prints no heading tariff; its two definition lines each
            # carry …3. Expose that printed run to the ledger's ask splitter.
            u = next(u for u in self.units if u.label == 'Q8(ii)')
            first = [a for a in u.answers if not a.note][:2]
            assert [a.cell for a in first] == ['…3', '…3']
            u.tariffs.insert(0, f'{len(first)}×3')
        if (year, level, deferred) == (2011, 'ol', False):
            # Q4 repeats (i)/(ii) for the two thermometer symbols after its
            # earlier heat/temperature definitions. The second headings use
            # regular maths type and were read as answer cells. Each prints
            # its own 2×3, followed by two …3 answers (scheme p9).
            for label, y in [('Q4(i)', 640), ('Q4(ii)', 697)]:
                u = next(u for u in self.units if u.label == label)
                heading = [a for a in u.answers if a.page == 9 and a.bbox
                           and y < a.bbox[1] < y + 2 and a.cell == '2×3']
                assert len(heading) == 1, (label, 'expected inspected symbol tariff')
                assert [a.cell for a in u.answers if a.page == 9 and a.bbox
                        and a.bbox[1] > y and a.cell == '…3'][-2:] == ['…3', '…3']
                u.tariffs.append(heading[0].cell)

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
        if s.x0 < 0.55 * self.width and not (
                # (E16) ... the older era's two-column pages (a figure at the right) put a bold tariff nearer the middle:
                # "2×3" at x 288 beside "that will conduct a larger current." (2018 Ordinary p10, Q5(b)(iii)'s further
                # ask), read as words of the reprint. A lone bold tariff 60 points clear of the words before it.
                self.era_hint == 'A' and self.year <= 2022 and row is not None and s.bold and s.x0 >= 0.4 * self.width
                and (TARIFF.match(t) or TARIFF_A.match(t))
                and s.size >= 0.85 * max(o.size for o in row.segs)
                and not any(o is not s and o.x0 < s.x0 < o.x1 for o in row.segs)
                and not self._in_figure(s.page, (s.x0, s.y0, s.x1, s.y1))
                and any(o.x1 <= s.x0 and o.text.strip() for o in row.segs)
                and s.x0 - max(o.x1 for o in row.segs if o.x1 <= s.x0 and o.text.strip()) >= 60):
            return False
        if SUMCELL.match(t) or ANYCELL.match(t) or DOT_CELL.fullmatch(t) \
                or re.fullmatch(r'\[\s*any\s+\w+\s*\]\s*\[[^\]]+\]', t, re.I):
            return True
        # A bare tariff ("2×3", "4, 2", "6") stands alone in the far-right marks
        # column, and only in the older era; a row holding several numbers is a
        # TABLE row ("r (degrees) 20 26 33 38 42 44"), never a cell.
        if self.era_hint == 'A' and (TARIFF.match(t) or TARIFF_A.match(t)) \
                and (s.x0 >= 0.5 * self.width or (self.year <= 2022 and s.x0 >= 0.4 * self.width)):
            # (A nuclide's raised or lowered number in the row, set small, is not a table's number: "How many (i)
            # protons, (ii) neutrons are there in ¹¹₅B?  4, 2", 2021 Ordinary p19, kept its tariff as words.)
            big = max(o.size for o in row.segs) if row is not None else 0
            if row is not None and sum(1 for o in row.segs if re.fullmatch(r'[\d.,\s×x]+', o.text.strip())
                                       and o.size >= 0.85 * big) > 1:
                return False
            if s.x0 >= 0.8 * self.width:
                return True
            # (Pass 8) A wide tariff set flush right starts left of the column: "2×6" at x 470-487, on a row of its
            # own under "(i) Name the glassware labelled A and B." (2010 Ordinary p17), was read as a second line of
            # the reprint, and the lift of every part after it failed.
            if self.year <= 2013 and s.bold and row is not None and s.x0 >= 0.75 * self.width \
                    and s.x1 >= 0.8 * self.width and len([o for o in row.segs if o.text.strip()]) == 1:
                return True
            # A page set in two columns, a figure on the right, puts the marks column mid-page ("3×3" at
            # x 345 beside "Identify pieces of apparatus A, B and C.", 2023 Ordinary p22): a bold tariff
            # standing clear of the words before it is still the tariff.
            before = [o for o in (row.segs if row is not None else []) if o.x1 <= s.x0 and o.text.strip()]
            return s.bold and bool(before) and s.x0 - max(o.x1 for o in before) >= 30
        return False

    def _hidden(self, s):
        """Whether a segment is painted over by a white box drawn after it (S12): "State (ii) the shape," at the
        foot of 2023 Ordinary p19 lies under the white frames of the three BF₃ drawings (drawn later in the page's
        paint order) and is printed again, visible, at the top of p20; read twice, (ii) read as two runs."""
        if not hasattr(self, '_covers'):
            self._covers = {}
        if s.page not in self._covers:
            pg = self.doc[s.page - 1]
            # (A glyph's origin may stand a hair outside the box it is painted under: 1 pt either way.)
            boxes = [(fitz.Rect(d['rect']) + (-1, -1, 1, 1), d['seqno']) for d in pg.get_drawings()
                     if d.get('fill') is not None and 'f' in (d.get('type') or '') and min(d['fill']) >= 0.95]
            # Every printed character with its place in the paint order (a span's box may start on padding).
            chars = [(fitz.Point(c[2]), t['seqno']) for t in pg.get_texttrace() for c in t['chars']
                     if chr(c[0]).strip()] if boxes else []
            self._covers[s.page] = (boxes, chars)
        boxes, chars = self._covers[s.page]
        if not boxes:
            return False
        own = [(pt, n) for pt, n in chars if s.x0 - 0.5 <= pt.x <= s.x1 + 0.5 and s.y0 - 1 <= pt.y <= s.y1 + 1]
        return bool(own) and all(any(b.contains(pt) and m > n for b, m in boxes) for pt, n in own)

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
        num_above, consumed = {}, set()
        for idx, r in enumerate(rows):
            if idx in consumed:
                continue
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
                num_above[idx + 1] = r
                continue
            prv = rows[idx - 1] if idx else None
            if self.era == 'A' and prv is not None and prv.page == r.page and 0 < r.base - prv.base < 7 \
                    and re.fullmatch(r'[\d\s]{1,5}', text) and prv.segs[-1].bold and prv.x0 <= r.x0 <= prv.segs[-1].x1 \
                    and not any(self._is_cell_seg(s, r) for s in segs):
                # ... and a number set just below a line of the reprint, inside it, is that line's lowered type: the
                # atomic number of "B" in "How many (i) protons, (ii) neutrons, are in an atom of ¹¹₅B?" (2011 Ordinary
                # p14). Read as an answer line it ran into (i)'s cell, a false joint card.
                continue
            if self.era == 'A' and not any(self._is_cell_seg(s, r) for s in segs) \
                    and any(self._nuclide_numbers_of(r, nb) for nb in (prv, nxt)):
                # (D2) ... and the raised and lowered numbers of a nuclide set in the reprint's line, a row of their own
                # just above or below it: "²³⁵ ¹ ¹⁴⁴ ⁸⁹ ¹" over and "₉₂ ₀ ₅₆ w ₀" under "Consider the nuclear reaction:
                # U + n → Ba + Kr + x n + energy." (2021 Higher scheme p19, Q6(d)). Read as answer lines they took
                # the reprint line with them when re-read (_stack_fractions) and the second reaction's words became
                # an answer, so the letter's six asks were read as eight. The paper gives the ask's words.
                continue
            if self.era == 'A' and self.year <= 2022 and q is not None and (self._eq_row(rows, idx) or (
                    re.fullmatch(r'[\s\d⁰-⁹₀-₉⁺⁻₊₋?.,+ࠀ-ࣿ\U0001D400-\U0001D7FF]+', text)
                    and any(0 <= j < len(rows) and rows[j].page == r.page and abs(rows[j].base - r.base) < 9
                            and self._eq_row(rows, j) for j in (idx - 2, idx - 1, idx + 1, idx + 2)))):
                # (E3) The question's own equation, printed in the reprint with its nuclides' numbers set apart and only
                # some of its symbols in the reprint's bold: "²³⁵₉₂U + ¹₀n → ¹⁴⁰₅₄Xe + X + 2¹₀n + energy  3×3" under
                # "Identify X, y and z in the following nuclear reaction:" (2019 Higher p19, Q6(d)); "U + n ⟶ Kr + Ba +
                # 3n + energy  3" under "(n) What name is given to the following type of nuclear reaction?" (2018
                # Higher p6). Read as an answer line, its bold tariff became that line's price and the ask's tariff
                # was lost. The paper prints the equation (a ledger crops it); its tariff is the ask's.
                cell = ' '.join(s.text for s in segs if self._is_cell_seg(s, r)).strip()
                if cell and self._eq_row(rows, idx):
                    u = unit()
                    if u.answers and u.answers[-1].reprint_like:
                        self._further_ask(u, [], cell)
                    elif not u.answers:
                        u.tariff = u.tariff or cell
                        u.tariffs.append(cell)
                continue
            if self.era == 'A':
                segs = [s for s in segs if not self._hidden(s)]
                if not segs:
                    continue
                text = ' '.join(s.text for s in segs)
            if self.era == 'A' and self.year <= 2022 and (text.strip() == 'Blank Page' or self._figure_labels(rows, idx)):
                # (E11) Page furniture "Blank Page" (2019 Ordinary p27, read as a note of Q12(c)(ii)), and a figure's own
                # labels set across it above its caption, "rod A        rod B" over "Figure 11" (p16): read as an
                # answer of Q6(d), its unpriced line ran into the romans' closing and pulled the letter into their
                # joint card.
                continue
            if self.era == 'A' and segs and segs[0].text.strip().startswith('['):
                # (S9) ... the note is read again with that fraction, its denominator too where it is set on a row
                # of its own just below ("0.693" over "[allow t½ = for …2]" over "λ", 2023 Ordinary p15: the note
                # read "[allow t½ = for …2]" and "λ" became an answer line).
                below = nxt if nxt is not None and nxt.page == r.page and 0 < nxt.base - r.base < 12 \
                    and len(nxt.text) <= 8 and not re.search(r'[A-Za-z]{2}', nxt.text) and nxt.x0 > r.x0 + 10 \
                    and not any(self._is_cell_seg(s, nxt) for s in nxt.segs) else None
                above = num_above.get(idx)
                body = [s for s in segs if not self._is_cell_seg(s, r)]
                if (above is not None or below is not None) and body:
                    st = {}
                    got = region_text(self.doc[r.page - 1], (min(s.x0 for s in body) - 1, (above or r).y - 1,
                                                             max(s.x1 for s in body) + 1, (below or r).y1 + 1),
                                      lines=True, inside=True, stats=st, glyphs=self.glyphs)
                    if st.get('fracs') and len(got) == 1 and got[0]['text'].startswith('['):
                        segs = [Seg(**{**body[0].__dict__, 'x1': max(s.x1 for s in body), 'text': got[0]['text']})] \
                            + [s for s in segs if self._is_cell_seg(s, r)]
                        text = ' '.join(s.text for s in segs)
                        if below is not None:
                            consumed.add(idx + 1)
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
                if not is_roman and q in self.letters:
                    # (R7) A key may name the marker's printing: 'g2' is the question's second "(g)" (2013 Higher
                    # Q11: the scheme prints (h) as a second "(g)", scheme p26).
                    seen = self.__dict__.setdefault('_letter_seen', {})
                    seen[(q, tok)] = seen.get((q, tok), 0) + 1
                    nth = f'{tok}{seen[(q, tok)]}'
                    if nth in self.letters[q]:
                        self.letters[q][tok + '#'] = self.letters[q][nth]
                        tok = tok + '#'
                if not is_roman and tok in self.letters.get(q, {}):
                    # (F1) The sitting ledger's LETTERS: the scheme letters this ask other than the paper does. A
                    # marker given the open letter's own name is read as more of that letter (S6 below): 2016
                    # Ordinary's "(b) Define pH." is printed in the paper's Q9(a), after (iv), and its "(c) Define
                    # reduction" is the paper's Q9(b). The open letter's name reopens the letter itself: its asks are
                    # the letter's own, after its romans.
                    tok = self.letters[q][tok]
                    if tok is None:
                        # (R7) ... or no letter at all: the paper prints the question's romans with no letter, where
                        # the scheme heads them "(a)" and "(b)" (2012 Higher Q4, scheme pp9-10). The marker is
                        # dropped; the romans after it are the question's own.
                        letter, roman, sub, roman_x = None, None, None, None
                        rest = head[mm.end():].strip()
                        if rest:
                            segs[0] = Seg(**{**segs[0].__dict__, 'text': rest})
                        else:
                            segs = segs[1:]
                        continue
                    if tok == letter:
                        roman = sub = None
                if is_roman and is_letter and self.era == 'A' and letter == 'h':
                    # Older era: the census (read here, not passed in) says. Romans never run backwards, so
                    # an "(i)" after (h)'s "(ii)" is the letter (2023 Higher Q7: "(h) Identify (i) the
                    # conjugate acid, (ii) the conjugate base" then "(i) Copy, complete and balance", p21).
                    leaves = self._leaves()
                    is_roman = roman is None and not ((q, 'i', None) in leaves and (q, 'h', 'i') not in leaves)
                    words = segs[0] if head[mm.end():].strip() else (segs[1] if len(segs) > 1 else None)
                    if words is not None and not words.bold and tok == 'i' \
                            and ((q, 'h', 'i') in leaves or (q, 'h') in leaves or (q, 'h', None) in leaves):
                        # ... but an "(i)" opening the ANSWERS in regular type labels (h)'s first answer, wherever
                        # (h)'s romans stood: "(i) height / volume / length //" under "What thermometric property is
                        # used in (i) a liquid in glass thermometer, (ii) a constant-volume gas thermometer?" (2016
                        # Higher Q1(h), p5); the letter (i) is the next "(i)" in the reprint's bold ("(i) What are the
                        # two fixed points ...?"). Read as the letter, (h)'s answers became letter (i)'s.
                        is_roman = True
                    elif is_roman and words is not None and words.bold and tok == 'i' and self.year <= 2022 \
                            and (q, 'i', None) in leaves and (q, 'h', None, None) in units \
                            and units[(q, 'h', None, None)].answers \
                            and self._census_holds((q, 'i', None), head[mm.end():].strip() or words.text):
                        # (F5) ... and an "(i)" opening a new bold ask AFTER (h)'s answers is the letter, where (h)
                        # printed its romans inside its sentence ("What is the conjugate base of each of the following
                        # species: (i) H₃O⁺, (ii) HCO₃⁻?") and the paper's letter (i) holds these words: "(i) Explain
                        # why boron trifluoride (BF₃) does not have a dipole moment." (2017 Higher p21) was read as
                        # (h)'s roman (i).
                        is_roman = False
                elif is_roman and is_letter and self.era == 'B' and letter == 'h' and letter_x is not None:
                    # The later schemes set a letter's own romans indented from its marker: (h)'s "(i) amplitude
                    # = 8 (m)" and "(ii) frequency" at x 64 under "(h)" at x 36, then the letter "(i) What
                    # thermometric property ..." back at x 36 (2024 Higher pp5-6). The column says which.
                    is_roman = segs[0].x0 > letter_x + 15
                elif is_roman and is_letter:          # "(i)": letter i or roman i
                    is_roman = not (letter == 'h' and roman is None and (q, 'h', 'i') not in self.census) \
                        and not (letter == 'h' and (q, 'i', None) in self.census and (q, 'h', 'i') not in self.census)
                if self.era == 'A' and self.year <= 2022 and is_roman and roman in ROMANS and tok in ROMANS \
                        and ROMANS.index(tok) <= ROMANS.index(roman) and (q, letter, roman, None) in units \
                        and units[(q, letter, roman, None)].further \
                        and all(re.match(rf'^\(\s*{ROMAN_RE}\s*\)\s*:', a.text) for a in
                                units[(q, letter, roman, None)].answers[units[(q, letter, roman, None)].further[-1][1]:]) \
                        and re.match(r'^\s*:', head[mm.end():]) and not segs[0].bold:
                    # (E4) An earlier roman printed in regular type with a colon, labelling an ANSWER of the open part's
                    # further ask: "(i): addition …3", "(ii): substitution …3" under "Classify each of these reactions
                    # as an addition or a substitution reaction.  2×3", asked after (c)(ii) (2019 Higher p29). Read as
                    # markers, the answers went back to (i) and (ii) and the classification had none. The marker stays
                    # in the answer's words.
                    break
                if is_roman and letter is not None or (is_roman and letter is None and tok != 'i'):
                    if roman is not None and tok == 'a':
                        pass
                    if self.era == 'A' and tok == roman and roman in ROMANS[1:-1] and (q, letter, tok, None) in units \
                            and units[(q, letter, tok, None)].answers:
                        # (D1) The open roman printed AGAIN over a new ask in the reprint's type, its answers already
                        # read: the scheme misnumbered one of the two, where the paper's census counts a roman the
                        # scheme has not opened and holds the words of each ask under its own number. "(vi) State a
                        # safety precaution taken during this preparation.  6" after (vi)'s drawing (2021 Higher
                        # scheme p30): the paper prints (vii), so the repeated marker is the next roman. "(vii) Copy,
                        # complete and balance the chemical equation ..." then "(vii) Use the data to calculate ..."
                        # (2012 Ordinary p17): the paper prints the equation as (vi), so the FIRST was misnumbered and
                        # the open unit takes the roman before it. Read as a restart, the two asks were one unit. (A
                        # roman repeated before its answers, in regular type, labels the answer and is read as
                        # before; a second run of romans whose words the census does not hold so, "(i) velocity,
                        # (ii) acceleration," then "(i) the acceleration of the walrus", 2013 Ordinary p6, too.)
                        words_seg = segs[0] if head[mm.end():].strip() else (segs[1] if len(segs) > 1 else None)
                        new_words = head[mm.end():].strip() or (segs[1].text if len(segs) > 1 else '')
                        prv_r, nxt_r = ROMANS[ROMANS.index(tok) - 1], ROMANS[ROMANS.index(tok) + 1]
                        open_u = units[(q, letter, tok, None)]
                        if words_seg is not None and words_seg.bold:
                            if (q, letter, prv_r) in self._leaves() and (q, letter, prv_r, None) not in units \
                                    and self._census_holds((q, letter, prv_r), ' '.join(t for _, t in open_u.reprint)) \
                                    and self._census_holds((q, letter, tok), new_words):
                                del units[(q, letter, tok, None)]
                                open_u.key = (q, letter, prv_r, None)
                                units[open_u.key] = open_u
                                order[order.index((q, letter, tok, None))] = open_u.key
                            elif (q, letter, nxt_r) in self._leaves() and (q, letter, nxt_r, None) not in units \
                                    and self._census_holds((q, letter, nxt_r), new_words):
                                tok = nxt_r
                    if self.era == 'A' and self.year <= 2022 and roman in ROMANS[:-1] and tok in ROMANS \
                            and ROMANS.index(tok) < ROMANS.index(roman) and (q, letter, tok, None) in units:
                        # (E6) An EARLIER roman printed again over a new ask in the reprint's type, where the census
                        # holds the roman after the open one unopened with these words: "(ii) What mass of lead was
                        # formed?  2×3" after (iii) (2019 Higher scheme p28), the paper's (iv). Read as a restart, the
                        # ask went into (ii) and (iv) had no card.
                        words_seg = segs[0] if head[mm.end():].strip() else (segs[1] if len(segs) > 1 else None)
                        new_words = head[mm.end():].strip() or (segs[1].text if len(segs) > 1 else '')
                        nxt_r = ROMANS[ROMANS.index(roman) + 1]
                        if words_seg is not None and words_seg.bold and (q, letter, nxt_r) in self._leaves() \
                                and (q, letter, nxt_r, None) not in units \
                                and self._census_holds((q, letter, nxt_r), new_words):
                            tok = nxt_r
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
                elif self.era == 'A' and tok == letter and roman is not None:
                    # (S6) The open letter's marker printed again after its romans have begun, at the head of a new
                    # page: "(b) Lithium chloride (LiCl) is an ionic solid ..." at the top of 2023 Higher p25, after
                    # (b)(iii) on p24. The paper prints those words after (iii), as (iv)'s lead-in; read as the
                    # letter's own words they headed every roman of (b). The roman stays open; the words are its
                    # tail, which pc_cards carries on to the next roman.
                    pass
                elif self.era == 'A' and self.year <= 2022 and not is_roman and q is not None \
                        and not any(k[0] == q and k[1] == tok for k in self._leaves()) \
                        and (re.match(r'^\s*=', head[mm.end():]) or (letter is not None and tok != chr(ord(letter) + 1)
                                                                      and not segs[0].bold)):
                    # (E5) A bracketed quantity opening a line of working, "(m) = 0.018884 × 1.660 5402 × 10⁻²⁷ = ..."
                    # under 2019 Higher Q6(d)(ii) (scheme p19), is no letter: the paper's census holds no Q6(m) and it is
                    # not the next letter. Read as a marker, (ii)'s working went to a letter (m) and (ii) had none.
                    break
                else:
                    letter, roman, sub = tok, None, None
                    roman_x = None
                    letter_x = segs[0].x0
                rest = head[mm.end():].strip()
                if rest and self.era == 'A' and self.year <= 2022 and rest.startswith(':') and not segs[0].bold:
                    # (An answer the scheme labels with its part's marker and a colon, "(i): 120", "(ii): 109.5 [104 to
                    # 109.5]" under "State the size of the bond angle found in (i) BF₃, (ii) CH₄." (2019 Ordinary p26),
                    # opens that part and keeps its label, as printed: read as ": 120" it said nothing of which part.)
                    segs[0] = Seg(**{**segs[0].__dict__, 'text': head})
                    break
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
                # (A sentence in the reprint's type is never a figure's lettering, whatever the drawings' cluster
                # reaches: "No experimental data could be obtained for the gas at a temperature of 0 K." under the
                # specimen graph of 2023 Ordinary p12, (iv)'s first line, was dropped. S14.)
                segs = [s for s in segs if not self._in_image(s)
                        and (priced or not self._in_figure(r.page, (s.x0, s.y0, s.x1, s.y1))
                             or (s.bold and len(re.findall(r'[A-Za-z]{2,}', s.text)) >= 6))]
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
            # (... and an older ask's data in brackets, set in the reprint's type with its tariff: "[Mg = 24; Ca = 40]
            # 2×3" under "What mass of magnesium will contain the same number of atoms as 8 g of calcium?" (2015
            # Higher p18), "[O = 16; Ti = 48]  4, 2" (2023 Ordinary p17): the ask's own words, not a note.)
            data = self.era == 'A' and re.match(r'^\[\s*[A-Z][a-z]?\s*=\s*\d', btext) is not None
            if reprint and not u.answers and (data or not re.match(r'^\[' if self.era == 'A' else r'^[\[(]', btext)):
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
                if self.era == 'A' and self.year <= 2022 and roman in ROMANS and sub is None and len(u.reprint) == 1:
                    # (E7) A roman's line that prints the romans after it inline, all priced by one tariff: "(i) X,
                    # (ii) Y. State and explain what is observed in each case.  4×3" (2019 Higher p29, Q11(b)). The
                    # paper's census counts (ii) an ask, but the scheme prints it nowhere else: the unit is the span
                    # (i)–(ii), carded as one (its rows as the cells price them), never (i) alone.
                    later = [m.group(1) for m in re.finditer(rf'(?<=\s)\(({ROMAN_RE})\)(?=\s)', ' ' + btext)]
                    k = ROMANS.index(roman)
                    if later and later == ROMANS[k + 1:k + 1 + len(later)] \
                            and all((q, letter, x) in self._leaves() for x in later):
                        u.span = later[-1]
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
            # (F8) ... a tariff the scheme sets in regular type beside a bold ask is still its tariff: "What is the power
            # rating of the appliance in watts?  3" after (a)'s cost answer (2017 Ordinary p13); read as an answer line,
            # the ask and its "3" were lost to the run.
            plain_tariff = self.era == 'A' and self.year <= 2022 and ctext is not None and not cells[0].bold \
                and re.fullmatch(r'\d{1,2}', ctext.strip()) is not None and all(s.bold for s in body) \
                and len(re.findall(r'[A-Za-z]{3,}', btext)) >= 4
            if self.era == 'A' and reprint and u.answers and ctext and (cells[0].bold or plain_tariff) \
                    and not btext.startswith('['):
                opened = self._unnumbered_roman(q, letter, roman, units, u, btext)
                if opened:
                    # (D3) The scheme reprints a roman WITHOUT its number: "How much potential energy was required to
                    # raise a space shuttle ...?  2×3" after the letter's own asks (2021 Higher scheme p17, Q6(a)), the
                    # paper's (i), then its (ii) and (iii) likewise. Read as further asks of the letter, the three
                    # romans and the letter's two asks were one 33-mark card. Where the census's next roman of the
                    # letter is not yet read and its words (from the paper) are these lines', they open that roman;
                    # the statements above them stay the tail the next part's lead-in is carried from.
                    nr, keep = opened
                    words = u.answers[len(u.answers) - keep:] if keep else []
                    if keep:
                        del u.answers[len(u.answers) - keep:]
                    roman, sub, roman_x = nr, None, None
                    u = unit()
                    u.pages.add(r.page)
                    u.reprint += [(a.page, a.text) for a in words] + [(r.page, btext)]
                    u.tariff = ctext
                    u.tariffs.append(ctext)
                    continue
                # A further ask printed inside the same part after its answers, with its own tariff ("What is
                # the SI unit of potential difference?  3" under (a)'s answers, 2016 Higher scheme p11; the
                # paper prints both asks in (a) with one total).
                self._further_ask(u, [(r.page, btext)], ctext)
                continue
            box = (min(s.x0 for s in body), min(s.y0 for s in body), max(s.x1 for s in body), max(s.y1 for s in body))
            stray = False
            mathy = any(s.math for s in body) or bool(re.search(r'[₀-₉]', btext)) \
                or bool(re.fullmatch(r'[\d\s+\-−–⁻⁺]{1,4}', btext))
            if self.era == 'A' and not ctext and not mathy and len(btext) <= 8 \
                    and not re.search(r'[A-Za-z]{2}', btext) and re.search(r'[A-Za-zα-ωΔΩ\d]', btext):
                # (S9) A stray piece of a formula the older schemes set as an equation object, its numerator or
                # denominator a row of its own in a font not named for maths: "t" and "v − u" around "a = ...",
                # 2012 Higher p6; "1 2", the subscripts of "V₁/T₁ = V₂/T₂", 2011 Higher p4; "λ" under "[allow
                # t½ = 0.693/λ for …2]", 2023 Ordinary p15. Its run of lines is read again with its fractions
                # (_stack_fractions), not left as an answer line of its own.
                mathy = stray = True
            if reprint and u.answers and not ctext and not re.match(r'^[\[(]', btext):
                u.answers.append(Answer(btext, None, r.page, box, reprint_like=True))
                continue
            # A note is a bracketed remark in WORDS ("[maximum of 4 marks if graph not used]", "(method must
            # match setup described in (i))"); a bracketed line of working ("(0.310 + 0.230)(0.471)", 2025 HL
            # Q2(b)(v)) or one opening on a bracketed quantity ("[H₃O⁺] = ...", 2026 HL Q12(c)(v)) is an answer.
            wordy = len(re.findall(r'[A-Za-z]{3,}', btext)) >= 1
            note = wordy and '=' not in btext and (btext.startswith('[') or (
                btext.startswith('(') and btext.endswith(')') and not re.match(r'^\(\s*[\w.]{1,6}\s*\)', btext)))
            if note and btext.startswith('(') and _closes_at(btext) != len(btext) - 1:
                # ... only where ONE bracket holds the whole line: "(It provides) oxygen (to breathe)" (2024 Ordinary
                # Q12(b)(iv)) and "(in a closed system ) momentum before equals momentum after / (in a closed
                # system)" (Q6(a)(i)) are answers with their optional words bracketed. (D11) So in the older layout:
                # "(behaves as a) wave / (has) wave (properties)" (2022 Higher Q6(b)(ii)), "(both have an) OH or
                # hydroxyl (group)" (2022 Ordinary Q7(q)) were read as notes and their menus lost an option.
                note = False
            ordered = None
            if self.era == 'A':
                full = btext + (' ' + ctext if ctext else '')
                waiting = 0         # unpriced answer lines above, since the last priced line or closing
                for x in reversed(u.answers):
                    if x.cell or x.ordered or x.brk or x.reprint_like:
                        break
                    waiting += 0 if x.note or not x.text else 1
                # (ORDERED_A_NAMED only over a list of lines it prices: with none above, "first ray refracted correctly
                # …3 second ray refracted correctly …3" (2018 Ordinary p8) is two criteria, read as before.)
                first = ORDERED_A.search(full) or (ORDERED_A_COUNT.search(full) or (ORDERED_A_NAMED.search(full)
                                                                                     if waiting else None)
                                                   if self.year <= 2022 else None)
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
                    ordered = [x for m in ORDERED_ALL_A.finditer(full[first.start():]) for x in _steps(m.group(2))]
                    note = False
                    above = next((a for a in reversed(u.answers) if not a.note), None)
                    if above is not None and above.cell and not re.search(DOTS, above.cell) and ',' in above.cell \
                            and [int(x) for x in re.findall(r'\d+', above.cell)] == ordered:
                        # (D12) The ask's tariff printed in the answers' type at the right of the answer above the
                        # closing (a note between them or not), "BO₃³⁻   6, 3, 2, 1" over "first correct …6, second correct …3, third correct…2,
                        # fourth correct…1" (2022 Higher p27, Q9(a)): the closing's own steps, not that line's price
                        # (read as its cell it was unreadable and refused the letter).
                        if not u.tariffs:
                            u.tariff = above.cell
                            u.tariffs.append(above.cell)
                        above.cell = None
                    # (The closing may open its own bracket, "[first correct…5,second correct…1]", its "[" left on the
                    # words before it: "increasing number of protons [", 2013 Higher Q7(d); and what stands before it
                    # may be a bracketed remark, a note: "[reversed …3]", Q7(a).)
                    pretext = re.sub(r'\s*\[$', '', full[:first.start()].strip())
                    if pretext:
                        # The answer printed before the closing words on the same line is a line of the list.
                        pre = [s for s in body if not ORDERED_ALL_A.search(s.text)] or body
                        u.answers.append(Answer(pretext, None, r.page,
                                                (min(s.x0 for s in pre), min(s.y0 for s in pre),
                                                 max(s.x1 for s in pre), max(s.y1 for s in pre)),
                                                math=any(s.math for s in pre),
                                                note=pretext.startswith('[') and _closes_at(
                                                    pretext.replace('[', '(').replace(']', ')')) == len(pretext) - 1))
                    btext, ctext = full[first.start():].strip(), None
                elif prev is not None and prev.ordered and ORDERED_ALL_A.match(full) \
                        and not ORDERED_ALL_A.sub('', full).strip(' ,;') \
                        and not (self.year <= 2022 and re.match(r'^\s*(?:first|1st)\b', full, re.I)):
                    # (A line opening on "first" starts a closing of its own: "first line correct …5, second line correct
                    # …1" under "first ray drawn correctly …6, second …3", 2019 Ordinary p9-10, outside 2023.)
                    # The closing line's next step printed on a line of its own: the list's closing continues.
                    prev.ordered += [x for m in ORDERED_ALL_A.finditer(full) for x in _steps(m.group(2))]
                    prev.text += ' ' + full
                    continue
                # (D16: only a note that stops mid-bracket, not one that ends on its closing bracket: "[reflection
                # instead of refraction …(–1) [sines omitted (–3)]", its first bracket never closed, swallowed "and"
                # and "the incident ray or beam, the refracted ray or beam and the normal in the same plane …6", the
                # second law of refraction, 2022 Ordinary p11.)
                # (E4, outside 2023: a note the scheme closes on ")" with no "(" left open, "[Allow dibromobenzene, etc)"
                # (2019 Higher p29, Q11(c)(ii)), is closed; and a note never closed stops at a priced line that closes no
                # bracket, "[Allow reflection, refraction, polarisation, dispersion, etc." over "any three from: orange,
                # yellow, green, blue, indigo …6" (2018 Ordinary p12, Q6(c)). Wrapped on, each swallowed the answers
                # and asks after it.)
                old_closed = self.year <= 2022 and (
                    prev is not None and prev.note and prev.text.rstrip().endswith(')')
                    and prev.text.count(')') - prev.text.count('(') == prev.text.count('[') - prev.text.count(']'))
                priced_line = self.year <= 2022 and (ctext or DOT_CELL_A.search(btext)) and ']' not in full
                if not ordered and prev is not None and prev.note and prev.text.count('[') > prev.text.count(']') \
                        and not (self.year <= 2022 and prev.text.rstrip().endswith(']')) \
                        and not old_closed and not priced_line:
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
                    elif (btext.endswith(']') or (']' in btext and not ctext)) \
                            and (re.search(DOTS + r'\s*\(?\s*\d', inner)
                                 or re.search(r'\(\s*[–−-]\s*\d\s*\)', inner)):
                        # (... or one followed on its line by the next remark's opening bracket: "[reversed …3] [",
                        # 2013 Higher Q7(a).)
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
            u.answers.append(Answer(btext, ctext, r.page, box, note=note, ordered=ordered, math=mathy, stray=stray))
        out = [units[k] for k in order]
        if self.era == 'A':
            self._renumber_romans(out)
            self._letter_a(out)
            for u in out:
                # (S13) The scheme answers in a ruled table, its cells read as lines ("Method 1 Method 2 Method 3",
                # "dip wire in solid spray solution …3", the flame tests of 2023 Higher p25 and 2018 Higher): two or
                # more priced lines inside a drawn figure. pc_cards refuses the part for its ledger.
                u.table = sum(1 for a in u.answers if a.cell and a.bbox and a.text
                              and self._in_figure(a.page, a.bbox)) >= 2
        for n, u in enumerate(out):
            while u.further and (u.further[-1][1] == len(u.answers) or (
                    self.era == 'A' and self.year <= 2022 and u.further[-1][1] < len(u.answers)
                    and all(a.reprint_like for a in u.answers[u.further[-1][1]:]))):
                # A "further ask" with no answer under it before the next part opens is that part's lead-in
                # after all, its tariff the next parts' ("State  9, 3" over "(iv) one similarity, and" and
                # "(v) one difference", 2023 Ordinary p10): back to the tail, where pc_cards carries it on.
                # (E3, outside 2023: ... with more lead-in lines after it, the tail in print order: "Figure 10 shows two
                # airport trolleys ... suitcase of mass 10 kg.  2×3" then "What is the total mass of" over "(i) trolley
                # A and its baggage" (2018 Ordinary p11). The "2×3" was read as the letter's own.)
                start, at, tariff = u.further.pop()
                if at == len(u.answers):
                    for page, text in u.reprint[start:]:
                        u.answers.append(Answer(text, None, page, None, reprint_like=True))
                else:
                    u.answers[at:at] = [Answer(text, None, page, None, reprint_like=True)
                                        for page, text in u.reprint[start:]]
                    if at:
                        u.answers[at - 1].brk = False
                del u.reprint[start:]
                if tariff:
                    u.tariffs.remove(tariff)
                    if n + 1 < len(out):
                        out[n + 1].lead_tariff = tariff
        if self.era == 'A' and self.year <= 2022:
            self._missing_letter(out)
            self._roman_past_census(out)
            self._lead_tariff_per_roman(out)
            keys = {u.key for u in out}
            for u in out:
                # (E7) Never a span whose later roman the scheme opens after all.
                if u.span and any(u.key[:2] + (x, None) in keys for x in ROMANS[ROMANS.index(u.key[2]) + 1:
                                                                                 ROMANS.index(u.span) + 1]):
                    u.span = None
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
            parts, texts, _ = CEN.census_merged(SUBJECT, self.year, self.level)
            self._leaf3 = {tuple(k[-3:]) for k in CEN.leaves_of(parts)}
            self._leaf_text = {tuple(k[-3:]): ' '.join(t) if isinstance(t, list) else (t or '')
                               for k, t in texts.items()}
        return self._leaf3

    @staticmethod
    def _nuclide_numbers_of(r, nb):
        """Whether row r is only the raised or lowered numbers (and single maths letters) of a nuclide set in the
        reprint line nb just below or above it: same page, baselines under 7 points apart, r within nb's width, nb
        set in the reprint's bold type with words, and r holding no word of two letters (D2)."""
        if nb is None or nb.page != r.page or not 0 < abs(nb.base - r.base) < 7:
            return False
        if not re.fullmatch(r'[\s\d⁰-⁹₀-₉⁺⁻₊₋?.,+\U0001D400-\U0001D7FF]+', r.text) or re.search(r'[A-Za-z]{2}', r.text):
            return False
        if not re.search(r'[\d⁰-⁹₀-₉\U0001D7CE-\U0001D7FF]', r.text):
            return False
        words = [s for s in nb.segs if s.bold and len(re.findall(r'[A-Za-z]{2,}', s.text)) >= 2]
        return bool(words) and min(s.x0 for s in words) <= r.x0 and r.segs[-1].x1 <= max(s.x1 for s in nb.segs) + 2

    def _figure_labels(self, rows, j):
        """(E11) Whether rows[j] is a figure's labels: no cell, no dot leader, two or more short pieces of type (twelve
        characters at most each) set 40 points or more apart, with the figure's bold caption "Figure N" on the same page
        below it, within 80 points."""
        r = rows[j]
        segs = [s for s in r.segs if s.text.strip()]
        if len(segs) < 2 or any(len(s.text.strip()) > 12 or self._is_cell_seg(s, r) for s in segs) \
                or re.search(DOTS, r.text):
            return False
        if not any(b.x0 - a.x1 >= 40 for a, b in zip(segs, segs[1:])):
            return False
        return any(o.page == r.page and 0 < o.y - r.y <= 80 and re.fullmatch(r'Figure\s+\d+[a-z]?', o.text.strip())
                   and o.segs[0].bold for o in rows[j + 1:j + 4])

    def _eq_row(self, rows, j):
        """(E3) Whether rows[j] is an equation printed in the reprint (older era, outside 2023): an arrow, some of its
        symbols in the reprint's bold but not its first, no dot leader, any cell a bold tariff, and the line just above
        it (past its nuclides' numbers) a reprint line on the same page."""
        r = rows[j]
        if not re.search(r'[→⟶⇌]', r.text) or re.search(DOTS, r.text) or r.segs[0].bold:
            return False
        cells = [s for s in r.segs if self._is_cell_seg(s, r)]
        body = [s for s in r.segs if s not in cells]
        if not any(s.bold and re.search(r'[A-Za-z]', s.text) for s in body) \
                or any(not s.bold or not TARIFF_A.match(s.text.strip()) for s in cells):
            return False
        k = j - 1
        while k >= 0 and rows[k].page == r.page and re.fullmatch(
                r'[\s\d⁰-⁹₀-₉⁺⁻₊₋?.,+ࠀ-ࣿ\U0001D400-\U0001D7FF]+', rows[k].text):
            k -= 1
        p = rows[k] if k >= 0 else None
        return p is not None and p.page == r.page and 0 < r.base - p.base < 30 and p.segs[-1].bold \
            and any(s.bold and len(re.findall(r'[A-Za-z]{2,}', s.text)) >= 3 for s in p.segs) \
            and not re.search(DOTS, p.text)

    def _unnumbered_roman(self, q, letter, roman, units, u, btext):
        """(D3) (the roman, how many of u's trailing reprint-type lines are its words) where the lines ending in btext
        are the census's next unread roman of the letter printed without its number, else None: the roman's words
        (its census text, from the paper, its mark left out) are found in these lines at 85%, and one of them opens
        on the roman's first three words."""
        if letter is None or roman not in [None] + ROMANS[:-1]:
            return None
        nr = ROMANS[0] if roman is None else ROMANS[ROMANS.index(roman) + 1]
        if (q, letter, nr) not in self._leaves() or (q, letter, nr, None) in units:
            return None
        leaf = _toks(re.sub(r'\(\s*\d{1,3}\s*\)', ' ', self._leaf_text.get((q, letter, nr), '')))
        tail = []
        for a in reversed(u.answers):
            if not a.reprint_like:
                break
            tail.insert(0, a)
        lines = [a.text for a in tail] + [btext]
        mine = set(_toks(' '.join(lines)))
        if len(leaf) < 4 or sum(1 for t in leaf if t in mine) < 0.85 * len(leaf):
            return None
        for i, t in enumerate(lines):
            if _toks(t)[:3] == leaf[:3]:
                return nr, len(tail) - i
        return None

    def _letter_a(self, out):
        """(D17) The scheme prints a question's first part without its "(a)": 2022 Ordinary Q9 runs from "Hydrogen
        produced by the electrolysis of acidified water ..." through "What gas is collected at (i) A," and "(ii) B?"
        straight into "(b)" (scheme p25). Its romans read as romans of a letterless Q9, which the paper's census does
        not hold. Where the census holds those romans under (a) and none under the question, no unit of the question
        is lettered (a), and the last roman's words are the census's, the question's unlettered units are (a)'s."""
        if self.year > 2022:
            return
        leaves = self._leaves()
        for q in sorted({u.key[0] for u in out}):
            mine = [u for u in out if u.key[0] == q]
            bare = [u for u in mine if u.key[1] is None]
            romans = [u for u in bare if u.key[2] is not None]
            if not romans or any(u.key[1] == 'a' for u in mine) \
                    or any(k[0] == q and k[1] is None and k[2] is not None for k in leaves) \
                    or not all((q, 'a', u.key[2]) in leaves for u in romans) \
                    or not self._census_holds((q, 'a', romans[-1].key[2]), ' '.join(t for _, t in romans[-1].reprint)):
                continue
            for u in bare:
                u.key = (q, 'a') + u.key[2:]

    def _census_holds(self, leaf, words):
        """Whether the paper's census leaf (q, letter, roman) holds these printed words: 85% of their word tokens
        (three at least) are in the leaf's own text (read from the paper)."""
        self._leaves()
        mine = _toks(words)
        text = set(_toks(self._leaf_text.get(leaf, '')))
        return len(mine) >= 3 and sum(1 for t in mine if t in text) >= 0.85 * len(mine)

    def _renumber_romans(self, out):
        """(D15) The scheme numbers a letter's romans with a gap the paper does not print: 2022 Higher Q6(d) "(vi)
        Define the half-life of a radioactive isotope." and "(vii) 6.25% of the radioactive isotope ..." after (iv)
        (scheme p21), which the paper prints as (v) and (vi). Where a letter's romans skip one, the paper's census
        counts as many romans as the scheme prints, numbered without a gap, and every renumbered roman's printed
        words are found in the census leaf it moves to (its own words, from the paper), the scheme's romans take the
        paper's numbers, in order. Anything else is left as read."""
        leaves = self._leaves()
        groups = {}
        for u in out:
            q, a, r, s = u.key
            if r in ROMANS and s is None:
                groups.setdefault((q, a), []).append(u)
        for (q, a), us in groups.items():
            have = [u.key[2] for u in us]
            want = sorted((k[2] for k in leaves if k[:2] == (q, a) and k[2] in ROMANS), key=ROMANS.index)
            idx = [ROMANS.index(r) for r in have]
            if have == want or len(have) != len(want) or want != ROMANS[:len(want)] or idx != sorted(set(idx)) \
                    or any(u.key[3] is not None for u in out if u.key[:2] == (q, a) and u.key[2] is not None):
                continue
            moved = [(u, w) for u, w in zip(us, want) if u.key[2] != w]
            if all(self._census_holds((q, a, w), ' '.join(t for _, t in u.reprint)) for u, w in moved):
                for u, w in moved:
                    u.key = (q, a, w, None)

    def _missing_letter(self, out):
        """(E8) The scheme prints a letter's ask without its marker, straight after the letter before it: 2018 Higher
        Q2(d), "Juno, shown in Figure 4, is a space probe ... Calculate the velocity, in km per hour, with which the
        gases were expelled.  3×3", printed after (c)(iv)'s "Justify your answer." (scheme p8) with no "(d)". Read as a
        further ask of (c)(iv), past the paper's "(33)", its unit was refused and Q2(d) had no card. Where the paper's
        census holds the next letter whole, no unit is lettered so, and the further ask's words are that leaf's, the
        further ask and everything after it in the unit open that letter. Older era, outside 2023."""
        leaves = self._leaves()
        for n in range(len(out)):
            u = out[n]
            q, a, r, s = u.key
            if a is None or not re.fullmatch(LETTER_RE, a) or s is not None or not u.further:
                continue
            nl = chr(ord(a) + 1)
            if (q, nl, None) not in leaves or any(v.key[:2] == (q, nl) for v in out):
                continue
            for i, (start, at, tariff) in enumerate(u.further):
                end = u.further[i + 1][0] if i + 1 < len(u.further) else len(u.reprint)
                if not self._census_holds((q, nl, None), ' '.join(t for _, t in u.reprint[start:end])):
                    continue
                new = Unit((q, nl, None, None))
                new.reprint = u.reprint[start:]
                new.answers = u.answers[at:]
                new.pages = {p for p, _ in new.reprint} | {x.page for x in new.answers}
                moved = u.further[i:]
                new.tariff = tariff
                new.further = [(f0 - start, f1 - at, f2) for f0, f1, f2 in moved[1:]]
                new.tariffs = [f[2] for f in moved if f[2]]
                del u.reprint[start:]
                del u.answers[at:]
                del u.further[i:]
                for f in moved:
                    if f[2]:
                        u.tariffs.remove(f[2])
                if u.answers:
                    u.answers[-1].brk = False
                out.insert(n + 1, new)
                break

    def _roman_past_census(self, out):
        """(E12) The scheme numbers an ask the paper prints unnumbered after a letter's last roman: "(iv) Identify the
        oxidising agent in this reaction.  3" (2019 Ordinary scheme p20), where the paper prints "Copy, complete and
        balance the following equation: ... Identify the oxidising agent in this reaction. (9)" after "(ii) 2KI + Cl₂ →
        2KCl + I₂ (18)" and the census files both in Q9(b)(ii)'s words. Where the census holds no such roman, the roman
        before it is the letter's last in the census and holds its words, the unit is a further ask of that roman (an
        unnumbered ask after the last roman is carded with it, ruling of 10 Dec 2026). Older era, outside 2023."""
        leaves = self._leaves()
        n = 1
        while n < len(out):
            u, p = out[n], out[n - 1]
            q, a, r, s = u.key
            if a is not None and r in ROMANS and s is None and (q, a, r) not in leaves and p.key[:2] == (q, a) \
                    and p.key[2] in ROMANS and p.key[3] is None and ROMANS.index(p.key[2]) < ROMANS.index(r) \
                    and (q, a, p.key[2]) in leaves \
                    and not any(k[:2] == (q, a) and k[2] in ROMANS and ROMANS.index(k[2]) > ROMANS.index(p.key[2])
                                for k in leaves) \
                    and u.reprint and len(u.tariffs) == 1 + len([f for f in u.further if f[2]]) \
                    and not re.search(rf'\(\s*{r}\s*\)', self._leaf_text.get((q, a, p.key[2]), '')) \
                    and self._census_holds((q, a, p.key[2]), ' '.join(t for _, t in u.reprint)):
                if p.answers:
                    p.answers[-1].brk = True
                base_r, base_a = len(p.reprint), len(p.answers)
                p.further.append((base_r, base_a, u.tariffs[0]))
                p.further += [(f0 + base_r, f1 + base_a, f2) for f0, f1, f2 in u.further]
                p.reprint += u.reprint
                p.answers += u.answers
                p.tariffs += u.tariffs
                p.pages |= u.pages
                del out[n]
                continue
            n += 1

    def _lead_tariff_per_roman(self, out):
        """(E3; ruling of 11 Dec 2026 (2)) A count-by-price tariff "N×M" printed once on the lead-in above N romans,
        each roman's own answer priced "…M" at its line's end: "What name is given to (i) angle A, (ii) angle B?  2×6"
        over "(i) angle of incidence …6" and "(ii) angle of refraction …6" (2018 Ordinary p8, Q3); "... suitcase of
        mass 10 kg.  2×3" over "What is the total mass of (i) trolley A ... 45 kg …3, (ii) trolley B ... 35 kg …3" (p11,
        Q6(a)). The scheme lays its N items on the N romans one to one, so each roman's tariff is M (read as the
        first roman's lead tariff, the second roman had none and its split could not price it). Only where the romans
        run (i) to the N-th with no tariff of their own and the lines each prints before any further ask pay exactly M.
        Older era, outside 2023."""
        for n, x in enumerate(out):
            m = re.fullmatch(r'\s*(\d)\s*[×x]\s*(\d{1,2})\s*', x.lead_tariff or '')
            if not m or x.key[2] != 'i' or x.key[3] is not None or int(m.group(1)) < 2:
                continue
            N, M = int(m.group(1)), int(m.group(2))
            run = out[n:n + N]
            if len(run) != N or any(v.key[:2] != x.key[:2] or v.key[2] != ROMANS[k] or v.key[3] is not None
                                    for k, v in enumerate(run)):
                continue
            if any(v.lead_tariff and v is not x or v.tariffs != [f[2] for f in v.further if f[2]] for v in run):
                continue
            if n + N < len(out) and out[n + N].key[:2] == x.key[:2] and out[n + N].key[2] in ROMANS \
                    and not out[n + N].tariffs and not out[n + N].lead_tariff:
                continue        # a further roman with no tariff of its own: the N items may be laid otherwise
            pays = []
            for v in run:
                own = []
                for a in v.answers:
                    own.append(a)
                    if a.brk:
                        break
                cells = [a.cell for a in own if not a.note and a.cell]
                got = [DOT_CELL_A.search(c) for c in cells]
                if not cells or not all(got) or len(cells) != len([a for a in own if not a.note and a.text]):
                    pays.append(None)
                    continue
                pays.append(sum(sum(_steps(g.group(1).replace('–', '-'))) for g in got))
            if pays != [M] * N:
                continue
            x.lead_tariff = None
            for v in run:
                v.tariffs.insert(0, str(M))
                v.tariff = v.tariff or str(M)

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
        if self.era == 'A' and self.year <= 2022 and tariff is None and u.further \
                and u.further[-1][1] == len(u.answers):
            # (Outside 2023: lines with no tariff straight after a further ask that has no answer yet are that ask's own
            # words: "Do these results verify the principle of conservation of momentum?  3, 6" then "Justify your
            # answer." over the answers both are priced by (2018 Higher p8, Q2(c)(iv)). Read as an ask of their own,
            # the first had no lines and the part could not be cut by its tariffs.)
            u.reprint += head + lines
            return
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
            stats = {}
            lines = region_text(self.doc[a.page - 1], (x0 - 1, y0 - 1, x1 + 1, y1 + 1), lines=True,
                                inside=self.era == 'A', stats=stats, glyphs=self.glyphs,
                                own_line=self.era == 'A' and self.year <= 2022)
            # (Older era: each line keeps its own width, so a line that stops short of the margin is not read as
            # wrapping into the next, pc_cards' ordered lists; 2013 Higher Q2(d)'s options were joined so.)
            rebuilt = [Answer(ln['text'], None, a.page, (ln['x0'] if self.era == 'A' else x0, ln['y0'],
                                                         ln['x1'] if self.era == 'A' else x1, ln['y1']),
                              math=True, stacked=True)
                       for ln in lines if ln['text']]
            if not any(x.math and not x.stray for x in run) and (
                    not stats.get('fracs') or any(len(r.text) <= 8 and not re.search(r'[A-Za-z]{2}', r.text)
                                                  for r in rebuilt)):
                # (S9) A run read again only for a stray piece is kept as read unless its fractions were rebuilt from
                # their drawn bars and no stray is left: a dot-and-cross drawing's letters ("x x", "Cl") or a table's
                # cells read again are no better (2012 Ordinary Q8(b), 2010 Ordinary Q8).
                out += run
                i = j
                continue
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
