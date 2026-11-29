"""Lift the printed stems of the older Mathematics cards that carried the app's own retelling (29 Nov 2026).

    python3 scripts/markbank/authoring/lift_maths_stems_20261129.py            # print what it lifts
    python3 scripts/markbank/authoring/lift_maths_stems_20261129.py --write    # apply it and write the record
    python3 scripts/markbank/authoring/lift_maths_stems_20261129.py --check    # after --write: every listed card
                                                                               # still carries what the paper prints

The fault (listed in #435, section 1, "Wider than this question"; Alex approved the fix on 29 Nov 2026):
273 Mathematics stems in the 2010-2012 papers carried the app's own sentence about "the original
diagram" ("Use the original diagram.", "The original table records ...", "Refer to the original
diagram.") and, with it, a retold version of the question's opening instead of the words the paper
prints. The rule applied here, card by card:

  the stem becomes the words the card's own paper prints for
    - the question's opening (after "Question N" and its marks, before the first part);
    - setup printed at the question's own level between two parts, before this card's part
      (2012 Ordinary Paper 2 Q7: "The triangle EFG is the image of ..." after (a));
    - for a part under a letter, the letter's lead-in up to its first ask, and setup printed at the
      letter's level between two romans before this card's roman (2010 Ordinary Paper 2 Q1(c));
    - the card's own part up to its first ask (its setup sentences), unless the letter's lead-in
      left a sentence unfinished for each roman to complete ("Use the graph to estimate");
  a piece the card's own question text already carries is left out, and the app's sentence goes.
  Printed tables, forms, data grids, labels inside diagrams and answer spaces are left to the
  printed question picture every one of these cards shows; a printed "Key:" or "[Note: ...]" line
  under a table stays. Where the paper prints no opening or setup for a part, the card has no stem
  (as 948 other live Mathematics cards have none) and shows the printed question alone.

Siblings: every other card of the same printed question whose stem is not printed in its paper
(a retelling without the word) is corrected the same way, so no question is left half fixed. A
card with no stem, or whose stem is already the paper's words, is left as it is.

Nothing is typed. Every character comes from the paper's text layer, read in printed order:
  - characters are ordered by position (an equation editor writes "|∠CDB| = 37°" out of order);
  - a digit or sign set smaller than its line and raised or lowered is a superscript or subscript;
  - a mathematical font's characters are read by font and code from a table confirmed on the
    rendered page (Symbol: = − + ∠ ° θ π ∈ ≠ ≤ → ... ; MT Extra: ℝ ℤ ℚ ∘ ↦; Wingdings: ▪);
  - a stacked fraction becomes num/den (a side of more than one term in brackets), an absolute-value
    bar or square root drawn as a stroke becomes | or √, a vector arrow drawn over a letter becomes
    the letter and U+20D7, a tall bracket built from pieces becomes one bracket, the raised decimal
    point the font maps to U+2027 becomes · (U+00B7, as everywhere else in the bank);
  - spacing only: no space before . , ; : ) ] or after ( [; one space round = ≠ ≤ ≥ ∈ → and round a
    + − × between two terms; "f (x)" -> "f(x)", "| AB |" -> "|AB|";
  - a formula the paper displays on a line of its own is set off with " · " (the separator #435
    used to set printed tables on one line).
A card is flagged "glyphRepaired" when its lifted text differs, beyond spacing and ligatures, from
the plain text layer's reading of the same lines; those are the cards a second reader checks first.

--write keeps every file that holds a card's stem equal (build-deck refuses a prompt that differs
from its review): scripts/markbank/card-corrections.json (a `set` per card, so a regeneration of the
authored file cannot bring the retelling back), authored/maths.json, the sitting's review ledger
mathematics/reviews/*.json, the generator input authoring/maths/*-source-review.json, and the text
that quotes the stem: the question picture's alt text (components/MarkBank/figures.json), its
description (authoring/maths_qfig_overrides.json, authored/maths-question-figures-catalogue.json).
Ids, conceptIds, topicIds, marks, rows and tariffs are never touched. It writes the per-card record
reviews/maths-stems-20261129.json. The independent readers' transcriptions of the same pages, made
from page images only, are in reviews/maths-stems-20261129-readings.json; the record says for each
card whether the reading agrees.
"""
import collections
import glob
import json
import os
import re
import sys
from collections import defaultdict

import fitz

AUTH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(AUTH)))
sys.path.insert(0, AUTH)
import mathtext  # noqa: E402

REVIEWS = os.path.join(ROOT, 'scripts/markbank/mathematics/reviews')
RECORD = os.path.join(AUTH, 'reviews', 'maths-stems-20261129.json')
READINGS = os.path.join(AUTH, 'reviews', 'maths-stems-20261129-readings.json')
YEARS = (2010, 2011, 2012)
PREFIX = 'The question as printed on the paper — '


def load_cards():
    """Every reviewed Mathematics card of 2010-2012, from the sittings' review ledgers (the stems
    there equal the stems the app serves; build-deck refuses a card where they differ)."""
    out = []
    for path in sorted(glob.glob(os.path.join(REVIEWS, '201[012]-*.json'))):
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        for c in d['cards']:
            out.append(dict(id=c['id'], ledger=os.path.relpath(path, ROOT), year=d['year'], level=d['level'],
                            paper=d['paperFileid'], sourcePages=c['sourcePages'],
                            printedParts=c.get('printedParts'), stem=c.get('stem'), qt=c.get('questionText')))
    assert {c['year'] for c in out} == set(YEARS), sorted({c['year'] for c in out})
    return out


PINNED, _RECORDED_BEFORE = {}, {}
if os.path.exists(RECORD):
    with open(RECORD, encoding='utf-8') as _f:
        for _e in json.load(_f)['cards']:
            PINNED[_e['id']] = _e['kind']
            _RECORDED_BEFORE[_e['id']] = _e['stemBefore']



CORPUS = os.path.join(ROOT, 'paper-trail-corpus')
SUB = {d: chr(0x2080 + i) for i, d in enumerate('0123456789')}
SUB.update({'+': '₊', '−': '₋', '-': '₋', 'n': 'ₙ'})
SUP = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹',
       '+': '⁺', '−': '⁻', '-': '⁻', 'n': 'ⁿ', '': '⁻', '': '⁺'}
LIG = {'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl'}
TEXT_FONTS = re.compile(r'^(TimesNewRoman|Verdana|Calibri|Arial|ComicSans|Courier|LucidaSans|Castellar)', re.I)
# Characters set in a mathematical font, read by font family and code. Every entry was confirmed
# on the rendered page (a sheet of every distinct glyph cropped from its page, 29 Nov 2026): the Symbol codes follow the font's own
# encoding, which the text layer leaves in the private-use area (U+F000 + code) when the PDF
# carries no Unicode map for it.
GLYPH = {
    'Symbol': {'\uf028': '(', '\uf029': ')', '\uf02a': '∗', '\uf02b': '+', '\uf02d': '−', '\uf03c': '<',
               '\uf03d': '=', '\uf05e': '⊥', '\uf06d': 'μ', '\uf070': 'π', '\uf071': 'θ', '\uf073': 'σ',
               '\uf07b': '{', '\uf07d': '}', '\uf0a2': '′', '\uf0a3': '≤', '\uf0ae': '→', '\uf0b0': '°',
               '\uf0b4': '×', '\uf0b9': '≠', '\uf0ce': '∈', '\uf0d0': '∠'},
    'MTExtra': {'\uf061': '↦', '\uf06f': '∘', 'D': '∘', '\\': 'ℝ', '\uf0a1': 'ℝ', '\uf0a2': 'ℤ', '\uf0a4': 'ℚ'},
    'Wingdings': {'\uf0a7': '▪'},
}
# Characters a mathematical font carries with a correct Unicode value (confirmed on the same sheet).
SAME = set('()+=>{}°απ∈−∠×θ→∗≠≤')


