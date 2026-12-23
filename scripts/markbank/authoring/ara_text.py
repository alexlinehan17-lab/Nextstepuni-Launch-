#!/usr/bin/env python3
"""Arabic pages, read so that what comes out is what the SEC printed.

    python3 scripts/markbank/authoring/ara_text.py examiner-reports/arabic/schemes/2023-hl.pdf 3
    python3 scripts/markbank/authoring/ara_text.py --audit examiner-reports/arabic

Why this file exists
--------------------
Arabic is the first right-to-left subject in the bank, and every ordinary
reader in this repo gets it wrong in the same four ways. `ja_text.py` had to
fold ruby runs back before Japanese could be counted; this is the same job for
a script that runs the other way.

A PDF text layer stores glyphs in the order they are PAINTED, which for Arabic
set by Word is visual order — leftmost glyph first. Getting logical order back
is one reversal, and PyMuPDF already does it. The trouble is what the reversal
takes with it.

**1 · A ligature glyph is ONE glyph and several characters.** Arabic Typesetting
draws لد as a single glyph whose ToUnicode entry is the two-character string
"لد". PyMuPDF reverses CHARACTERS, so that glyph comes back as "دل" and the
2023 Higher scheme answers "تقود التقدم في البدل" where the page prints
"تقود التقدم في البلد" — a different word. It is not a rare shape: the same
fault turns باحثاً into ابحثاً, يقوله into يقوهل, الاعتماد into الاعامتد,
المخبز into اخملبز and بالله into ابلله, on the one page. So the reversal has
to be done over GLYPHS, and `page.get_texttrace()` is the only PyMuPDF call
that says where a glyph begins: a character whose glyph id is -1 is a
CONTINUATION of the character before it, never a glyph of its own.

**2 · A number is a left-to-right island inside a right-to-left line.** Reverse
the glyphs of ١٩٠٨ and you get ٨٠٩١, which is how the 2024 Higher paper's dates
read out of every naive extraction. Digits — Arabic-Indic and European alike —
and the separators inside a number are re-reversed after the line is, which is
the Unicode bidi rule for classes AN and EN, applied backwards.

**3 · Latin runs are islands too.** "5 marks", "(Accept any 4)" and
"Communication and Content" sit in the same table as the Arabic and come back
as "skram 5" without the same treatment.

**4 · The shaped forms are not the letters.** The text layer holds Arabic
Presentation Forms — FE97 ARABIC LETTER TEH INITIAL FORM rather than 062A
ARABIC LETTER TEH — because the glyphs were shaped before they were painted.
NFKC folds every one of them back, including the FC.. and FEF.. ligatures, and
is the only normalisation applied: the tatweel (0640) the SEC uses to stretch a
word is dropped, since it is typography and not spelling.

What this file does NOT fix
---------------------------
Some glyphs have no honest ToUnicode entry at all. Word writes a ligature
glyph's entry from whatever codepoint the subset happened to land on, so a
lam-alef comes back as ARMENIAN CAPITAL LETTER DA, a lam-heh as NKO LETTER NYA
WOLOSO and an ain as COMBINING RING ABOVE. Those are counted, never guessed:
`--audit` reports the rate per file and `alien_runs()` names the words they
damage. See ARABIC.md for the corpus-wide measurement and what it decided.
"""
import argparse
import collections
import glob
import os
import re
import sys
import unicodedata

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

# Arabic proper, the supplement, and the two Presentation Forms blocks the
# shaper emits. Anything else non-ASCII inside an Arabic line is a glyph whose
# ToUnicode entry is wrong — see alien_runs().
ARABIC_RANGES = ((0x0600, 0x06FF), (0x0750, 0x077F),
                 (0xFB50, 0xFDFF), (0xFE70, 0xFEFF))
# The kashida. Printed to stretch a word to the measure; not part of the word.
TATWEEL = 'ـ'
# Letters the SEC's fonts reach for that are not the Arabic ones. Word's shaper
# hands back the PERSIAN yeh (U+06CC ی) for ي, the keheh (U+06A9 ک) for ك and
# the heh doachashmee (U+06BE ھ) for ه, all of which print identically in this
# type and none of which is a letter of Arabic. Folded, so a search for
# "الصحيحة" finds the 2021 papers too — it did not, and Part 1 of both 2021
# sittings went uncounted for it. The alef maksura ى is NOT folded: that one is
# a real Arabic letter and a different word from one ending in ي.
FOREIGN_FORMS = str.maketrans({'ی': 'ي', 'ک': 'ك', 'ھ': 'ه', 'ے': 'ي'})
# Digits that read left to right inside a right-to-left line: European,
# Arabic-Indic (٠١٢٣…) and Extended Arabic-Indic (۰۱۲۳…).
DIGITS = set('0123456789') | {chr(c) for c in range(0x0660, 0x066A)} \
    | {chr(c) for c in range(0x06F0, 0x06FA)}
