"""Lift the printed i/j sentence of each Applied Mathematics paper into the stems that carry the app's own wording.

    python3 scripts/markbank/authoring/lift_applied_maths_ij_20261129.py                 # print what it lifts
    python3 scripts/markbank/authoring/lift_applied_maths_ij_20261129.py --render DIR    # and save each printed sentence as a PNG
    python3 scripts/markbank/authoring/lift_applied_maths_ij_20261129.py --write         # and apply it

The fault (PR #435, item 2; Alex approved the fix on 29 Nov 2026): Applied Mathematics papers print a sentence saying
what i and j mean, and the cards carried it in three wordings the app made up. Each card's line is replaced with the
sentence its OWN paper prints, read here from that paper's PDF. Nothing is typed.

Reading. The paper is the reviewed one: the file in paper-trail-corpus/ whose SHA-256 is the review's paperSha256.
The sentence is found by position (the line holding "perpendicular vectors" and the lines below it down to the one
ending "question."), read character by character from the text layer (rawdict, the reader the #435 lift uses), in
reading order. Three things in the text layer are not what is printed, and each is repaired from evidence, never by
hand:
  - ligature and symbol-font glyphs go through the pipeline's own table, derive_glyphs.LIGATURE (Calibri's "ti"
    ligature on 2024 Higher, the Symbol font's arrow on 2010, 2011, 2014 and 2015 Ordinary);
  - glyphs the text layer names wrongly (2017 and 2018 Ordinary give Oriya and Cyrillic letters for i, j and the
    arrow) are named by GLYPH ID, from the glyph trace, learned from the papers whose glyph trace names the same glyph
    id in the same font (derive_glyphs.py's method; the corpus must give one name only);
  - the arrow printed over i and j is a separate glyph (a small Symbol-font arrow drawn above the letter, 2010-2016;
    a combining arrow, 2017 on). It is attached to the letter it sits over, and written as the letter followed by
    U+20D7 COMBINING RIGHT ARROW ABOVE.
Arrows: the bank writes a vector's arrow as the plain letter followed by U+20D7 ("i⃗", "j⃗"): 337 times each for i and
j in reviewed.json, including the question text of these same cards ("in terms of i⃗ and j⃗") and the 53 2023 Higher
deferred cards that already carry this sentence as printed. The equation editor sets a letter under an accent as
MATHEMATICAL ITALIC SMALL DOTLESS I/J (U+1D6A4/5); that is the typesetting of an i or j carrying an arrow, so the
letter is written as i or j, as the bank writes it everywhere else. That is the one representation choice here.

--write applies it where Applied Mathematics cards are built:
  - the reviewed ledgers scripts/markbank/authoring/reviewed/applied-maths/<year>.json (task.stem), and
  - components/MarkBank/cards/applied-maths/reviewed.json (card.stem), patched in place and kept equal to the
    ledgers. build-applied-reviewed.mjs does not run on today's main (five 2024 Higher card-correction hashes are
    stale, and its Irish-version step counts the deferred cards with June's), so a rebuild is not the route;
  - the Irish-version records' canonicalReviewSha256 (translated/applied-maths/<year>.json), which pin each English
    ledger file's hash: moved to the new hash, after asserting the old pin matched the old file;
  - coverage-baseline.json: the Applied Mathematics contentHash only (reconcile.content_hash);
  - reviews/applied-maths-ij-20261129.json: one entry per changed card (sentence before and after, paper file and
    page, whether a glyph was repaired and how) for the coordinator's independent reader.
(Proof that the ledgers and reviewed.json still agree: on 29 Nov 2026 build-applied-reviewed.mjs with only its two
stale checks reported instead of stopping, the deferred cards moved last as its --deferred run leaves them, then
am_steps.py --write, reproduced main's reviewed.json byte for byte before this change and the patched one after it.)
A stem is changed only where it ends with one of the app's three wordings AND its own paper prints the sentence.
A stem whose paper prints no such sentence is left as it is and listed. Every id, conceptId, topicId, mark and
every other word stays exactly as it is.
"""
import collections
import glob
import hashlib
import json
import os
import re
import sys
import unicodedata