def family(font):
    f = font.replace('-', '').lower()
    for name in ('symbol', 'mtextra', 'wingdings', 'euclid'):
        if f.startswith(name):
            return {'symbol': 'Symbol', 'mtextra': 'MTExtra', 'wingdings': 'Wingdings', 'euclid': 'Euclid'}[name]
    return font


def glyph(c):
    if TEXT_FONTS.match(c['font']):
        return c['c']
    return GLYPH.get(family(c['font']), {}).get(c['c'], c['c'])


def arrows(pg):
    """Small filled arrowheads drawn above a letter: the vector arrow of p⃗, i⃗ and j⃗."""
    out = []
    for d in pg.get_drawings():
        r = d['rect']
        if d.get('fill') is not None and r.height <= 3.2 and 3 <= r.width <= 10 and len(d['items']) >= 3:
            out.append(r)
    return out


GAP = 0.15
RUN_GAP = 28


def open_paper(fileid, year):
    for archive in ('exampapers', 'deferredexams'):
        path = os.path.join(CORPUS, archive, str(year), fileid if fileid.endswith('.pdf') else fileid + '.pdf')
        if os.path.exists(path):
            return fitz.open(path), path
    raise FileNotFoundError(fileid)


def raw_chars(pg):
    out = []
    idx = 0
    for block in pg.get_text('rawdict')['blocks']:
        for line in block.get('lines', []):
            # rotated text (a chart's vertical axis title) is not running text
            if abs(line.get('dir', (1, 0))[1]) > 0.1:
                continue
            for span in line['spans']:
                for ch in span['chars']:
                    if not ch['c'].strip():
                        continue
                    x0, y0, x1, y1 = ch['bbox']
                    idx += 1
                    out.append({'c': ch['c'], 'size': span['size'], 'font': span['font'],
                                'x0': x0, 'x1': x1, 'y0': y0, 'y1': y1, 'oy': ch['origin'][1],
                                'ox': ch['origin'][0], 'idx': idx})
    return out


def bracket(side):
    """A stacked side with more than one term is bracketed when the fraction is set on one line."""
    side = side.strip()
    # (a raised point between digits is the decimal point, not a product: 1·73 stays as it is)
    if len(side) > 1 and re.search(r'[\s+\-−×*/]', side) and not (side.startswith('(') and side.endswith(')')):
        return f'({side})'
    return side


def fractions(pg, cs, body):
    """Find stacked fractions: a drawn bar with one short line of characters just above it and one
    just below. Returns (synthetic chars, set of ids of the characters they consumed)."""
    used, synth = set(), []
    bars = list(mathtext._bars(pg))
    # a fraction bar drawn as a plain stroke (mathtext._bars reads filled rules): a short horizontal
    # line that is not one of a stack of equal ruled lines (answer lines, table rules)
    strokes = [d['rect'] for d in pg.get_drawings()
               if d['rect'].height <= 1.5 and 5 <= d['rect'].width <= 150]
    for r in strokes:
        stacked = [o for o in strokes if o is not r and abs(o.width - r.width) < 2 and abs(o.x0 - r.x0) < 2]
        if not stacked and not any(abs(b.y0 - r.y0) < 2 and abs(b.x0 - r.x0) < 2 for b in bars):
            bars.append(r)
    for bar in bars:
        if bar.width > 120:
            continue
        def over(c):
            mid = (c['x0'] + c['x1']) / 2
            return bar.x0 - 1.5 <= mid <= bar.x1 + 1.5
        above = [c for c in cs if id(c) not in used and over(c) and bar.y0 - 13 < (c['y0'] + c['y1']) / 2 < bar.y0]
        below = [c for c in cs if id(c) not in used and over(c) and bar.y1 < (c['y0'] + c['y1']) / 2 < bar.y1 + 13]
        if not above or not below:
            continue
        # A numerator or denominator is a complete line of its own over the bar: a character of
        # the same printed line just outside the bar means the bar is an underline, a vector arrow
        # or a table rule, and the characters belong to running text.
        def lonely(side):
            oy = sum(c['oy'] for c in side) / len(side)
            lo, hi = min(c['x0'] for c in side), max(c['x1'] for c in side)
            return not any(c for c in cs if id(c) not in {id(x) for x in side} and abs(c['oy'] - oy) < 2
                           and (lo - 4 < c['x1'] <= lo + 0.5 or hi - 0.5 <= c['x0'] < hi + 4))
        if not (lonely(above) and lonely(below)):
            continue
        num = render_run(sorted(above, key=lambda c: c.get('idx', 0)), min(body, max(c['size'] for c in above) - 0.6))[0]
        den = render_run(sorted(below, key=lambda c: c.get('idx', 0)), min(body, max(c['size'] for c in below) - 0.6))[0]
        for c in above + below:
            used.add(id(c))
        synth.append({'c': f'{bracket(num)}/{bracket(den)}', 'size': body + 0.01,
                      'font': 'FRACTION', 'x0': bar.x0, 'x1': bar.x1, 'y0': bar.y0 - 6, 'y1': bar.y1 + 6,
                      'oy': bar.y0 + 3.5, 'ox': bar.x0, 'parts': above + below})
    return synth, used


def tables(pg):
    try:
        return [fitz.Rect(t.bbox) for t in pg.find_tables().tables]
    except Exception:
        return []


# Pieces of a tall bracket the equation editor builds from a stack of glyphs (top, extension,
# bottom), by the Symbol font's codes and their Unicode equivalents.
PIECES = {'\uf0e6': '(', '\uf0e7': '', '\uf0e8': '', '\uf0f6': ')', '\uf0f7': '', '\uf0f8': '',
          '⎛': '(', '⎜': '', '⎝': '', '⎞': ')', '⎟': '', '⎠': '',
          '\uf0e9': '[', '\uf0ea': '', '\uf0eb': '', '\uf0f9': ']', '\uf0fa': '', '\uf0fb': '',
          '⎡': '[', '⎢': '', '⎣': '', '⎤': ']', '⎥': '', '⎦': '',
          '\uf0ec': '{', '\uf0ed': '', '\uf0ee': '', '\uf0fc': '}', '\uf0fd': '', '\uf0fe': '',
          '⎧': '{', '⎨': '', '⎩': '', '⎫': '}', '⎬': '', '⎭': ''}