# Characters that stay inside a number run rather than ending it. The bidi
# algorithm calls these CS — comma, full stop, colon, solidus and the Arabic
# separators — and they bind digits on BOTH sides into one left-to-right run.
# A HYPHEN does not: it is class ES, which binds European digits only, so the
# Arabic-Indic range "١-٤" is two runs with a neutral between them and the SEC
# prints it that way. Gluing on the hyphen turned "من ١-٤" into "من ٤-١" on
# every Higher comprehension head, and "١٩٠٨-١٩٢١" is still right without it
# because each year re-reverses on its own.
NUMBER_GLUE = set('.,:/%٫٬')
# Two printed columns are never a word-space apart; a real word-space in this
# type is under a third of the point size. Measured on the scheme tables, whose
# narrowest cell gap is nine points at 22pt type.
COLUMN_GAP_PT = 9.0


def is_arabic(ch):
    o = ord(ch)
    return any(lo <= o <= hi for lo, hi in ARABIC_RANGES)


def is_ltr_island(ch):
    """True for a character that keeps its own left-to-right order in an RTL line."""
    return ch in DIGITS or ('a' <= ch <= 'z') or ('A' <= ch <= 'Z')


_GLYPHMAP = None
_HASH_CACHE = {}


def _glyphmap():
    global _GLYPHMAP
    if _GLYPHMAP is None:
        import ara_glyphs
        _GLYPHMAP = ara_glyphs.load()
    return _GLYPHMAP


def _outline_hashes(doc):
    """Per-document {font: {gid: outline hash}}, computed once.

    The cache holds the document itself alongside its hashes. Keying on id()
    alone is not safe: CPython reuses the id of a collected object, so a
    document opened after another was closed can inherit the previous one's
    glyph map — which is a wrong LETTER, silently, on whichever page reads
    next. Holding the reference keeps the id alive for as long as the entry is.
    """
    key = id(doc)
    hit = _HASH_CACHE.get(key)
    if hit is not None and hit[0] is doc:
        return hit[1]
    import ara_glyphs
    if len(_HASH_CACHE) > 8:
        _HASH_CACHE.clear()
    _HASH_CACHE[key] = (doc, ara_glyphs.doc_hashes(doc))
    return _HASH_CACHE[key][1]      # (hashes, blanks)


