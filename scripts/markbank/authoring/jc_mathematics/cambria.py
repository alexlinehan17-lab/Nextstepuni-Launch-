"""Read Cambria Math by glyph id: the JC Mathematics papers' text layer names a run of maths
letters after its FIRST letter only.

    python3 scripts/markbank/authoring/jc_mathematics/cambria.py --derive     (writes cambria-glyphs.json)

The 2026 Higher paper prints "the triangle ABC" and its text layer says "𝐴𝐴𝐴𝐴𝐴𝐴": three
glyphs (ids 1827, 1828, 1829) each followed by an invisible twin, all reported as 𝐴.
The glyph id is reliable where the ToUnicode map is not (scripts/markbank/glyph_ids.py),
and Cambria Math is a CID TrueType font, so an id means the same glyph in every subset.

The map is DERIVED, never written: a sighting is sane when it is the first glyph of a run,
or when its reported character differs from the glyph before it (a run that repeats one
character for different ids is the fault itself). Each id takes the character most of its
sane sightings report, across every JC Mathematics paper and scheme on disk; an id whose
sightings disagree is left out, so its text stays as the PDF reports it and the gates see it.
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
MAP_PATH = os.path.join(HERE, 'cambria-glyphs.json')
CORPUS = os.path.expanduser('~/Documents/Nextstepuni-Launch-/paper-trail-corpus')
FONT = 'CambriaMath'


def _runs(page):
    for tr in page.get_texttrace():
        if FONT in tr['font']:
            yield tr


def derive(paths):
    seen = defaultdict(Counter)
    printed = set()                                       # every id the documents print, cleanly sighted or not
    for path in paths:
        with fitz.open(path) as doc:
            for page in doc:
                for tr in _runs(page):
                    prev = None
                    first = True
                    for uc, gid, *_ in tr['chars']:
                        if gid < 0:
                            continue
                        printed.add(gid)
                        c = chr(uc) if uc > 0 and uc != 0xFFFD else ''
                        if c and (first or c != prev):
                            seen[gid][c] += 1
                        prev, first = c, False
                # Plain Cambria shares the ids. A plain glyph the text layer cannot name (2022 HL paper p13 prints
                # the exponents of "a^p × a^q × a^r" as 3043-3045, all U+FFFD) is printed too, so a run places it.
                for tr in page.get_texttrace():
                    if 'Cambria' in tr['font'] and FONT not in tr['font']:
                        printed.update(gid for uc, gid, *_ in tr['chars'] if gid >= 0 and uc == 0xFFFD)
    out, doubtful = {}, {}
    for gid, cnt in sorted(seen.items()):
        (c, n), total = cnt.most_common(1)[0], sum(cnt.values())
        if n / total >= 0.8:
            out[str(gid)] = {'c': c, 'sightings': n, 'of': total}
        else:
            doubtful[str(gid)] = dict(cnt)
    # The font orders each alphabet and the digits by glyph id: capitals A-Z, then a-z, in
    # one run (1827 = A ... 1852 = Z, 1853 = a ... 1878 = z). So every derived glyph of a run
    # implies the run's start, and the run's start is decided by all of them together: a
    # glyph whose own sightings disagree with the run (3004 sighted as B where 3002 = A and
    # 3051 = x put C there) is overruled, and a glyph never sighted cleanly inside the run
    # (1843 between P and R) is read from its place. Every such decision is recorded.
    runs = defaultdict(lambda: defaultdict(int))          # family -> start id -> sightings
    keyed = {}
    for g, v in out.items():
        k = _style(v['c'])
        if k:
            keyed[int(g)] = k
    for g, (fam, i) in keyed.items():
        runs[fam][g - i] += out[str(g)]['sightings']
    for fam, starts in runs.items():
        for start in sorted(starts):
            members = [g for g, (f, i) in keyed.items() if f == fam and g - i == start]
            size = 10 if 'DIGIT' in fam else 52
            rivals = [g for g, (f, i) in keyed.items() if f == fam and g - i != start and start <= g < start + size]
            for g in rivals:
                rs = g - keyed[g][1]
                if len(members) >= 3 and starts[start] >= 3 * starts.get(rs, 0):
                    c = _char(fam, g - start)
                    if c and c != out[str(g)]['c']:
                        out[str(g)] = {'c': c, 'overruled': out[str(g)], 'run': f'{fam} from {start}'}
            span = range(start, start + size)
            if len(members) >= 3:
                for g in span:
                    if str(g) in doubtful:
                        c = _char(fam, g - start)
                        if c:
                            out[str(g)] = {'c': c, 'inferred': f'{fam} run from {start}', 'sightings': doubtful.pop(str(g))}
                    elif str(g) not in out and g in printed:
                        # printed only inside a run that repeats its first letter (OL 2023 p11 "Ava", "Jakub":
                        # 1874 and 1873 between 1872 = t and 1875 = w), or only in plain Cambria, so never sighted cleanly
                        c = _char(fam, g - start)
                        if c:
                            out[str(g)] = {'c': c, 'inferred': f'{fam} run from {start}', 'sightings': {}}
    # An id the text layer names nowhere in the corpus (every sighting U+FFFD) and no run places is
    # read off the print, only with the evidence recorded beside it.
    for g, (c, why) in READ_OFF_PRINT.items():
        if g in printed and str(g) not in out:
            out[str(g)] = {'c': c, 'readOffPrint': why}
    return out, doubtful


# Leaving Cert Mathematics derived the same pair from their neighbours (derive_glyphs.py, NEIGHBOUR: "in the
# 4672='(' 4673=')' bracket run"). The desk rendered both ids in the print (2025 HL scheme p11, 2025 OL
# scheme p19): a tall round bracket each side of a fraction (desk notes, 15 Dec 2026).
READ_OFF_PRINT = {
    4672: ('(', "the 4672='(' 4673=')' bracket run (Leaving Cert derive_glyphs.py NEIGHBOUR); printed as the "
                "opening bracket before a fraction, 2025 HL scheme p11 and 2025 OL scheme p19"),
    4673: (')', "same run; printed as the closing bracket after the fraction on the same lines"),
    # Leaving Cert names the next pair the same way (derive_glyphs.py: 4674 '[' "follows 4673=')'", 4675 ']'
    # "in the same run, closes it"). 2022 OL scheme p13 prints them as tall square brackets around 14/21 + 15/21.
    4674: ('[', "follows 4673=')' in the bracket run (Leaving Cert derive_glyphs.py); printed as the opening square "
                "bracket before 14/21 + 15/21, 2022 OL scheme p13 Q10(a)"),
    4675: (']', "same run; printed as the closing square bracket after 15/21 on the same line"),
    3120: ('4', "the small-digit run 3117..3122 derives as 1, 2, 3, ?, 5, 6; printed as the 4 of 14/21 in the High "
                "Partial Credit row of 2022 OL scheme p13 Q10(a)"),
    # Plain Cambria, unnamed by the text layer; the shared Leaving Cert table (glyphmap.json) also reads it '7'.
    3123: ('7', "next in the small-digit run 3117..3122 (1..6); printed as the 7 of 5^7 x 25^3, 2023 HL paper p17 Q9(c)"),
}


_DIGITS = ['ZERO', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE']


def _style(c):
    """('MATHEMATICAL ITALIC', 49) for 𝑥 (capitals 0-25, smalls 26-51); digits 0-9; else None."""
    if c == 'ℎ':
        return ('MATHEMATICAL ITALIC', 26 + 7)
    try:
        name = unicodedata.name(c)
    except ValueError:
        return None
    m = re.match(r'^(MATHEMATICAL [A-Z\- ]*?)(SMALL|CAPITAL|DIGIT) ([A-Z]+)$', name)
    if not m:
        return None
    fam, kind, tail = m.group(1).strip(), m.group(2), m.group(3)
    if kind == 'DIGIT':
        return (fam + ' DIGIT', _DIGITS.index(tail)) if tail in _DIGITS else None
    if len(tail) != 1:
        return None
    return (fam, ord(tail) - 65 + (26 if kind == 'SMALL' else 0))


def _char(fam, i):
    if fam.endswith('DIGIT'):
        return unicodedata.lookup(f'{fam} {_DIGITS[i]}') if 0 <= i < 10 else None
    if not 0 <= i < 52:
        return None
    if fam == 'MATHEMATICAL ITALIC' and i == 26 + 7:
        return 'ℎ'
    kind = 'SMALL' if i >= 26 else 'CAPITAL'
    try:
        return unicodedata.lookup(f'{fam} {kind} {chr(65 + i % 26)}')
    except KeyError:
        return None


def load():
    with open(MAP_PATH, encoding='utf-8') as fh:
        return {int(k): v['c'] for k, v in json.load(fh)['byGlyphId'].items()}


def fix_table(page, table):
    """{(block, line, span, char): character or None} for the page's Cambria Math glyphs.

    The shape mathtext.words / mathtext.fractions take as `fix` (am_glyphs.py made it for
    Applied Maths). The text trace lists each real glyph (id >= 0) at the origin rawdict
    gives it; a rawdict character with no glyph of its own is the invisible twin (id -1)
    and maps to None, so it is skipped rather than collapsed. A glyph id the map cannot
    read becomes U+FFFD, which every gate refuses."""
    trace = {}
    for tr in _runs(page):
        for uc, gid, origin, *_ in tr['chars']:
            if gid < 0:
                continue
            key = (round(origin[0], 1), round(origin[1], 1))
            trace.setdefault(key, []).append(table.get(gid, '\ufffd'))
    # Plain Cambria shares Cambria Math's font collection and glyph ids. A plain Cambria glyph the text
    # layer cannot name (U+FFFD in the trace; HL 2023 p18 prints the decimal point of "1·5%" as id 3401,
    # read "\u0d49") takes the derived character for its id, or U+FFFD where the map has none (2022 HL p13's
    # exponent 3044 reached a card as "\u0be4"); every other plain Cambria character stays.
    plain = {}
    for tr in page.get_texttrace():
        if 'Cambria' in tr['font'] and FONT not in tr['font']:
            for uc, gid, origin, *_ in tr['chars']:
                if uc == 0xFFFD and gid >= 0:      # unnamed by the map too: U+FFFD, which the gates refuse (rawdict
                    plain[(round(origin[0], 1), round(origin[1], 1))] = table.get(gid, '\ufffd')   # gives chr(id))
    fix, used = {}, set()
    raw = page.get_text('rawdict')
    for bi, b in enumerate(raw['blocks']):
        for li, l in enumerate(b.get('lines', [])):
            for si, s in enumerate(l['spans']):
                if FONT not in s['font']:
                    if plain and 'Cambria' in s['font']:
                        for ci, c in enumerate(s['chars']):
                            key = (round(c['origin'][0], 1), round(c['origin'][1], 1))
                            if key in plain:
                                fix[(bi, li, si, ci)] = plain[key]
                    continue
                for ci, c in enumerate(s['chars']):
                    key = (round(c['origin'][0], 1), round(c['origin'][1], 1))
                    hit = next((k for k in (key, (round(key[0] - 0.1, 1), key[1]), (round(key[0] + 0.1, 1), key[1]))
                                if k in trace and k not in used), None)
                    if hit is None:
                        fix[(bi, li, si, ci)] = None
                    else:
                        used.add(hit)
                        fix[(bi, li, si, ci)] = trace[hit][0]
    return fix, raw


def repaired_lines(page, table):
    """rawdict lines with the glyph fix applied to each span's 'text', and the fix table."""
    fix, raw = fix_table(page, table)
    out = []
    for bi, b in enumerate(raw['blocks']):
        for li, l in enumerate(b.get('lines', [])):
            for si, s in enumerate(l['spans']):
                chars = []
                for ci, c in enumerate(s['chars']):
                    k = (bi, li, si, ci)
                    if k in fix:
                        if fix[k] is not None:
                            chars.append(fix[k])
                    else:
                        chars.append(c['c'])
                s['text'] = ''.join(chars)
            out.append(l)
    return out, fix


if __name__ == '__main__':
    if '--derive' in sys.argv:
        paths = sorted(glob.glob(f'{CORPUS}/exampapers/20*/JC003?LP000EV.pdf')
                       + glob.glob(f'{CORPUS}/markingschemes/20*/JC003?LP000EV.pdf'))
        table, doubtful = derive(paths)
        with open(MAP_PATH, 'w', encoding='utf-8') as fh:
            json.dump({'note': __doc__.strip().split('\n\n')[1], 'sources': [os.path.relpath(p, CORPUS) for p in paths],
                       'byGlyphId': table, 'doubtful': doubtful}, fh, ensure_ascii=False, indent=1)
        print(len(paths), 'documents;', len(table), 'glyph ids derived;', len(doubtful), 'left doubtful:', doubtful)