def brackets(cs, body):
    """Replace each vertical stack of bracket pieces by one bracket character on the stack's middle."""
    pieces = [c for c in cs if c['c'] in PIECES and not TEXT_FONTS.match(c['font'])]
    rest = [c for c in cs if not (c['c'] in PIECES and not TEXT_FONTS.match(c['font']))]
    stacks = []
    for c in sorted(pieces, key=lambda c: (round(c['x0']), c['y0'])):
        for st in stacks:
            if abs(st[-1]['x0'] - c['x0']) < 1.5 and c['y0'] - st[-1]['y1'] < 4:
                st.append(c)
                break
        else:
            stacks.append([c])
    for st in stacks:
        sym = ''.join(PIECES[c['c']] for c in st) or PIECES.get(st[0]['c'], '')
        sym = sym[:1] if sym else {'\uf0e7': '(', '⎜': '(', '\uf0f7': ')', '⎟': ')'}.get(st[0]['c'], '')
        if not sym:
            continue
        y0, y1 = min(c['y0'] for c in st), max(c['y1'] for c in st)
        mid = (y0 + y1) / 2
        rest.append({'c': sym, 'size': body + 0.01, 'font': 'BRACKET', 'x0': st[0]['x0'], 'x1': st[0]['x1'],
                     'y0': y0, 'y1': y1, 'oy': mid + 3.5, 'ox': st[0]['x0'], 'idx': st[0].get('idx', 0)})
    return rest


def visual_lines(pg, body=9.5):
    cs = brackets(raw_chars(pg), body)
    synth, used = fractions(pg, cs, body)
    cs = [c for c in cs if id(c) not in used]
    # An absolute-value bar the equation editor drew as a stroke instead of setting as a character
    # (2010 Foundation project paper: "|∠BCD|"): a short vertical rule inside a line of text.
    vstrokes = [d['rect'] for d in pg.get_drawings() if d['rect'].width <= 1.5 and d['rect'].height >= 6]
    for r in vstrokes:
        if 9 <= r.height <= 18:
            # a table's cell border repeats at the same x on the rows above or below; a bar does not
            if any(o is not r and abs(o.x0 - r.x0) < 1.5 and (abs(o.y0 - r.y1) < 3 or abs(r.y0 - o.y1) < 3) for o in vstrokes):
                continue
            near = [c for c in cs if c['size'] >= body and r.y0 - 3 <= c['oy'] <= r.y1 + 1
                    and (r.x0 - 9 <= c['x1'] <= r.x0 + 1 or r.x0 - 1 <= c['x0'] <= r.x0 + 9)]
            if len(near) >= 1:
                oy = sorted(near, key=lambda c: abs(c['x0'] - r.x0))[0]['oy']
                cs.append({'c': '|', 'size': body + 0.01, 'font': 'DRAWN', 'x0': r.x0 - 0.5, 'x1': r.x0 + 0.5,
                           'y0': r.y0, 'y1': r.y1, 'oy': oy, 'ox': r.x0})
    # A radical the equation editor drew as strokes (2011 Ordinary Paper 2: "|QS| = 4√5"): a stroked
    # path whose top edge is a horizontal overbar running over the characters of the radicand.
    for d in pg.get_drawings():
        r = d['rect']
        if d.get('type') != 's' or not (6 <= r.width <= 60 and 8 <= r.height <= 16):
            continue
        segs = [it for it in d['items'] if it[0] == 'l']
        bar = [it for it in segs if abs(it[1].y - it[2].y) < 0.5 and abs(it[1].y - r.y0) < 1 and abs(it[2].x - it[1].x) >= 4]
        rise = [it for it in segs if abs(it[1].x - it[2].x) < 4 and abs(it[1].y - it[2].y) > 6]
        if not bar or not rise:
            continue
        x_bar0 = min(bar[0][1].x, bar[0][2].x)
        under = [c for c in cs if c['size'] >= body and x_bar0 - 1 <= (c['x0'] + c['x1']) / 2 <= r.x1 + 1
                 and r.y0 - 1 <= c['y0'] + 2 and c['oy'] <= r.y1 + 3]
        if not under:
            continue
        oy = under[0]['oy']
        cs.append({'c': '√', 'size': body + 0.01, 'font': 'RADICAL', 'x0': r.x0 - 3, 'x1': x_bar0 - 0.5,
                   'y0': r.y0, 'y1': r.y1, 'oy': oy, 'ox': r.x0 - 3,
                   'radicand': len(''.join(c['c'] for c in under)) > 1 and not ''.join(c['c'] for c in under).isdigit(),
                   'span': (x_bar0, r.x1)})
    heads = arrows(pg)
    for c in cs:
        if c['c'].isalpha() and len(c['c']) == 1:
            for r in heads:
                mid = (r.x0 + r.x1) / 2
                if c['x0'] - 1 <= mid <= c['x1'] + 3.5 and c['y0'] - 4 <= r.y1 <= c['y0'] + 5.5:
                    c['arrow'] = True
    big = sorted([c for c in cs if c['size'] >= body], key=lambda c: c['oy'])
    lines = []
    for c in big:
        if lines and abs(c['oy'] - lines[-1]['oy']) <= 2.2:
            lines[-1]['chars'].append(c)
        else:
            lines.append({'oy': c['oy'], 'chars': [c]})
    orphans = []
    for c in [c for c in cs if c['size'] < body] + synth:
        mid = (c['y0'] + c['y1']) / 2 if c['font'] != 'FRACTION' else c['oy'] - 3
        best = None
        for ln in lines:
            top = min(x['y0'] for x in ln['chars'])
            bot = max(x['y1'] for x in ln['chars'])
            if top - 4 <= mid <= bot + 4:
                d = abs(mid - (top + bot) / 2)
                # an index or exponent sits right after its base: prefer the line that has a
                # character just to the left (a diagram label on a nearer baseline does not)
                if not any(c['x0'] - 9 <= x['x1'] <= c['x0'] + 1.5 for x in ln['chars']):
                    d += 50
                if best is None or d < best[0]:
                    best = (d, ln)
        if best:
            best[1]['chars'].append(c)
        else:
            orphans.append(c)
    return lines, orphans


def render_run(chars, body=9.5):
    """Text of one run, ordered by x. Returns (text, repairs, glyphs) where repairs lists what was
    not a plain reading of the text layer and glyphs lists the (font, char) of every character
    set in a mathematical font."""
    repairs, glyphs = set(), []
    base = max((c['oy'] for c in chars if c['size'] >= body and c['font'] != 'FRACTION'), default=None)
    # the line's own body size: the most common size among its characters (a tall integral sign
    # or bracket is one character and must not make the whole line look small)
    sizes = [round(c['size'], 1) for c in chars if c['font'] not in ('FRACTION', 'BRACKET', 'DRAWN', 'RADICAL')]
    big = max(set(sizes), key=lambda z: (sizes.count(z), z)) if sizes else body
    big = max(big, body)
    order = sorted(chars, key=lambda c: (c['x0'], c['y0']))
    if [id(c) for c in order] != [id(c) for c in chars]:
        repairs.add('order')
    out, prev, close_at = '', None, None
    for c in order:
        ch = c['c']
        if close_at is not None and (c['x0'] + c['x1']) / 2 > close_at:
            out += ')'
            close_at = None
        if c['font'] == 'BRACKET':
            repairs.add('assembled bracket')
        if c['font'] == 'DRAWN':
            repairs.add('drawn bar')
        if c['font'] == 'RADICAL':
            repairs.add('drawn radical')
        if c['font'] == 'FRACTION':
            repairs.add('fraction')
            for p in c['parts']:
                if not TEXT_FONTS.match(p['font']):
                    glyphs.append((p['font'], p['c'], p))
        elif not TEXT_FONTS.match(c['font']) and c['font'] not in ('DRAWN', 'RADICAL', 'BRACKET'):
            glyphs.append((c['font'], ch, c))
            fam = family(c['font'])
            if ch in GLYPH.get(fam, {}):
                ch = GLYPH[fam][ch]
                repairs.add('math-font glyph')
            elif ch not in SAME:
                repairs.add('UNRESOLVED ' + fam + ' ' + hex(ord(ch)))
        if ch in LIG:
            ch = LIG[ch]
            repairs.add('ligature')
        if ch == '\u2027':
            # the raised decimal point: the font maps it to U+2027; the bank writes it as U+00B7
            ch = '·'
            repairs.add('decimal point')
        if (c['font'] not in ('FRACTION', 'BRACKET', 'DRAWN', 'RADICAL') and c['size'] <= 0.85 * big
                and base is not None and ch not in SUP and ch.strip() and abs(c['oy'] - base) > 1.5):
            repairs.add('UNRESOLVED index ' + ch)
        if c['font'] != 'FRACTION' and c['size'] <= 0.85 * big and base is not None and ch in SUP:
            if c['oy'] > base + 0.5 and ch in SUB:
                ch = SUB[ch]
            else:
                ch = SUP[ch]
            repairs.add('sub/superscript')
        if prev is not None and c['x0'] - prev['x1'] > GAP * max(prev['size'], c['size']):
            out += ' '
        out += ch
        if c.get('arrow'):
            out += '\u20d7'
            repairs.add('vector arrow')
        if c['font'] == 'RADICAL' and c.get('radicand'):
            out += '('
            close_at = c['span'][1] + 1
        prev = c
    if close_at is not None:
        out += ')'
    return out, repairs, glyphs