def _glyphs(span, hashes=None, gids_out=None):
    """Split a texttrace span's characters into GLYPHS, in painting order.

    A character whose glyph id is -1 is the second (or third) character of the
    glyph before it — the ToUnicode entry for a ligature. It must travel with
    that glyph through the reversal, or the letters inside the ligature come
    out backwards. This is the whole reason ara_text exists.

    A glyph the font's ToUnicode does not name at all arrives as U+FFFD. Where
    the same OUTLINE is named by another file in the corpus, ara_glyphs supplies
    that name; where it is not, the U+FFFD stands, so the word is reported
    damaged rather than quietly given a letter it does not have.
    """
    import ara_glyphs
    out = []
    gh = (hashes[0] if hashes else {}).get(span['font']) or {}
    blank = (hashes[1] if hashes else {}).get(span['font']) or set()
    table = _glyphmap()
    gids, recovered = [], set()
    for uni, gid, origin, bbox in span['chars']:
        ch = chr(uni)
        if gid == -1 and out:
            out[-1] = (out[-1][0] + ch, out[-1][1], out[-1][2])
            continue
        gids.append(gid)
        if ara_glyphs.unnamed(ch):
            # A glyph with no outline paints nothing, so it is a space, not a
            # letter the reader failed to read.
            if gid in blank:
                ch = ' '
            else:
                named = {table.get(f"{span['font']}|{h}")
                         for h in gh.get(gid, ())}
                named.discard(None)
                ch = named.pop() if len(named) == 1 else '\ufffd'
        elif ch == '\u00ad':
            # A SOFT hyphen is never painted: it is a place a line MAY break,
            # invisible everywhere else, and a browser hides it. A glyph that
            # is drawn and tagged U+00AD is a visible mark Word mis-tagged —
            # 2026 Higher's scheme prints "أ- السفر (تلفزيون- ك ...)" with a
            # hyphen the page shows and the text layer calls soft (2019 and
            # 2026 only). Its OUTLINE is named, as everywhere else, by the
            # corpus map, which names that outline "-" from the 487 places
            # the corpus tags it U+002D; with no single name it stays as read.
            named = {table.get(f"{span['font']}|{h}")
                     for h in gh.get(gid, ())}
            named.discard(None)
            if len(named) == 1:
                ch = named.pop()
        elif ch == ' ' and gid not in blank:
            # A space tag on a glyph that paints something. 2017 tags the
            # kashida stroke inside a seen or sheen (gid 785) as a space, so its
            # width read as a word break, "س يدنا" for "سيدنا" and "ش بكته" for
            # "شبكته". The corpus map names that outline "ـ", and the kashida
            # joins the word. 2017 tags vowel marks the same way ("آسيا", "الآن",
            # "مقالاً" lost them); such a mark is flagged, so it is never written
            # on a glyph with no letter (a hamza so tagged sits in the bracket's
            # run of 2017 Ordinary's "(أ)"). With no single name it stays a space.
            named = {table.get(f"{span['font']}|{h}")
                     for h in gh.get(gid, ())}
            named.discard(None)
            if len(named) == 1:
                ch = named.pop()
                if all(unicodedata.category(c) == 'Mn' for c in ch):
                    recovered.add(len(out))
        elif len(ch) == 1 and ch.isascii() and not ch.isspace() \
                and gid in blank:
            ch = ' '      # the junk form of a glyph that paints nothing
        elif len(ch) == 1 and ch.isascii() and not ch.isspace():
            # The third junk form, in the sittings before 2016: Word writes a
            # glyph's position in the subset as an ASCII letter, so 2011
            # Higher's text layer reads "القسمAالأ2@" with a capital A for
            # every space-width glyph and a Latin letter for a missing Arabic
            # one. ara_glyphs.derive already drops these readings before it
            # votes; here an ASCII letter is replaced only where the corpus
            # names that very OUTLINE with an Arabic letter, so a genuine
            # Latin word set in a Latin font is never touched.
            named = {table.get(f"{span['font']}|{h}")
                     for h in gh.get(gid, ())}
            named.discard(None)
            if len(named) == 1:
                cand = named.pop()
                if any(ara_glyphs._is_arabic(c) for c in cand):
                    ch = cand
        out.append((ch, bbox, origin))
    # Two tags the sittings to 2017 get wrong, put right where the corpus names
    # the outline one way. A zero-width glyph tagged as a whole letter whose
    # outline is a combining mark is that mark: the hamza of "لأ" and of "أ",
    # drawn on its own (gid 531, tagged "أ") read "ا ألقواس" for "الأقواس" and
    # "(أأ)" for "(أ)". A lam-alif drawn as one glyph and tagged only "ل" (gid
    # 1183-1185) is the lam-alif: the tag dropped the alif, "مقالً" for "مقالاً".
    for i, (text, bbox, origin) in enumerate(out):
        if len(text) != 1 or text.isspace():
            continue
        named = {table.get(f"{span['font']}|{h}") for h in gh.get(gids[i], ())}
        named.discard(None)
        if len(named) != 1:
            continue
        name = unicodedata.normalize('NFKC', named.pop())
        if (bbox[2] - bbox[0] < 0.05 and unicodedata.category(text) != 'Mn' and name
                and all(unicodedata.category(c) == 'Mn' for c in name)):
            out[i] = (name, bbox, origin)
        elif name == text + 'ا' and text == 'ل':
            out[i] = (name, bbox, origin)
    if gids_out is not None:
        gids_out.extend(gids)
    return [g + (True,) if i in recovered else g for i, g in enumerate(out)]


_INK_CACHE = {}


def _ink_boxes(doc):
    """Per-document {font: {gid: [(left, right) of the glyph's ink, in ems from its origin]}}.

    A vowel mark is a zero-width glyph: its box in the text trace is a line at its origin, and
    its ink is drawn to one side of that (Arabic Typesetting draws a fatha from the origin to
    0.14 em right of it). Where a mark stands is where its ink is, which the glyph's own outline
    header gives. Every subset of a typeface is read, as for the outline hashes, and the document
    is held with its entry for the same reason as there.
    """
    key = id(doc)
    hit = _INK_CACHE.get(key)
    if hit is not None and hit[0] is doc:
        return hit[1]
    import struct
    import ara_glyphs
    per = collections.defaultdict(lambda: collections.defaultdict(list))
    seen = set()
    for pno in range(doc.page_count):
        for info in doc[pno].get_fonts(full=True):
            xref, base = info[0], info[3]
            if xref in seen:
                continue
            seen.add(xref)
            try:
                buf = doc.extract_font(xref)[3]
                t = ara_glyphs._tables(buf)
                ho = t['head'][0]
                upm = struct.unpack('>H', buf[ho + 18:ho + 20])[0]
                fmt = struct.unpack('>h', buf[ho + 50:ho + 52])[0]
                n = struct.unpack('>H', buf[t['maxp'][0] + 4:t['maxp'][0] + 6])[0]
                lo, go = t['loca'][0], t['glyf'][0]
                if fmt == 0:
                    locs = [struct.unpack('>H', buf[lo + 2 * i:lo + 2 * i + 2])[0] * 2
                            for i in range(n + 1)]
                else:
                    locs = [struct.unpack('>I', buf[lo + 4 * i:lo + 4 * i + 4])[0]
                            for i in range(n + 1)]
                for gid in range(n):
                    a, b = locs[gid], locs[gid + 1]
                    if b - a >= 10:
                        x0, _y0, x1, _y1 = struct.unpack('>hhhh', buf[go + a + 2:go + a + 10])
                        per[base.split('+')[-1]][gid].append((x0 / upm, x1 / upm))
            except Exception:
                continue
    if len(_INK_CACHE) > 8:
        _INK_CACHE.clear()
    _INK_CACHE[key] = (doc, {name: dict(g) for name, g in per.items()})
    return _INK_CACHE[key][1]