import fitz

AUTH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(AUTH)))
CORPUS = os.path.join(ROOT, 'paper-trail-corpus')
LEDGERS = os.path.join(AUTH, 'reviewed', 'applied-maths')
TRANSLATED = os.path.join(AUTH, 'translated', 'applied-maths')
DECK = os.path.join(ROOT, 'components', 'MarkBank', 'cards', 'applied-maths', 'reviewed.json')
BASELINE = os.path.join(ROOT, 'scripts', 'markbank', 'coverage-baseline.json')
REVIEW = os.path.join(AUTH, 'reviews', 'applied-maths-ij-20261129.json')
sys.path.insert(0, AUTH)
from derive_glyphs import LIGATURE  # noqa: E402

ARROW = '⃗'
# The app's own wordings, as they stand in today's stems (PR #435 section 2). These are what is REMOVED; the text put
# in their place is always read from the paper.
APP_WORDINGS = (
    'i⃗ and j⃗ are perpendicular unit vectors: horizontal and vertical, or east and north, as appropriate.',
    'i⃗ and j⃗ are perpendicular unit vectors in the horizontal and vertical directions, or east and north, as appropriate.',
    'i and j denote perpendicular unit vectors in the horizontal and vertical directions, or east and north, as appropriate.',
)
# Anything else in a stem that talks about i and j as unit vectors would be a fourth wording: stop rather than skip.
IJ_LINE = re.compile(r'(?:unit (?:perpendicular )?vectors|perpendicular unit vectors)', re.I)
IJ_ASK = re.compile(r'in terms of (?:the unit vectors )?[iı]⃗? and [jȷ]⃗?', re.I)
IJ_VECTOR = re.compile(r'[ijıȷ]⃗')  # 2026 cards write the dotless Latin letters


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def dumps(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + '\n'


def load_roundtrip(path):
    raw = open(path, encoding='utf-8').read()
    data = json.loads(raw)
    assert dumps(data) == raw, f'{path} is not a byte-identical JSON round trip'
    return data


def base_font(name):
    return name.split('+', 1)[-1]


def sittings():
    """Every reviewed Applied Mathematics paper: (year, level, sitting, ledger file, the corpus PDF it was reviewed on)."""
    out = []
    for path in sorted(glob.glob(os.path.join(LEDGERS, '*.json'))):
        review = json.load(open(path, encoding='utf-8'))
        deferred = review.get('sitting') == 'deferred'
        folder = os.path.join(CORPUS, 'deferredexams' if deferred else 'exampapers', str(review['year']))
        for paper in review['papers']:
            hits = [p for p in glob.glob(os.path.join(folder, 'LC020*.pdf')) if sha(p) == paper['paperSha256']]
            assert len(hits) == 1, f"{review['year']} {paper['level']}: {len(hits)} corpus files carry the reviewed paper's hash"
            out.append({'year': review['year'], 'level': paper['level'], 'deferred': deferred,
                        'ledger': os.path.basename(path), 'pdf': hits[0]})
    return out


def sane(c):
    """A character the text layer names believably: not a replacement mark, not private use, not in the range Word's
    subset fonts mangle into (derive_glyphs.mangled: U+0100-U+1FFF outside Greek)."""
    u = ord(c)
    return c != '�' and not (0xE000 <= u < 0xF900) and (0x0370 <= u < 0x0400 or not 0x0100 < u < 0x2000)


def glyph_trace(pg):
    return [{'c': chr(u) if u >= 0 else '�', 'gid': gid, 'font': base_font(span['font']), 'box': fitz.Rect(bbox)}
            for span in pg.get_texttrace() for u, gid, _origin, bbox in span['chars']]


def trace(pg):
    """Every character on the page as the text layer names it (rawdict, the reader the #435 lift uses), with the
    glyph id of the glyph drawn at the same place (from the glyph trace), for the repair below."""
    drawn = glyph_trace(pg)
    chars = []
    for block in pg.get_text('rawdict')['blocks']:
        for line in block.get('lines', []):
            for span in line['spans']:
                for ch in span['chars']:
                    box = fitz.Rect(ch['bbox'])
                    # The glyph drawn here: the nearest by both edges (on 2017 Ordinary the arrow over i starts
                    # 0.2 pt right of the i, so "starts within half a point" alone matches both).
                    near = [g for g in drawn if min(g['box'].y1, box.y1) - max(g['box'].y0, box.y0) > 0]
                    near.sort(key=lambda g: abs(g['box'].x0 - box.x0) + abs(g['box'].x1 - box.x1))
                    at = near[:1] if near and abs(near[0]['box'].x0 - box.x0) + abs(near[0]['box'].x1 - box.x1) < 0.5 else []
                    chars.append({'c': ch['c'], 'font': base_font(span['font']), 'size': span['size'], 'box': box,
                                  'glyphs': [(g['font'], g['gid']) for g in at]})
    return chars


def learn_glyphs(papers):
    """(font, glyph id) -> character, from every page of every paper where the glyph trace names the glyph sanely."""
    seen = collections.defaultdict(collections.Counter)
    for s in papers:
        for pg in fitz.open(s['pdf']):
            for g in glyph_trace(pg):
                if sane(g['c']):
                    seen[(g['font'], g['gid'])][g['c']] += 1
    return seen


def repair(ch, glyphs):
    """The pipeline's ligature and symbol-font table first (derive_glyphs.LIGATURE: Calibri's "ti", the Symbol arrow);
    a character still mangled is named by the glyph drawn there, where the corpus gives that glyph one name only.
    (A font name does not identify a glyph table on its own: in the 2024 Higher paper two Calibri subsets draw
    glyph 415, one as "t" and one as the "ti" ligature, which is why glyph ids are the last resort here.)"""
    c = ch['c']
    if c in LIGATURE:
        return LIGATURE[c]
    if sane(c):
        return c
    names = {name for key in ch['glyphs'] for name in glyphs.get(key, {})}
    # Left as it is when the corpus has no single name for it; read_sentence refuses one inside the sentence.
    return next(iter(names)) if len(names) == 1 else c


def letter(c):
    """An i or j that carries the arrow, written the way the bank writes it (see the module note)."""
    if c in 'ij':
        return c
    name = unicodedata.name(c, '')
    assert name in ('MATHEMATICAL ITALIC SMALL DOTLESS I', 'MATHEMATICAL ITALIC SMALL DOTLESS J'), f'arrow over {c!r} ({name})'
    return 'i' if name.endswith(' I') else 'j'


def read_sentence(pg, glyphs):
    """The printed i/j sentence on this page, or None. Returns (sentence, box, repairs): `repairs` says, in words,
    every place the text was not taken as the text layer gives it (for the independent reader's sample)."""
    chars = []
    for ch in trace(pg):
        c = repair(ch, glyphs)
        chars.append(dict(ch, c=c, raw=ch['c']))
    arrows = [ch for ch in chars if ch['c'] in ('→', ARROW)]
    body = [ch for ch in chars if ch['c'] not in ('→', ARROW)]
    # Lines by vertical position; the small arrows above i and j are not lines of their own.
    lines = []
    for ch in sorted(body, key=lambda ch: ((ch['box'].y0 + ch['box'].y1) / 2, ch['box'].x0)):
        mid = (ch['box'].y0 + ch['box'].y1) / 2
        for line in lines:
            if abs(line['mid'] - mid) < 3:
                line['chars'].append(ch)
                break
        else:
            lines.append({'mid': mid, 'chars': [ch]})
    lines.sort(key=lambda line: line['mid'])
    for line in lines:
        line['chars'].sort(key=lambda ch: ch['box'].x0)
        line['text'] = ''.join(ch['c'] for ch in line['chars'])
    lines = [line for line in lines if line['text'].strip()]  # a run of spaces is not a printed line
    anchors = [i for i, line in enumerate(lines) if 'perpendicular' in line['text'] and 'vectors' in line['text']]
    if not anchors:
        return None
    assert len(anchors) == 1, f'{len(anchors)} lines hold the sentence'
    first = anchors[0]
    # The sentence is its own paragraph: it starts its line, and the line before ends a sentence.
    assert lines[first - 1]['text'].rstrip().endswith('.'), lines[first - 1]['text']
    picked = [lines[first]]
    while not picked[-1]['text'].rstrip().endswith('question.'):
        nxt = lines[lines.index(picked[-1]) + 1]
        assert nxt['mid'] - picked[-1]['mid'] < 25, 'the sentence runs past a paragraph gap'
        # (2010-2016 set the first letter a little right of the margin, under its arrow: 3.3 pt on the 2010 paper)
        assert abs(nxt['chars'][0]['box'].x0 - picked[0]['chars'][0]['box'].x0) < 5, 'a following line is not left-aligned with the first'
        picked.append(nxt)
    members = [ch for line in picked for ch in line['chars']]
    # Each arrow goes on the letter it sits over: its box touches the letter's box from above (a small Symbol arrow
    # drawn over the letter, 2010-2016) or shares it (a combining arrow, 2017 on), and of those letters the one it
    # overlaps most across. (On 2017 Ordinary the arrow over i also spans the "e" of the next line, below it.)
    marks = collections.Counter()
    attached = []
    box = fitz.Rect(members[0]['box'])
    for arrow in arrows:
        a = arrow['box']
        best, overlap = None, 0.0
        for ch in members:
            b = ch['box']
            o = min(a.x1, b.x1) - max(a.x0, b.x0)
            # 2010-2016: the arrow's box ends where the letter's begins (0.03 pt apart); the line below is 3.4 pt away.
            touches = min(a.y1, b.y1) - max(a.y0, b.y0) > -1.5 and (a.y0 + a.y1) / 2 <= (b.y0 + b.y1) / 2 + 0.5
            if ch['c'].isalpha() and touches and o > overlap:
                best, overlap = ch, o
        if best is None:
            continue  # an arrow elsewhere on the page
        assert overlap >= 0.5 * min(a.width, best['box'].width), f'arrow at {a} only grazes {best["c"]!r}'
        marks[id(best)] += 1
        box |= a
        attached.append((arrow, best))
    text = []
    for line in picked:
        prev = None
        for ch in line['chars']:
            if prev is not None and ch['box'].x0 - prev['box'].x1 > 0.2 * ch['size'] and not (prev['c'].isspace() or ch['c'].isspace()):
                text.append(' ')  # a gap the text layer leaves without a space character
            if marks[id(ch)]:
                assert marks[id(ch)] == 1, f'{marks[id(ch)]} arrows over one letter'
                text.append(letter(ch['c']) + ARROW)
            else:
                assert not any(unicodedata.name(c, '').startswith('MATHEMATICAL') for c in ch['c']), f'unarrowed math letter {ch["c"]!r}'
                text.append(ch['c'])
            box |= ch['box']
            prev = ch
        text.append(' ')
    assert sum(marks.values()) == 2, f'{sum(marks.values())} arrows in the sentence'
    sentence = re.sub(r'\s+', ' ', ''.join(text).replace('\xa0', ' ')).strip()
    assert all(sane(c) or c == ARROW for c in sentence), f'an unnamed or mangled glyph in {sentence!r}'
    # What was not taken as the text layer gives it. Glyph repairs (the reader samples every card that has one):
    # a character named from derive_glyphs.LIGATURE, a character named by glyph id, an arrow the text layer gives as
    # its own character (not the combining arrow on the letter) and that is written onto the letter it is drawn over.
    # Not a repair, listed for the record: the equation editor's dotless italic letters written as i and j.
    repairs = collections.Counter()
    for ch in members + [arrow for arrow, _ in attached]:
        if ch['raw'] in LIGATURE:
            repairs[f"glyph repaired: {ch['raw']!r} (U+{ord(ch['raw']):04X}) read as {ch['c']!r} by derive_glyphs.LIGATURE"] += 1
        elif not sane(ch['raw']) and ch['raw'] != ch['c']:
            repairs[f"glyph repaired: {ch['raw']!r} (U+{ord(ch['raw']):04X}, {ch['font']} glyph "
                    f"#{ch['glyphs'][0][1]}) named {ch['c']!r} (U+{ord(ch['c']):04X}) by its glyph id"] += 1
    for arrow, target in attached:
        if arrow['c'] != ARROW:
            repairs[f"glyph repaired: the arrow is its own character {arrow['c']!r} drawn above {target['c']!r}, "
                    "written onto the letter as U+20D7"] += 1
        if target['c'] not in 'ij':
            repairs[f"letter form (not a repair): {target['c']!r} (U+{ord(target['c']):04X}) written as "
                    f"{letter(target['c'])!r}"] += 1
    return sentence, box, [f'{text} (x{n})' if n > 1 else text for text, n in sorted(repairs.items())]


def lift():
    papers = sittings()
    glyphs = learn_glyphs(papers)
    lifted = []
    for s in papers:
        doc = fitz.open(s['pdf'])
        found = []
        for n, pg in enumerate(doc, 1):
            try:
                got = read_sentence(pg, glyphs)
            except AssertionError as fault:
                raise AssertionError(f"{os.path.relpath(s['pdf'], CORPUS)} page {n}: {fault}") from fault
            if got:
                found.append((n, *got))
        assert len(found) <= 1, f"{s['year']} {s['level']}: the sentence is printed on {len(found)} pages"
        s = dict(s, page=found[0][0] if found else None, sentence=found[0][1] if found else None,
                 box=[round(v, 1) for v in found[0][2]] if found else None, repairs=found[0][3] if found else [])
        s['glyphRepaired'] = any(r.startswith('glyph repaired') for r in s['repairs'])
        # What the papers print, as checked page by page on 29 Nov 2026: a paper that breaks this pattern stops the lift.
        if s['year'] >= 2023:
            assert s['page'] == 2 and s['sentence'].startswith('Unless otherwise indicated, i⃗ and j⃗ are unit perpendicular vectors'), s
        elif s['level'] == 'ordinary':
            assert s['page'] == 1 and s['sentence'].startswith('i⃗ and j⃗ are unit perpendicular vectors'), s
        else:
            assert s['page'] is None, s
        if s['sentence']:
            assert s['sentence'].endswith(', as appropriate to the question.'), s
        lifted.append(s)
    # One sentence per group of papers: the same words, read independently from each PDF.
    for group in ({x['sentence'] for x in lifted if x['sentence'] and x['year'] < 2023},
                  {x['sentence'] for x in lifted if x['sentence'] and x['year'] >= 2023}):
        assert len(group) == 1, group
    return lifted


def render(lifted, folder):
    os.makedirs(folder, exist_ok=True)
    for s in lifted:
        if not s['sentence']:
            continue
        pg = fitz.open(s['pdf'])[s['page'] - 1]
        clip = fitz.Rect(s['box']) + (-6, -6, 6, 6)
        name = f"{s['year']}-{'hl' if s['level'] == 'higher' else 'ol'}{'-deferred' if s['deferred'] else ''}-p{s['page']}.png"
        pg.get_pixmap(matrix=fitz.Matrix(4, 4), clip=clip).save(os.path.join(folder, name))


def apply(lifted, write):
    by_paper = {(s['year'], s['level'], s['deferred']): s for s in lifted}
    deck = load_roundtrip(DECK)
    cards = {card['id']: card for card in deck}
    changed, already, unprinted, missing_line = [], [], [], collections.defaultdict(list)
    new_ledgers = {}
    for path in sorted(glob.glob(os.path.join(LEDGERS, '*.json'))):
        review = load_roundtrip(path)
        deferred = review.get('sitting') == 'deferred'
        touched = False
        for paper in review['papers']:
            s = by_paper[(review['year'], paper['level'], deferred)]
            prefix = f"{review['year']}-{'hl' if paper['level'] == 'higher' else 'ol'}{'-deferred' if deferred else ''}"
            for task in paper['tasks']:
                cid = f"am-{prefix}-{task['idSuffix']}"
                card = cards[cid]
                stem = task.get('stem') or ''
                assert (card.get('stem') or '') == stem, f'{cid}: the deck and its ledger disagree before the change'
                old = [w for w in APP_WORDINGS if w in stem]
                if s['sentence'] and stem.endswith(s['sentence']):
                    assert not old
                    already.append(cid)
                    continue
                if not old:
                    assert not IJ_LINE.search(stem), f'{cid}: an unknown i/j wording in {stem!r}'
                    if IJ_ASK.search(task['questionText']) or IJ_ASK.search(stem) or IJ_VECTOR.search(task['questionText'] + stem):
                        missing_line[(review['year'], paper['level'], deferred, bool(s['sentence']))].append(cid)
                    continue
                assert len(old) == 1 and stem.endswith(' ' + old[0]) and stem.count(old[0]) == 1, f'{cid}: {stem!r}'
                if not s['sentence']:
                    unprinted.append((cid, old[0], s))
                    continue
                new = stem[:-len(old[0])] + s['sentence']
                changed.append({'id': cid, 'year': review['year'], 'level': paper['level'],
                                'sitting': 'deferred' if deferred else 'june',
                                'sentenceBefore': old[0], 'sentenceAfter': s['sentence'],
                                'paperFile': os.path.relpath(s['pdf'], CORPUS), 'pdfPage': s['page'],
                                'glyphRepaired': s['glyphRepaired'], 'repairs': s['repairs'],
                                'stemStart': stem[:-len(old[0])]})
                task['stem'] = new
                card['stem'] = new
                touched = True
        if touched:
            new_ledgers[path] = review
    report = {'changed': changed, 'already': already, 'unprinted': unprinted, 'missingLine': missing_line}
    if not write:
        return report
    # Already applied: write nothing (the review file keeps the list of the cards this lift changed).
    assert changed, 'nothing left to change: every stem already carries its paper\'s sentence; nothing written'
    old_hashes = {}
    for path, review in new_ledgers.items():
        old_hashes[os.path.basename(path)] = (sha(path), None)
        open(path, 'w', encoding='utf-8').write(dumps(review))
        old_hashes[os.path.basename(path)] = (old_hashes[os.path.basename(path)][0], sha(path))
    open(DECK, 'w', encoding='utf-8').write(dumps(deck))
    # Every card equals its ledger after the change, as before it.
    for path in sorted(glob.glob(os.path.join(LEDGERS, '*.json'))):
        review = json.load(open(path, encoding='utf-8'))
        deferred = review.get('sitting') == 'deferred'
        for paper in review['papers']:
            prefix = f"{review['year']}-{'hl' if paper['level'] == 'higher' else 'ol'}{'-deferred' if deferred else ''}"
            for task in paper['tasks']:
                assert (cards[f"am-{prefix}-{task['idSuffix']}"].get('stem') or '') == (task.get('stem') or '')
    for name, (before, after) in old_hashes.items():
        path = os.path.join(TRANSLATED, name)
        if not os.path.exists(path):
            continue
        record = load_roundtrip(path)
        for paper in record['papers']:
            assert paper['canonicalReviewSha256'] == before, f'{name}: the Irish-version pin was already stale'
            paper['canonicalReviewSha256'] = after
        open(path, 'w', encoding='utf-8').write(dumps(record))
    import reconcile  # noqa: E402  (after the deck is written: content_hash reads the deck files)
    raw = open(BASELINE, encoding='utf-8').read()
    baseline = json.loads(raw)
    old_hash = baseline['applied-maths']['contentHash']
    new_hash = reconcile.content_hash('applied-maths')
    needle = f'"contentHash": "{old_hash}"'
    assert raw.count(needle) == 1, f'{raw.count(needle)} entries carry {old_hash}'
    open(BASELINE, 'w', encoding='utf-8').write(raw.replace(needle, f'"contentHash": "{new_hash}"'))
    report['contentHash'] = (old_hash, new_hash)
    report['ledgerHashes'] = old_hashes
    # For the coordinator's independent reader: one entry per changed card, and each paper's printed sentence with
    # where it is on the page (PDF page, box in PDF points from the top left) and what the lift repaired there.
    os.makedirs(os.path.dirname(REVIEW), exist_ok=True)
    open(REVIEW, 'w', encoding='utf-8').write(json.dumps({
        'note': ('Applied Mathematics i/j sentence, 29 Nov 2026 (approved by Alex; PR #435 item 2). Each changed card '
                 'had one of the app\'s three wordings at the end of its stem (sentenceBefore); it now ends with the '
                 'sentence its own paper prints (sentenceAfter), lifted from paperFile (under paper-trail-corpus/) '
                 'page pdfPage by scripts/markbank/authoring/lift_applied_maths_ij_20261129.py. Nothing else in any '
                 'card changed (each stem is stemStart, unchanged, followed by the sentence). glyphRepaired is true where the lift did '
                 'not take a character as the text layer gives it (repairs says what it did); the dotless italic '
                 'letters written as i and j are listed in repairs but are not a repair. Written by --write.'),
        'counts': {'changed': len(changed), 'glyphRepaired': sum(c['glyphRepaired'] for c in changed),
                   'alreadyPrinted': len(already)},
        'papers': [{'year': x['year'], 'level': x['level'], 'sitting': 'deferred' if x['deferred'] else 'june',
                    'paperFile': os.path.relpath(x['pdf'], CORPUS), 'pdfPage': x['page'], 'box': x['box'],
                    'printedSentence': x['sentence'], 'glyphRepaired': x['glyphRepaired'], 'repairs': x['repairs']}
                   for x in lifted],
        'cards': changed,
    }, indent=1, ensure_ascii=False) + '\n')
    return report


def main():
    write = '--write' in sys.argv
    lifted = lift()
    for s in lifted:
        tag = f"{s['year']} {s['level']}{' deferred' if s['deferred'] else ''}"
        print(f"{tag:22} {os.path.relpath(s['pdf'], CORPUS):42} page {s['page']}: {s['sentence']}")
        for r in s['repairs']:
            print(' ' * 26, r)
    if '--render' in sys.argv:
        render(lifted, sys.argv[sys.argv.index('--render') + 1])
    report = apply(lifted, write)
    by = collections.Counter((c['year'], c['level'], c['sitting'] == 'deferred') for c in report['changed'])
    print(f"\nchanged {len(report['changed'])} stems:")
    for key in sorted(by):
        print('  ', key[0], key[1], 'deferred' if key[2] else '', by[key])
    print(f"already the printed sentence: {len(report['already'])}")
    print(f"an app wording whose paper prints no sentence (left as it is): {len(report['unprinted'])}")
    for cid, old, s in report['unprinted']:
        print('  ', cid, '|', old, '|', os.path.relpath(s['pdf'], CORPUS))
    print('i/j questions with no line (left as they are):')
    for key in sorted(report['missingLine']):
        print('  ', key[0], key[1], 'deferred' if key[2] else '', 'paper prints the sentence' if key[3] else 'paper prints none', len(report['missingLine'][key]), ' '.join(report['missingLine'][key]))
    if write:
        print('contentHash', report['contentHash'])
        for name, hashes in report['ledgerHashes'].items():
            print('ledger', name, hashes[0][:12], '->', hashes[1][:12])
    json.dump({'lifted': [{k: v for k, v in s.items() if k != 'pdf'} | {'pdf': os.path.relpath(s['pdf'], CORPUS)} for s in lifted],
               'changed': report['changed']},
              open(os.environ.get('LIFT_REPORT', os.devnull), 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