def runs(line_chars):
    xs = sorted(line_chars, key=lambda c: c['x0'])
    groups = [[xs[0]]]
    for c in xs[1:]:
        if c['x0'] - max(x['x1'] for x in groups[-1]) > RUN_GAP:
            groups.append([c])
        else:
            groups[-1].append(c)
    return groups


def page_lines(pg, body=9.5):
    """[(y, x0, x1, text, repairs, glyphs)] for every run on the page."""
    lines, orphans = visual_lines(pg, body)
    out = []
    for ln in lines:
        for g in runs(ln['chars']):
            ids = {id(c) for c in g}
            g_layer = [c for c in ln['chars'] if id(c) in ids]
            text, rep, glyphs = render_run(g_layer, body)
            # the plain text layer's reading of the same characters, in its own order
            plain = []
            for c in g_layer:
                plain.extend(c.get('parts', [c]) if c['font'] not in ('DRAWN', 'RADICAL', 'BRACKET') else [])
            naive = ''.join(LIG.get(c['c'], c['c']) for c in sorted(plain, key=lambda c: c.get('idx', 0)))
            out.append((round(ln['oy'], 1), round(min(c['x0'] for c in g), 1), round(max(c['x1'] for c in g), 1),
                        text, sorted(rep), glyphs, naive))
    return out, orphans


HEAD_Q = re.compile(r'^Question\s+(\d{1,2})\s*([AB])?(?:\s+\((?:\d+)\s*marks\))?\s*$')
HEAD_N = re.compile(r'^(\d{1,2})\.\s+')
LETTER = re.compile(r'^\(([a-h])\)\s*')
ROMAN = re.compile(r'^\((i|ii|iii|iv|v|vi|vii|viii|ix|x)\)\s*')
FURNITURE = re.compile(
    r'^(?:Answer\s*:?\s*_*|_{3,}.*|page\s+running|Leaving Certificate.*|Page \d+ of \d+|\(\d+ marks\)|'
    r'This question continues on (?:the next page|page \d+)\.?|Project Maths.*|Paper \d .*Level|'
    r'Section [A-C]\b.*|Answer (?:Question|all|any|either|both|ONE|TWO|THREE).*|\d+ marks|OR|There is space to continue your work on the next page\.?|You may use this page for extra work\.?)$', re.I)
WORD = re.compile(r'[A-Za-z]{2,}')


def body_like(x0, text):
    return x0 <= 150 and bool(WORD.search(text) or re.search(r'[=∈<>≤≥]', text))


def segment(fileid, year, pages=None):
    """{qlabel: {'open': [lines], 'letters': {l: [lines]}, 'parts': {(l, r): [lines]}, 'dropped': [...]}}

    Each line is (page, y, x0, text, repairs)."""
    doc, path = open_paper(fileid, year)
    out = defaultdict(lambda: {'open': [], 'letters': defaultdict(list), 'parts': defaultdict(list),
                               'dropped': [], 'head': None, 'shared': []})
    q = letter = roman = None
    labelled = set()
    for pno in range(1, len(doc) + 1):
        if pages and pno not in pages:
            continue
        lines, _ = page_lines(doc[pno - 1])
        grid = tables(doc[pno - 1])
        for y, x0, x1, text, rep, glyphs, naive in sorted(lines, key=lambda l: (l[0], l[1])):
            if y > 790:
                continue
            t = text.strip()
            m = HEAD_Q.match(t)
            if m and x0 < 70:
                q, letter, roman = m.group(1) + (m.group(2) or ''), None, None
                out[q]['head'] = (pno, y)
                continue
            m = HEAD_N.match(t)
            if m and x0 < 70 and (int(m.group(1)) == (int(re.sub(r'\D', '', q)) + 1 if q else 1) or True):
                # "4. (a) In the diagram," — an old-syllabus question heading.
                q, letter, roman = m.group(1), None, None
                out[q]['head'] = (pno, y)
                t = t[m.end():]
            consumed = False
            while True:
                m = LETTER.match(t)
                if m and x0 < 100:
                    letter, roman = m.group(1), None
                    if q is not None:
                        out[q]['letter_x'] = min(out[q].get('letter_x', 999), x0)
                    t = t[m.end():]
                    consumed = True
                    continue
                m = ROMAN.match(t)
                if m:
                    roman = m.group(1)
                    if q is not None:
                        out[q].setdefault('roman_x', {})[letter] = min(out[q].get('roman_x', {}).get(letter, 999), x0 + (t.find('(') if t.find('(') > 0 and consumed else 0))
                    t = t[m.end():]
                    consumed = True
                    continue
                break
            if q is None:
                continue
            rec = (pno, y, x0, t, rep, glyphs, naive, text)
            if consumed:
                labelled.add(id(rec))
            if not t.strip():
                continue
            in_table = any(g.contains(fitz.Point(x0 + 2, y - 3)) for g in grid)
            if roman:
                bucket = out[q]['parts'][(letter, roman)]
            elif letter:
                bucket = out[q]['letters'][letter]
            else:
                bucket = out[q]['open']
            prev = bucket[-1] if bucket else None
            # find_tables also reads some diagrams as grids; running prose inside one is still prose
            words = re.findall(r'[A-Za-z]{2,}', t)
            prose = len(words) >= 4 and len(set(w.lower() for w in words)) >= 0.7 * len(words)
            keep = consumed or ((not in_table or prose) and body_like(x0, t))
            # a printed key or note set under a table or plot ("Key: 13 | 3 means 133 cm.")
            if not keep and x0 < 350 and re.match(r'^\[?(?:Key|Note)\s*:', t.strip()):
                keep = True
            if not keep and not in_table and prev is not None and prev[0] == pno and 0 < y - prev[1] <= 32:
                pt = prev[3].rstrip()
                # the end of a sentence carried onto its own line ("... from 2004 to" / "2010.")
                if x0 <= 150 and y - prev[1] <= 18 and not re.search(r'[.?:]$', pt):
                    keep = True
                # a displayed formula under "The functions are:"
                elif x0 < 350 and re.search(r'[=≤≥∈→↦]', t) and (re.search(r'(?::|\bas|\bby|\band)$', pt) or prev[2] > 120):
                    keep = True
                    rec = rec + ('display',)
            if FURNITURE.match(t.strip()) or not keep:
                out[q]['dropped'].append((letter, roman) + rec)
                continue
            # Running text set back at the margin after a part has begun (2012 Ordinary Paper 2 Q7:
            # "The triangle EFG is the image of ..." printed after (a) and before (b)) is setup for the
            # parts that follow, at the question's own level, not more of the part above it.
            if letter and not consumed and x0 < 70 and out[q].get('letter_x', 99) < 70:
                out[q]['shared'].append(rec)
                continue
            # Likewise text set back to the romans' own column between two romans (2010 Ordinary
            # Paper 2 Q1(c): the paragraph about melting the sphere, printed after (c)(i)) is setup
            # for the romans that follow, at the letter's level.
            rx = out[q].get('roman_x', {}).get(letter)
            if roman and not consumed and rx is not None and x0 < rx + 5 and body_like(x0, t):
                out[q].setdefault('lshared', {}).setdefault(letter, []).append(rec)
                continue
            # a formula set on a line of its own (no word of four letters): marked for the joiner
            # (set off by its position, or by following "...defined by:" or another displayed formula;
            # a wrapped line of a sentence is not one: "(a) In the triangle ABC," / "|AB| = 6 cm, ...")
            if len(rec) == 8 and re.search(r'[=↦→]', t) and not re.search(r'[A-Za-z]{4,}', t) and \
                    prev is not None and (x0 >= 150 or x0 >= 100 and (prev[3].rstrip().endswith(':') or prev[-1] == 'display')):
                rec = rec + ('display',)
            bucket.append(rec)
    return out, path