def _unreverse_islands(text):
    """Put the left-to-right runs of an already-reversed line back the right way.

    After the glyph list of an RTL line is reversed, its Arabic reads correctly
    and everything that is not Arabic reads backwards: ١٩٠٨ became ٨٠٩١ and
    "marks" became "skram". Both are bidi classes that the algorithm lays out
    left to right regardless of the paragraph direction, so both are reversed
    again here — a digit run together with the separators printed inside it,
    and a Latin run together with the spaces printed inside it.
    """
    out = []
    i = 0
    n = len(text)
    while i < n:
        if is_ltr_island(text[i]):
            j = i
            while j < n and (is_ltr_island(text[j])
                             or (text[j] in NUMBER_GLUE | {' '}
                                 and j + 1 < n and is_ltr_island(text[j + 1]))):
                j += 1
            out.append(text[i:j][::-1])
            i = j
        else:
            out.append(text[i])
            i += 1
    return ''.join(out)


def _mirror_brackets(text):
    """Undo the bidi mirroring Word baked into the character, not the glyph.

    A parenthesis printed at the RIGHT-hand (opening) end of an Arabic clause
    is stored by Word as U+0029, the closing one, because that is the shape a
    reader sees there. Recovered into logical order it opens the clause with
    ")". The source is not consistent about it — the same 2021 Higher line
    prints "(أ) رأينا …" one way and ")جملة في محل نصب(" the other — so the
    brackets are read by DEPTH rather than by their codepoint: whichever
    bracket stands where an opener belongs is the opener.
    """
    out, depth = [], 0
    for ch in text:
        if ch in '()':
            if depth == 0:
                out.append('(')
                depth += 1
            else:
                out.append(')')
                depth -= 1
        else:
            out.append(ch)
    return ''.join(out)


# A hamza the shaper drew as its own glyph, on a letter that already carries
# one. Word gives the base letter its real codepoint AND the mark, so أ comes
# back as "أٔ" — a doubled hamza, which is not how the word is spelled. On a
# BARE carrier the mark is the spelling and is composed onto it instead.
# Seat the marks of a mark-only run (page_lines): on since 8 Dec 2026, when the 49 cards it
# changed were read against their pages. ARABIC_SEAT_ORPHANS=0 reads as before, for comparison.
SEAT_ORPHANS = os.environ.get('ARABIC_SEAT_ORPHANS', '1') != '0'
HAMZA_ON = {'ا': 'أ', 'و': 'ؤ', 'ي': 'ئ', 'ى': 'ئ'}
HAMZA_BELOW_ON = {'ا': 'إ'}
CARRIES_HAMZA = 'أإآؤئ'


def _fold_hamza(text):
    out = []
    for ch in text:
        if ch == '\u0654' and out:
            if out[-1] in CARRIES_HAMZA:
                continue
            if out[-1] in HAMZA_ON:
                out[-1] = HAMZA_ON[out[-1]]
                continue
        if ch == '\u0655' and out:
            if out[-1] in CARRIES_HAMZA:
                continue
            if out[-1] in HAMZA_BELOW_ON:
                out[-1] = HAMZA_BELOW_ON[out[-1]]
                continue
        # A madda drawn on its own over an alif the font tags "أ" (2017's
        # "أٓسيا", "أٓخر") is the alif madda the page prints: "آسيا", "آخر".
        if ch == '\u0653' and out and out[-1] in 'اأ':
            out[-1] = 'آ'
            continue
        out.append(ch)
    return ''.join(out)