# A sentence that asks for something: an instruction (at its start, or after a comma, "and",
# "then" or "hence"), or a sentence ending in a question mark (split_setup).
ASK = re.compile(r'(?:^|[,;:]\s+|\band\s+|\bthen\s+|\bhence\s+)(?:find|calculate|show|write|draw|prove|use|explain|name|'
                 r'construct|give|estimate|complete|state|verify|plot|hence|solve|express|evaluate|list|describe|'
                 r'identify|investigate|mark|shade|measure|determine|comment|simplify|factorise|sketch|represent|'
                 r'label|indicate|insert|fill|copy|delete|underline|select|choose|match|arrange|classify|place|rank|sort|outline|specify|deduce|justify|suggest|discuss|compare|illustrate|work out|make|tick|circle|join|enter|record|convert|round|test|check|graph|rewrite|reflect|rotate|translate|answer|'
                 r'on the diagram)\b', re.I)


def tidy(s):
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r' ([.,;:?)\]}])', r'\1', s)
    s = re.sub(r'([\[{]) ', r'\1', s)
    # an italic function name is set with a gap before its bracket: "f (x)"
    s = re.sub(r'(?<![A-Za-z])([fghkpqsuv]) \(([a-z0-9]{1,3})\)', r'\1(\2)', s)
    s = re.sub(r'\( ', '(', s)
    # absolute-value bars round one token: "| ∠CDB |" is set by the equation editor with gaps.
    s = re.sub(r'\|\s*([^|\s]+)\s*\|', r'|\1|', s)
    # a relation sign is set with space either side; the text layer sometimes loses one of them
    s = re.sub(r'(?<=\S)([=≠≤≥∈→])', r' \1', s)
    s = re.sub(r'([=≠≤≥∈→])(?=\S)', r'\1 ', s)
    # a binary sign between two terms: "x² +1" -> "x² + 1"
    s = re.sub(r'(?<=[\w)²³¹⁰⁴⁵⁶⁷⁸⁹\u20d7]) ([+−×])(?=[\w(])', r' \1 ', s)
    s = re.sub(r'(?<=[\w)²³¹⁰⁴⁵⁶⁷⁸⁹\u20d7])([+−×]) (?=[\w(])', r' \1 ', s)
    # a prime set apart from its function name: "f ′(x)"
    s = re.sub(r'([A-Za-z]) ′', r'\1′', s)
    # a unit after π: "144πcm³" -> "144π cm³"
    s = re.sub(r'π(?=(?:cm|mm|m|km)[²³]?\b)', 'π ', s)
    # a coefficient set against its vector: "7 i⃗" -> "7i⃗"
    s = re.sub(r'(\d) ([a-z]\u20d7)', r'\1\2', s)
    # set operators written tight in the paper's own style: "ℝ\{−1}"
    s = re.sub(r'\s*\\\s*', r'\\', s)
    # composition and the operation star between two terms
    s = re.sub(r'(?<=\w)\s*([∘∗])\s*(?=\w)', r' \1 ', s)
    s = re.sub(r'\s+', ' ', s)
    return s


def sentences(text):
    """Split on a full stop, question mark or colon followed by a space and a capital/bracket/|."""
    parts = re.split(r'(?<=[.?])\s+(?=[A-Z(|∠])', text)
    return [p for p in parts if p.strip()]


def split_setup(text):
    """(setup, ask): the sentences before the first that asks for something."""
    ss = sentences(text)
    for i, s in enumerate(ss):
        if s.rstrip().endswith('?') or ASK.search(s):
            return ' '.join(ss[:i]), ' '.join(ss[i:])
    return ' '.join(ss), ''


def squash(t):
    t = (t or '').translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹', '01234567890123456789'))
    return re.sub(r'[^a-z0-9]+', '', t.lower())


PART = re.compile(r'^Q(\d+)([AB])?(?:\(([a-h])\))?(?:\((i|ii|iii|iv|v|vi|vii|viii|ix|x)\))?')


R = load_cards()
# Printed matter that is not running text but sits where the reader takes text from: the rows of a
# printed form or table that find_tables does not see as a grid. Keyed by paper; each pattern
# drops a whole printed line.
EXCLUDE = {
    ('LC003BLP130EV', 2012): [r'^Name: Mary McGowen', r'^SUMMARY Total'],   # 2012 FL P1 (Project) Q7: the time card
    ('LC003GLP130EV', 2012): [r'^Row \d$'],                                  # 2012 OL P1 (Project) Q8: row labels
    ('LC003GLP200EV', 2012): [r'^January to April to July to October'],      # 2012 OL P2 Q6: table heading
    ('LC003GLP230EV', 2012): [r'^January to April to July to October'],      # 2012 OL P2 (Project) Q7: table heading
}


def qkey(r):
    m = re.match(r'(maths-\d{4}-(?:hl|ol|fl)-p\d(?:-project)?)-q(\d+[ab]?)', r['id'])
    return (m.group(1), m.group(2))


def is_target(r):
    """A stem that uses the app's word "original" for the paper's printed matter ("Use the original
    diagram", "The original table ...") -- or, once corrected, a card the record lists as one."""
    return bool(re.search(r'(?i)\boriginal\b', r['stem'] or '')) or PINNED.get(r['id']) == 'target'


targets = sorted({qkey(r) for r in R if is_target(r)})
groups = defaultdict(list)
for r in R:
    groups[qkey(r)].append(r)

SEG = {}


def seg_for(fileid, year):
    if (fileid, year) not in SEG:
        SEG[(fileid, year)] = segment(fileid, year)[0]
    return SEG[(fileid, year)]


GLYPHS = []
CUR = [None]


def nospace(t):
    return re.sub(r'\s+', '', t or '')


class Piece:
    """Printed lines joined into one passage, with what the reading had to repair."""

    def __init__(self, lines):
        lines = [l for l in lines if not any(re.search(x, l[3]) for x in EXCLUDE.get(CUR[0], ()))]
        self.lines = lines
        # A formula the paper displays on a line of its own is set off with " · " when the
        # passage is written on one line (the separator #435 used for printed tables).
        parts = []
        for i, l in enumerate(lines):
            disp = len(l) > 8 and l[8] == 'display'
            nxt_disp = i + 1 < len(lines) and len(lines[i + 1]) > 8 and lines[i + 1][8] == 'display'
            ends_open = re.search(r'(?:\band|\bor|[,;:])$', l[3].strip())
            parts.append(l[3].strip() + (' ·' if disp and i + 1 < len(lines) and not ends_open else ''))
            self.display = getattr(self, 'display', False) or disp
        self.text = tidy(' '.join(parts))
        for l in lines:
            for f, c, ch in l[5]:
                GLYPHS.append((CUR[0], l[0], f, c, ch))

    def flags(self, text):
        """Repairs on the lines that contribute to `text` (a prefix of this passage, or all of it)."""
        want = squash(text)
        out, glyph = set(), False
        for l in self.lines:
            sq = squash(l[3])
            if sq and sq[:12] in want:
                out |= set(l[4])
                if nospace(l[7]) != nospace(l[6]):
                    glyph = True
        return out, glyph


def addresses(r):
    out = []
    for p in r['printedParts'] or []:
        m = PART.match(p)
        if not m:
            raise ValueError((r['id'], p))
        out.append((m.group(1) + (m.group(2) or ''), m.group(3), m.group(4)))
    return out


def new_stem(r):
    """(stem, repairs, glyph_repaired, pages) for one card, by the rule: the question's printed
    opening; for a part under a letter, the letter's printed lead-in; then the part's own printed
    setup (its sentences before the first that asks for something). A piece the card's own
    question text already carries is left out."""
    fileid = r['paper'].removesuffix('.pdf')
    CUR[0] = (fileid, r['year'])
    S = seg_for(fileid, r['year'])
    addr = addresses(r)
    qs = {a[0] for a in addr}
    assert len(qs) == 1, (r['id'], addr)
    q = qs.pop()
    assert q in S, (r['id'], q, sorted(S))
    s = S[q]
    chosen = []   # (Piece, text)
    op = Piece(s['open'])
    first = addr[0]
    if op.text:
        if first[1] is None and first[2] is None:
            # the card is the whole question: its opening holds the ask as well
            setup, _ = split_setup(op.text)
            if setup:
                chosen.append((op, setup))
        else:
            chosen.append((op, op.text))
    letters = {a[1] for a in addr}
    first = addr[0]
    # where this card's own print begins: shared setup printed before it belongs to it
    own_recs = (s['parts'].get((first[1], first[2]), []) if first[2] else []) or s['letters'].get(first[1], [])
    own_at = (own_recs[0][0], own_recs[0][1]) if own_recs else (999, 0)
    shared = [rec for rec in s['shared'] if (rec[0], rec[1]) < own_at]
    if shared:
        sh = Piece(shared)
        chosen.append((sh, sh.text))
    if len(letters) == 1 and first[1]:
        L = first[1]
        lead = Piece(s['letters'].get(L, []))
        if first[2]:
            # the letter's lead-in up to its first ask; an ask (and a lead-in left unfinished,
            # "Use the graph to estimate", which each roman completes) is the card's question
            lead_setup, lead_ask = split_setup(lead.text)
            if lead_setup:
                chosen.append((lead, lead_setup))
            lsh = [rec for rec in s.get('lshared', {}).get(L, []) if (rec[0], rec[1]) < own_at]
            if lsh:
                lp = Piece(lsh)
                chosen.append((lp, lp.text))
            own = Piece(s['parts'].get((L, first[2]), []))
            if not lead_ask:
                setup, _ = split_setup(own.text)
                if setup:
                    chosen.append((own, setup))
        else:
            setup, _ = split_setup(lead.text)
            if setup:
                chosen.append((lead, setup))
    elif first[1] is None and first[2]:
        own = Piece(s['parts'].get((None, first[2]), []))
        setup, _ = split_setup(own.text)
        if setup:
            chosen.append((own, setup))
    qt = squash(r['qt'])
    chosen = [(p, t) for p, t in chosen if squash(t) not in qt]
    reps, glyph, pages = set(), False, set()
    for p, t in chosen:
        f, g = p.flags(t)
        reps |= f
        glyph |= g
        pages |= {l[0] for l in p.lines if squash(l[3]) and squash(l[3])[:12] in squash(t)}
    return ' '.join(t for _, t in chosen), reps, glyph, sorted(pages)


HAY = {}


def haystack(fileid, year):
    if (fileid, year) not in HAY:
        doc, _ = open_paper(fileid, year)
        txt = []
        for pg in doc:
            for l in page_lines(pg)[0]:
                txt.append(l[3])
        HAY[(fileid, year)] = squash(' '.join(txt))
    return HAY[(fileid, year)]


def verbatim(r):
    """Is every sentence of the card's current stem printed in its paper?"""
    if not r['stem']:
        return True
    hay = haystack(r['paper'].removesuffix('.pdf'), r['year'])
    for s in re.split(r'(?<=[.?;:])\s+', r['stem']):
        if squash(s) and squash(s) not in hay:
            return False
    return True


def plan():
    """Every card of every target question: what happens to it and why."""
    out = {}
    for k in targets:
        for r in groups[k]:
            target = is_target(r)
            if target:
                kind = 'target'
            elif PINNED.get(r['id']):
                kind = PINNED[r['id']]
            elif not r['stem']:
                kind = 'sibling-no-stem'
            elif verbatim(r):
                kind = 'sibling-verbatim'
            else:
                kind = 'sibling-reworded'
            st, reps, glyph, pages = new_stem(r)
            change = kind in ('target', 'sibling-reworded')
            out[r['id']] = {'kind': kind, 'old': r['stem'], 'new': st if change else r['stem'], 'lifted': st,
                            'repairs': sorted(reps), 'glyph': glyph if change else False, 'pages': pages}
    return out


# --- The independent reading ------------------------------------------------------------------
# Three readers transcribed every page these questions are printed on, from page images only,
# without seeing this script's output (verification jobs, 29 Nov 2026). The same rule applied to
# their transcription gives each card's stem a second time.
def _norm(t):
    t = re.sub(r'(^|\s)·(?=\s|$)', ' ', t or '')
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), ('–', '-'), ('—', '-'), ('−', '-')):
        t = t.replace(a, b)
    return re.sub(r'\s+', '', t)


def _sentences(t):
    return [s for s in re.split(r'(?<=[.?:])\s+', t or '') if s.strip()]