def _normalise(text):
    """Fold the shaped forms back to letters and drop the kashida."""
    text = unicodedata.normalize('NFKC', text)
    text = text.replace(TATWEEL, '').translate(FOREIGN_FORMS)
    # A part label typed as ")ج(" is the same label as "(ج)"; the SEC's own
    # source is inconsistent between the two and the brackets carry no meaning
    # beyond marking the label. Normalise the pair, never the contents.
    text = re.sub(r'\)\s*([؀-ۿ])\s*\(', r'(\1)', text)
    text = _mirror_brackets(text)
    # NFKC unshapes the presentation forms but leaves a hamza sitting as its
    # own combining mark — أ comes back as ا + U+0654, which reads "أٔ". NFC
    # puts it back on its letter, which is how the SEC spells the word.
    text = unicodedata.normalize('NFC', text)
    text = _fold_hamza(text)
    return re.sub(r'[ \t]+', ' ', text).strip()


def span_text(span, hashes=None):
    """One texttrace span, in logical order."""
    glyphs = _glyphs(span, hashes)
    rtl = bool(span.get('bidi_lvl', 0) % 2) or any(
        is_arabic(c) for g in glyphs for c in g[0])
    if rtl:
        glyphs = list(reversed(glyphs))
    text = ''.join(g[0] for g in glyphs)
    if rtl:
        text = _unreverse_islands(text)
    return text


SEAT_IN_LIGATURES = os.environ.get('ARABIC_SEAT_IN_LIGATURES', '1') != '0'


def page_lines(page, clip=None):
    """Every line of a page, in logical order, with its display bbox.

    Returns dicts: {'text', 'bbox' (x0, y0, x1, y1 in display space), 'rtl',
    'size'}.

    `clip`, an (x0, x1) pair in display space, keeps only the glyphs whose
    centre falls inside it: one COLUMN of a ruled table. The scheme sets its
    question label, its marks cell and its answer cell on one baseline, so a
    whole-width line welds them ("Seven 35 marks تجدر الإشارة إلى:"); read a
    column at a time, each cell is its own text. Without it, every glyph is
    kept, exactly as before.

    A line is built from GLYPHS, not from spans. A texttrace span groups by
    style and not by position: on 2025 Higher page 4 one span holds both
    "بالمشي" at x=265 and "ترشيد" at x=523, because Word justifies the measure
    by widening the advances inside a single run. Reading that span as a unit
    put the first two words of the paragraph into the middle of the line —
    every letter right, the sentence wrong — which is the same class of fault
    as reading the ligature backwards, and just as invisible. So each glyph is
    placed by its own origin, the line is assembled right to left across the
    whole measure, and a word space is whatever gap the type itself calls one.
    """
    mat = page.rotation_matrix
    hashes = _outline_hashes(page.parent)
    inks = _ink_boxes(page.parent) if SEAT_IN_LIGATURES else {}
    rows = collections.defaultdict(list)
    orphans = []
    for span in page.get_texttrace():
        if span.get('type') != 0 or not span['chars']:
            continue
        size = span.get('size', 0) or 0
        space = span.get('spacewidth') or size * 0.25
        placed, pending, recovered, pending_at = [], '', '', []
        ink = inks.get(span['font']) or {}
        run = pymupdf.Point(span.get('dir') or (1, 0)) * mat - pymupdf.Point(0, 0) * mat
        gids, stands = [], []            # where each waiting mark's ink stands, or None
        for glyph, gid in zip(_glyphs(span, hashes, gids), gids):
            text, bbox, origin = glyph[:3]
            if not text.strip():
                continue
            # A mark read from a glyph tagged as a space (_glyphs) waits like any
            # other, but only a letter takes it.
            if len(glyph) > 3:
                recovered += text
                continue
            # A vowel sign, a shadda or a tanween is drawn as its own glyph
            # with its own origin, and that origin can sit anywhere near the
            # letter it belongs to. Sorting it by its own x printed "تح ّدي"
            # for "تحدّي" and "باحثا عًن" for "باحثاً عن". In a run painted
            # left to right the mark is laid down BEFORE the letter it sits
            # on, so it waits for that letter and is then written after it,
            # which is the order Unicode combining marks require anyway.
            if all(unicodedata.category(c) == 'Mn' for c in text):
                pending += text
                cands = ink.get(gid) or []
                at = None
                if cands and run.x > 0.9 and all(abs(a - cands[0][0]) < 0.05 and abs(b - cands[0][1]) < 0.05
                                                 for a, b in cands):
                    at = (pymupdf.Point(origin) * mat).x + (cands[0][0] + cands[0][1]) / 2 * size
                stands.append((text, at))
                pending_at.append((text, pymupdf.Rect(bbox) * mat, at))
                continue
            r = pymupdf.Rect(bbox) * mat
            if clip is not None and not (clip[0] <= (r.x0 + r.x1) / 2 < clip[1]):
                pending, recovered, pending_at, stands = '', '', [], []   # its marks belong to it, outside too
                continue
            base = pymupdf.Point(origin) * mat
            placed.append({'text': (_seat_in_ligature(text, r, stands) or text + pending)
                           + _on_letter(text, recovered), 'rect': r,
                           'size': size, 'space': space, 'base': base.y})
            pending, recovered, pending_at, stands = '', '', [], []
        if (pending or recovered) and placed:
            placed[-1]['text'] += pending + _on_letter(placed[-1]['text'], recovered)
        elif pending and SEAT_ORPHANS:
            orphans.extend(pending_at)
        # Keyed on the BASELINE, not on the ink — and on the SPAN's baseline
        # where a glyph's own is only slightly off it. Arabic Typesetting sets
        # the لمج of المجتمع three points above the line it belongs to, on its
        # own text-matrix origin, so both the ink test and the raw baseline put
        # that one ligature on a line of its own: "ا تمع" on one line and
        # "لمج" on the next, which is not a word the SEC printed. A run of type
        # is one printed line unless it is displaced by a good part of its own
        # body size, which is what a real line break looks like.
        if placed:
            bases = sorted(g['base'] for g in placed)
            median = bases[len(bases) // 2]
            tol = max(0.35 * (size or 10), 1.0)
            for g in placed:
                key = median if abs(g['base'] - median) < tol else g['base']
                rows[round(key, 0)].append(g)
    ys = sorted(rows)
    merged = []
    for y in ys:
        # Baselines within two points are one printed line: the SEC's Arabic
        # and its Latin gloss sit on slightly different baselines in the same
        # row of the same table.
        if merged and y - merged[-1][0] <= 2.0:
            merged[-1][1].extend(rows[y])
        else:
            merged.append((y, list(rows[y])))
    # A short raised run can belong to a surrounding line rather than form a
    # separate line: the first taa of تتميز in 2016 Ordinary Q9(b) is raised
    # 3.06 pt. Require overlapping bodies, a unique enclosing line and a short
    # Arabic run; then read its glyphs in the same horizontal order as usual.
    detached = []
    for index, (y, gs) in enumerate(merged):
        unique = _drop_overprints(gs)
        if not unique or len(unique) > 2 or not all(is_arabic(c) for g in unique for c in g['text']):
            continue
        box = pymupdf.Rect(min(g['rect'].x0 for g in unique), min(g['rect'].y0 for g in unique),
                           max(g['rect'].x1 for g in unique), max(g['rect'].y1 for g in unique))
        size = max(g['size'] for g in unique)
        if box.width > 2 * size:
            continue
        candidates = []
        for j, (other_y, other) in enumerate(merged):
            if j == index or len(other) <= len(gs) or abs(other_y - y) > 0.35 * size:
                continue
            other_box = pymupdf.Rect(min(g['rect'].x0 for g in other), min(g['rect'].y0 for g in other),
                                    max(g['rect'].x1 for g in other), max(g['rect'].y1 for g in other))
            overlap = min(box.y1, other_box.y1) - max(box.y0, other_box.y0)
            if (other_box.x0 <= box.x0 and box.x1 <= other_box.x1
                    and overlap > 0.7 * min(box.height, other_box.height)):
                candidates.append(j)
        if len(candidates) == 1:
            detached.append((index, candidates[0]))
    for source, target in detached:
        merged[target][1].extend(merged[source][1])
    removed = {source for source, _target in detached}
    merged = [row for index, row in enumerate(merged) if index not in removed]
    # A run that paints only marks (the older schemes set many a final vowel so:
    # "مسرعاً", "تلكَ") has nothing of its own to sit on. Each such mark goes on
    # the one single letter it stands over on its line; over a ligature, a bracket
    # or nothing, it stays unread, as before.
    merged = [(y, _drop_overprints(gs)) for y, gs in merged]
    seen_marks = set()
    for mark, mr, ink_x in orphans:
        mark_key = (mark, tuple(round(v, 3) for v in mr))
        if mark_key in seen_marks:
            continue
        seen_marks.add(mark_key)
        if mark in ('\u0653', '\u0654', '\u0655'):
            # A separate madda stands just left of its bare alif’s advance box
            # (0.6–0.9 pt on the inspected older schemes), including the alif of لا.
            mx = (mr.x0 + mr.x1) / 2
            if clip is not None and not (clip[0] <= mx < clip[1]):
                continue
            candidates = [g for _y, gs in merged for g in gs
                          if ''.join(c for c in unicodedata.normalize('NFKC', g['text'])
                                     if unicodedata.category(c) != 'Mn') in ('ا', 'لا')
                          and g['rect'].x0 - 1.0 <= mx <= g['rect'].x1 + 0.3
                          and min(g['rect'].y1, mr.y1) - max(g['rect'].y0, mr.y0) > 0.3 * g['rect'].height]
            if len(candidates) == 1:
                candidates[0]['text'] += mark
            continue
        # Short vowels, tanween, shadda and sukun over a unique glyph. For a
        # ligature, use the same measured-ink seating as marks in its own run.
        if not all('\u064b' <= c <= '\u0652' for c in mark):
            continue
        mx = (mr.x0 + mr.x1) / 2
        if clip is not None and not (clip[0] <= mx < clip[1]):
            continue
        over = [g for _y, gs in merged for g in gs
                if g['rect'].x0 - 0.3 <= mx <= g['rect'].x1 + 0.3
                and min(g['rect'].y1, mr.y1) - max(g['rect'].y0, mr.y0) > 0.3 * g['rect'].height]
        if len(over) != 1 and ink_x is not None:
            over = [g for _y, gs in merged for g in gs
                    if g['rect'].x0 <= ink_x <= g['rect'].x1
                    and min(g['rect'].y1, mr.y1) - max(g['rect'].y0, mr.y0) > 0.3 * g['rect'].height]
        if len(over) != 1:
            continue
        base = [c for c in unicodedata.normalize('NFKC', over[0]['text'])
                if unicodedata.category(c) != 'Mn']
        if len(base) == 1 and is_arabic(base[0]):
            over[0]['text'] += mark
        elif len(base) > 1 and all(is_arabic(c) for c in base):
            seated = _seat_in_ligature(over[0]['text'], over[0]['rect'],
                                       [(mark, ink_x if ink_x is not None else mx)])
            if seated:
                over[0]['text'] = seated
    lines = []
    for _y, glyphs in merged:
        glyphs = _drop_overprints(glyphs)
        rtl = any(is_arabic(c) for g in glyphs for c in g['text'])
        # A right-to-left glyph begins at its right edge, so that is the edge it
        # is read by: a narrow letter kerned into the left end of a wide ligature
        # sits further left than the ligature in reading, though its left edge is
        # not ("الإن نتريت" for "الإنترنيت", 2017 Higher p10, where the ن of "نيت"
        # starts 0.3 pt inside the تر before it).
        glyphs.sort(key=(lambda g: g['rect'].x1) if rtl else (lambda g: g['rect'].x0), reverse=rtl)
        parts = []
        prev = None
        for g in glyphs:
            if prev is not None:
                gap = (prev['rect'].x0 - g['rect'].x1) if rtl \
                    else (g['rect'].x0 - prev['rect'].x1)
                if gap > COLUMN_GAP_PT:
                    parts.append('  ')
                elif gap > max(0.4 * prev['space'], 0.6):
                    parts.append(' ')
            parts.append(g['text'])
            prev = g
        text = ''.join(parts)
        if rtl:
            text = _unreverse_islands(text)
        text = _normalise(text)
        if not text:
            continue
        x0 = min(g['rect'].x0 for g in glyphs)
        x1 = max(g['rect'].x1 for g in glyphs)
        y0 = min(g['rect'].y0 for g in glyphs)
        y1 = max(g['rect'].y1 for g in glyphs)
        lines.append({'text': text, 'bbox': (x0, y0, x1, y1), 'rtl': rtl,
                      'size': max(g['size'] for g in glyphs)})
    return lines


def _seat_in_ligature(text, rect, marks):
    """A ligature's marks, each on the letter of the ligature it stands at.

    One glyph can hold two letters and each can carry a vowel: 2019 Higher's scheme (p13) sets
    "هِيَ" as the single glyph U+FC54 with a kasra painted at the ه and a fatha at the ي. Written
    after the whole glyph, both vowels land on the ي ("هيَِ"), and every "وبيّن السبب" of the
    papers read "وبينّ", its shadda on the ن of the ين glyph: not what the page prints. The
    letters of a ligature share its width in reading order from the right, so a mark is written
    after the letter whose share the middle of its INK stands in (its origin is the ink's left
    edge: of 516 such marks in 2017-2026, 40 fall in the neighbour's share by origin, and each
    of the sixteen looked at, "للتعلّم", "إنّها", "جَميعهم", "إلَى", is on the letter the ink
    says). Only where every mark is a short vowel, tanween, shadda or sukun whose ink is known,
    and the glyph is letters alone; anything else keeps the order the run painted. `marks` is
    [(mark, x of the middle of its ink or None)]. Returns the text, or None to leave it as it is.
    """
    if not SEAT_IN_LIGATURES or not marks:
        return None
    letters = unicodedata.normalize('NFKC', text)
    if len(letters) < 2 or not all(is_arabic(c) and unicodedata.category(c) == 'Lo' for c in letters):
        return None
    if not all(at is not None and all('\u064b' <= c <= '\u0652' for c in m) for m, at in marks):
        return None
    share = rect.width / len(letters)
    if share <= 0:
        return None
    seats = [''] * len(letters)
    for m, at in marks:
        i = int((rect.x1 - at) / share)
        seats[min(max(i, 0), len(letters) - 1)] += m
    return ''.join(c + seats[i] for i, c in enumerate(letters))


def _on_letter(text, marks):
    """Marks read from space-tagged glyphs, kept only where the glyph holds a letter."""
    return marks if any(is_arabic(c) and unicodedata.category(c) != 'Mn' for c in text) else ''


def _drop_overprints(glyphs):
    """One glyph where the page paints the same glyph twice in one place.

    Some older papers were edited in a way that left a second copy of part of
    a line painted exactly over the first: 2015 Higher page 5 draws the thaa
    of its own part head twice, at x=321.5 and x=321.6, under two different
    content streams, and read as two letters the head became "الثثاني" — not
    a word, and not a part head any reader could find, so the whole of Parts
    2 to 4 was filed under Question 6. Two copies of one character within half
    a point of each other are one printed letter; real text never sets the
    same letter twice on the same spot.
    """
    out = []
    for g in glyphs:
        if any(h['text'] == g['text']
               and abs(h['rect'].x0 - g['rect'].x0) < 0.5
               and abs(h['rect'].x1 - g['rect'].x1) < 0.5
               and abs(h['base'] - g['base']) < 0.5 for h in out):
            continue
        out.append(g)
    return out


def page_text(page):
    return '\n'.join(l['text'] for l in page_lines(page))


def doc_text(path):
    doc = pymupdf.open(path)
    try:
        return [page_text(p) for p in doc]
    finally:
        doc.close()


# ------------------------------------------------------------------ audit ----

def alien_runs(text):
    """Words damaged by a glyph whose ToUnicode entry is not Arabic.

    Returns (word, alien characters) for every whitespace-delimited word that
    mixes Arabic with a codepoint that is neither Arabic nor ASCII. These are
    ligature glyphs Word mis-tagged; the letters around them are sound, so the
    word is reported whole and never patched.
    """
    bad = []
    for word in text.split():
        if not any(is_arabic(c) for c in word):
            continue
        aliens = [c for c in word
                  if not is_arabic(c) and not c.isascii() and not c.isspace()
                  and unicodedata.category(c) not in ('Zs',)
                  and c not in '–—‘’“”•… ']
        if aliens:
            bad.append((word, aliens))
    return bad


def audit(paths):
    total_ar = total_alien = total_words = total_badwords = 0
    rows = []
    for path in paths:
        doc = pymupdf.open(path)
        ar = alien = words = badwords = 0
        seen = collections.Counter()
        for page in doc:
            text = page_text(page)
            for word in text.split():
                if not any(is_arabic(c) for c in word):
                    continue
                words += 1
            for w, a in alien_runs(text):
                badwords += 1
                for c in a:
                    seen[c] += 1
                    alien += 1
            ar += sum(1 for c in text if is_arabic(c))
        doc.close()
        rows.append((path, ar, alien, words, badwords, len(seen)))
        total_ar += ar; total_alien += alien
        total_words += words; total_badwords += badwords
    w = max(len(os.path.basename(r[0])) for r in rows)
    print(f'{"file":<{w}}  {"ar chars":>8} {"alien":>6} {"words":>6} '
          f'{"bad words":>9} {"rate":>7} {"distinct":>8}')
    for path, ar, alien, words, bad, distinct in rows:
        rate = 100.0 * bad / max(1, words)
        print(f'{os.path.basename(path):<{w}}  {ar:>8} {alien:>6} {words:>6} '
              f'{bad:>9} {rate:>6.1f}% {distinct:>8}')
    print(f'\n{total_badwords} of {total_words} Arabic words carry a glyph with no '
          f'Arabic ToUnicode entry ({100.0*total_badwords/max(1,total_words):.1f}%)')
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('path')
    ap.add_argument('page', nargs='?', type=int)
    ap.add_argument('--audit', action='store_true',
                    help='report the alien-glyph rate for every PDF under PATH')
    args = ap.parse_args()
    if args.audit:
        paths = sorted(glob.glob(os.path.join(args.path, '**', '*.pdf'),
                                 recursive=True))
        return audit(paths)
    doc = pymupdf.open(args.path)
    pages = [args.page - 1] if args.page else range(doc.page_count)
    for pno in pages:
        print(f'===== page {pno + 1}')
        print(page_text(doc[pno]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