def reading_stem(job, addr):
    parts = {p['label']: p['text'] for p in job['parts']}
    pieces, first = [], addr[0]
    op = job.get('opening', '')
    if op:
        pieces.append(split_setup(op)[0] if first[1] is None and first[2] is None else op)
    if len({a[1] for a in addr}) == 1 and first[1]:
        lead = parts.get(f'({first[1]})', '')
        if first[2]:
            ls, la = split_setup(lead)
            pieces.append(ls)
            if not la:
                pieces.append(split_setup(parts.get(f'({first[1]})({first[2]})', ''))[0])
        else:
            pieces.append(split_setup(lead)[0])
    elif first[1] is None and first[2]:
        pieces.append(split_setup(parts.get(f'({first[2]})', ''))[0])
    return ' '.join(p for p in pieces if p)


def reading_verdict(r, lifted, job):
    """'agrees', or why the second reading differs; None when a difference is unexplained."""
    if job is None:
        return None
    whole = _norm(job.get('opening', '') + ' ' + ' '.join(p['text'] for p in job['parts']))
    theirs = reading_stem(job, addresses(r))
    if _norm(theirs) == _norm(lifted):
        return 'agrees'
    unprinted = [s for s in _sentences(lifted) if _norm(s) not in whole]
    if unprinted:
        return None
    qt = squash(r['qt'])
    extra = [s for s in _sentences(theirs) if _norm(s) not in _norm(lifted) and squash(s) not in qt]
    in_qt = [s for s in _sentences(theirs) if _norm(s) not in _norm(lifted) and squash(s) in qt]
    shared = [s for s in _sentences(lifted) if _norm(s) not in _norm(theirs)]
    if not extra:
        why = []
        if shared:
            why.append('the stem also carries setup printed between the parts before this one, which the reader '
                       'filed under the earlier part')
        if in_qt:
            why.append('the reader also counted setup the card\'s own question text already carries, which the '
                       'rule leaves out of the stem')
        return 'agrees on every printed word; ' + '; '.join(why or ['the two differ only in spacing'])
    if all(re.search(r'= \(1 2 3 /', s) for s in extra):
        return ('agrees on every printed word; the reader also wrote out the printed permutation arrays, '
                'which the rule leaves to the printed question picture')
    if all(_norm(s) in _norm(lifted) or squash(s) in qt for s in _sentences(theirs)) or not theirs:
        return 'agrees on every printed word'
    return None


# --- Apply -------------------------------------------------------------------------------------
def _load(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        raw = f.read()
    return json.loads(raw), raw


def _save(rel, data, indent, raw):
    text = json.dumps(data, indent=indent, ensure_ascii=False) + ('\n' if raw.endswith('\n') else '')
    with open(os.path.join(ROOT, rel), 'w', encoding='utf-8') as f:
        f.write(text)


def _set_stem(obj, new):
    if new:
        obj['stem'] = new
    else:
        obj.pop('stem', None)


def _swap_lead(text, old, new, prefix=''):
    """Replace the stem at the start of a text that quotes "<prefix><stem> <question text>"."""
    head = prefix + old + ' '
    assert text.startswith(head), (text[:120], head[:120])
    return prefix + (new + ' ' if new else '') + text[len(head):]


SOURCE_LEVEL = {'higher': 'hl', 'ordinary': 'ol', 'foundation': 'fl'}


def source_review_path(cid):
    m = re.match(r'maths-(\d{4})-(hl|ol|fl)-(p\d(?:-project)?)-q(.+)$', cid)
    year, lv, key, suffix = m.groups()
    return f'scripts/markbank/authoring/maths/{year}-{lv}-{key}-source-review.json', suffix


def apply(P, verdicts):
    change = {cid: p for cid, p in P.items() if p['kind'] in ('target', 'sibling-reworded')}
    by_card = {r['id']: r for r in R}
    staged = []

    authored, raw_a = _load('scripts/markbank/authored/maths.json')
    auth = {c['id']: c for c in authored}
    for cid, p in change.items():
        assert auth[cid].get('stem') == p['old'], cid
        _set_stem(auth[cid], p['new'])
    staged.append(('scripts/markbank/authored/maths.json', authored, 1, raw_a))

    for ledger in sorted({by_card[cid]['ledger'] for cid in change}):
        data, raw = _load(ledger)
        for c in data['cards']:
            if c['id'] in change:
                assert c.get('stem') == change[c['id']]['old'], c['id']
                _set_stem(c, change[c['id']]['new'])
        staged.append((ledger, data, 2, raw))

    # The generators' own inputs (authoring/maths/review_<sitting>.py read them), so a regeneration
    # starts from the corrected text. A printed choice expanded into routes (4b-c-pair-01) shares its
    # base task's stem.
    sources = defaultdict(list)
    for cid in change:
        path, suffix = source_review_path(cid)
        sources[path].append((cid, suffix))
    for path, items in sorted(sources.items()):
        data, raw = _load(path)
        tasks = {t['suffix']: t for t in data['tasks']}
        for cid, suffix in items:
            t = tasks.get(suffix) or tasks[re.sub(r'-pair-\d+$', '', suffix)]
            if t.get('stem') == change[cid]['new'] or (not t.get('stem') and not change[cid]['new']):
                continue
            assert t.get('stem') == change[cid]['old'], (path, suffix)
            _set_stem(t, change[cid]['new'])
        staged.append((path, data, 2, raw))

    corrections, raw_c = _load('scripts/markbank/card-corrections.json')
    for cid, p in change.items():
        assert cid not in corrections['maths'], cid
        pages = ', '.join(str(n) for n in p['pages']) or ', '.join(str(n) for n in by_card[cid]['sourcePages'])
        what = ('Restored word for word from the paper' if p['new'] else
                'The paper prints no opening or setup for this part, so the card has no stem and shows the printed question alone')
        corrections['maths'][cid] = {
            'reason': (f'29 Nov 2026: the stem was the app\'s retelling of the question'
                       + (' with its sentence about "the original" diagram or table' if p['kind'] == 'target' else '')
                       + f', not the paper\'s words. {what} ({by_card[cid]["paper"]}, page {pages}): the '
                       'question\'s opening and this part\'s printed setup, lifted from the text layer by '
                       'lift_maths_stems_20261129.py' + (' with glyphs repaired by font and position' if p['glyph'] else '')
                       + ' and checked against the rendered page by an independent reader. Approved by Alex '
                       '29 Nov 2026 (listed in #435). Ids, marks and rows unchanged.'),
            'set': {'stem': p['new'] or None}}
    staged.append(('scripts/markbank/card-corrections.json', corrections, 1, raw_c))

    # The question picture's alt text and description quote the stem first: "<stem> <question text>".
    figures, raw_f = _load('components/MarkBank/figures.json')
    overrides, raw_o = _load('scripts/markbank/authoring/maths_qfig_overrides.json')
    catalogue_rel = 'scripts/markbank/authored/maths-question-figures-catalogue.json'
    with open(os.path.join(ROOT, catalogue_rel), encoding='utf-8') as f:
        catalogue = f.read()
    done_keys = {}
    for cid, p in change.items():
        key = auth[cid]['questionFigureKey']
        overrides[cid]['description'] = _swap_lead(overrides[cid]['description'], p['old'], p['new'])
        if key in done_keys:
            # a picture shared by two cards (the two printed editions of one question): both must
            # have carried the same stem and now carry the same lifted one
            assert done_keys[key] == (p['old'], p['new']), (key, cid)
            continue
        done_keys[key] = (p['old'], p['new'])
        figures[key]['alt'] = _swap_lead(figures[key]['alt'], p['old'], p['new'], PREFIX)
        at = catalogue.index(f'"file": "{key}.png"')
        assert catalogue.count(f'"file": "{key}.png"') == 1, key
        start = catalogue.index('"description": ', at)
        end = catalogue.index('\n', start)
        value = catalogue[start + len('"description": '):end]
        trail = ',' if value.endswith(',') else ''
        old_desc = json.loads(value.rstrip(','))
        new_desc = _swap_lead(old_desc, p['old'], p['new'], PREFIX)
        catalogue = (catalogue[:start] + '"description": ' + json.dumps(new_desc, ensure_ascii='\\u' not in value)
                     + trail + catalogue[end:])
    json.loads(catalogue)
    staged.append(('components/MarkBank/figures.json', figures, 1, raw_f))
    staged.append(('scripts/markbank/authoring/maths_qfig_overrides.json', overrides, 2, raw_o))

    # Nothing is written until every assertion above has passed.
    for rel, data, indent, raw in staged:
        _save(rel, data, indent, raw)
    with open(os.path.join(ROOT, catalogue_rel), 'w', encoding='utf-8') as f:
        f.write(catalogue)
    write_record(P, verdicts)


def write_record(P, verdicts):
    by_card = {r['id']: r for r in R}
    cards = []
    for k in targets:
        for r in groups[k]:
            p = P[r['id']]
            entry = {'id': r['id'], 'kind': p['kind'], 'year': r['year'], 'level': r['level'],
                     'paper': {'higher': 'Higher', 'ordinary': 'Ordinary', 'foundation': 'Foundation'}[r['level']]
                     + ' ' + re.search(r'-(p\d(?:-project)?)-q', r['id']).group(1).replace('p', 'Paper ', 1)
                     .replace('-project', ' (Project Maths edition)'),
                     'questionRef': 'Q' + ', '.join(r['printedParts']),
                     'paperFile': f"exampapers/{r['year']}/{r['paper']}",
                     'paperPages': p['pages'] or r['sourcePages'],
                     'stemBefore': p['old'], 'stemAfter': p['new'],
                     'changed': p['kind'] in ('target', 'sibling-reworded'),
                     'glyphRepaired': p['glyph'], 'repairs': [x for x in p['repairs'] if x != 'order'],
                     'independentReading': verdicts.get(r['id'])}
            cards.append(entry)
    counts = collections.Counter(e['kind'] for e in cards)
    record = {
        'date': '2026-11-29',
        'approval': 'Alex approved this fix on 29 November 2026 (it was listed in #435, section 1, "Wider than this question").',
        'rule': __doc__.split('The rule applied here, card by card:')[1].split('Nothing is typed.')[0].strip(),
        'script': 'scripts/markbank/authoring/lift_maths_stems_20261129.py',
        'readings': 'scripts/markbank/authoring/reviews/maths-stems-20261129-readings.json',
        'counts': {'changed': sum(e['changed'] for e in cards), **counts,
                   'glyphRepaired': sum(e['glyphRepaired'] for e in cards if e['changed']),
                   'noStemAfter': sum(1 for e in cards if e['changed'] and not e['stemAfter'])},
        'cards': cards}
    with open(RECORD, 'w', encoding='utf-8') as f:
        f.write(json.dumps(record, indent=1, ensure_ascii=False) + '\n')


def printed(want, hay, pieces=4):
    """Is `want` read off the page: found in the page's text in at most `pieces` runs, in order? (A
    sentence wrapping round a diagram has the diagram's labels between its lines in page order.)"""
    pos, at = 0, 0
    for _ in range(pieces):
        if pos == len(want):
            return True
        lo, hi = 0, len(want) - pos
        while lo < hi:                       # the longest next run of `want` printed after `at`
            mid = (lo + hi + 1) // 2
            if hay.find(want[pos:pos + mid], at) >= 0:
                lo = mid
            else:
                hi = mid - 1
        if lo < min(6, len(want) - pos):
            return False
        at = hay.find(want[pos:pos + lo], at) + lo
        pos += lo
    return pos == len(want)


def main():
    P = plan()
    change = {cid: p for cid, p in P.items() if p['kind'] in ('target', 'sibling-reworded')}
    kinds = collections.Counter(p['kind'] for p in P.values())
    print(dict(kinds), 'changed', len(change), 'glyph-repaired', sum(p['glyph'] for p in change.values()))
    # What the lift may never produce.
    for cid, p in change.items():
        assert not re.search(r'(?i)\boriginal\b', p['new'] or '') or 'original' in haystack(*[
            [r['paper'].removesuffix('.pdf'), r['year']] for r in R if r['id'] == cid][0]), cid
        assert not re.search(r'[-]', p['new'] or ''), (cid, p['new'])
        assert not any(x.startswith('UNRESOLVED') for x in p['repairs']), (cid, p['repairs'])
        assert not re.search(r'Part \([a-z]+\) asks|Use the original|original diagram', p['new'] or ''), cid
        hay = haystack(*[(r['paper'].removesuffix('.pdf'), r['year']) for r in R if r['id'] == cid][0])
        for sentence in re.split(r'(?<=[.?:])\s+', p['new'] or ''):
            assert printed(squash(sentence), hay), (cid, sentence)
    readings = {}
    if os.path.exists(READINGS):
        with open(READINGS, encoding='utf-8') as f:
            readings = {j['job']: j for j in json.load(f)['jobs']}
    verdicts = {}
    for k in targets:
        for r in groups[k]:
            if P[r['id']]['kind'] in ('target', 'sibling-reworded'):
                verdicts[r['id']] = reading_verdict(r, P[r['id']]['new'], readings.get(f'{k[0]}-q{k[1]}'))
    if readings:
        unexplained = [cid for cid, v in verdicts.items() if v is None]
        print('independent reading:', collections.Counter('agrees' if v == 'agrees' else ('explained' if v else 'UNEXPLAINED') for v in verdicts.values()))
        assert not unexplained, unexplained
    if '--record' in sys.argv:
        # rewrite the per-card record only (after --write), from the same lift and readings
        assert PINNED, 'no record yet; use --write'
        for cid, p in change.items():
            r = [r for r in R if r['id'] == cid][0]
            assert (r['stem'] or '') == (p['new'] or ''), cid
            p['old'] = _RECORDED_BEFORE[cid]
        write_record(P, verdicts)
        print('record rewritten')
        return
    if '--check' in sys.argv:
        assert PINNED, 'no record to check against'
        for cid, p in change.items():
            r = [r for r in R if r['id'] == cid][0]
            assert (r['stem'] or '') == (p['new'] or ''), (cid, r['stem'], p['new'])
        print('every listed card carries what its paper prints')
        return
    if '--write' in sys.argv:
        assert not PINNED, 'already written; use --check'
        assert kinds['target'] == 273 and kinds['sibling-reworded'] == 79, kinds
        apply(P, verdicts)
        print('written')
        return
    for k in targets:
        print('##', k[0], 'Q' + k[1])
        for r in groups[k]:
            p = P[r['id']]
            if p['kind'] in ('target', 'sibling-reworded'):
                print(f"  {r['id']}: {p['new']!r}")


if __name__ == '__main__':
    main()
