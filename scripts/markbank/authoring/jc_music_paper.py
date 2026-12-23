"""Junior Cycle Music: the paper reader for the Music lane.

One Common Level paper a sitting (SEC code 046, JC046CLP000EV), six questions,
all answered; the cover prints the total ("280 marks"). The paper prints no
marks on the parts: they come from the scheme. Most parts are answered from
recorded excerpts ("Excerpt 1, played three times."), which no card can carry
yet; the lane's LISTENING.md names those parts one by one.

The reader keys each printed ask as (n, letter, roman): (1, 'f', None) for a
lettered part with no romans and (1, 'd', 'i') for a roman under a letter. A
letter or question that has parts under it is not an ask of its own: its lines
are the introduction ("stem") of the parts beneath it.

Printed layout (2026, 595 x 842 pt pages): heads "Question N" bold at x 57
(some with a trailing space), part letters "(a)" bold at x 54-57, romans "(i)"
bold at x 84-90; a roman that starts a page sits at the letter margin (2026
Q3(e)(ii), x 57). Romans set further in are not asks but labels inside a
printed figure or table: the three motifs to put in order (2026 Q1(c), x 137)
and the three time signatures X, Y and Z (2026 Q3(f), x 119); their letter is
one ask. A table whose first row "has been completed for you as an example"
(2026 Q3(g)) prints that row's roman too: it is the example, not an ask.
Excerpt headings ("Excerpt 2, played twice.") introduce the letter after them.
The roughwork pages after the last question and the acknowledgements hold no
ask. Every line is folded: the SEC sets non-breaking spaces between words.
"""
import os
import re
import unicodedata
import sys

import fitz

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import glyph_ids as G  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SUBJECT = 'jc-music'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
HEAD = re.compile(r'^Question (\d{1,2})$')
LETTER = re.compile(r'^\(([a-h])\)\s*(.*)$')
ROMAN = re.compile(r'^\((i|ii|iii|iv|v|vi)\)\s*(.*)$')
EXCERPT = re.compile(r'^Excerpts? \d.*\b(played|heard)\b')
EXAMPLE = re.compile(r'completed for you as an example')
# A bullet over a part's material introduces it (2026 p18, before Q3(f): "• Listen to the excerpt while following
# the score below.").
INSTRUCTION = re.compile(r'^• (You have \w+ minutes to answer|Listen to the excerpt|Answer the questions on the next page)')
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
LEFT = 70             # heads and part letters sit at x 54-57
ROMAN_X = (74, 95)    # romans at x 84-90; 2023 p4 Q1(a) sets its two at x 75
ASK_MAX_X = 150       # ask text at x 83-90; staff notation, labels and answer boxes sit further in or are glyphs
FOOTER_Y = 750
# The answer boxes' "Roughwork" labels sit inside questions (2026 p11, p17): only these end the asks.
END = ('Acknowledgements', 'Copyright notice', 'Space for extra work', 'You have two minutes to complete')


def paper_path(year, level=LEVEL):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-{LEVEL_TOKEN[level]}-paper.pdf')


def scheme_path(year, level=LEVEL):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-{LEVEL_TOKEN[level]}.pdf')


def fileid(year, level=LEVEL):
    return 'JC046CLP000EV'


def fold(text):
    # 2026 sets a stray control character after some heads ("Question 2\x08"): it prints nothing.
    text = re.sub(r'[\x00-\x08\x0b-\x1f]', '', text)
    # 2022 p25 sets "B-ﬂat major" with the Unicode fl ligature: the letters it stands for (its compatibility form).
    text = re.sub('[\ufb00-\ufb06]', lambda m: unicodedata.normalize('NFKC', m.group()), text)
    return re.sub(r'[\s\u00a0]+', ' ', text.replace('Ɵ', 'ti')).strip()


def named_glyphs(doc, page, table):
    """(span font name, character code) -> the text of a glyph a simple font names only by its Calibri glyph id.

    2022 p25 sets "after" in a Type1 Calibri subset whose /Differences call code 3 "g332": Calibri's own glyph id
    332 (the "ft" ligature), which has no Unicode, so rawdict reports the code ("a\x03er") and the trace U+FFFD.
    The shared glyph table (glyph_ids.json, derived from sane sightings) reads that id. A (name, code) is kept only
    when the page's simple fonts of that name agree on it and the table knows the id; any other such glyph stays
    U+FFFD for the lift gates to refuse."""
    seen = {}
    for xref, _ext, typ, base, *_ in page.get_fonts(full=True):
        if typ not in ('Type1', 'TrueType'):
            continue
        enc = doc.xref_get_key(xref, 'Encoding')
        if enc[0] != 'xref':
            continue
        diffs = re.search(r'/Differences\s*\[([^\]]*)\]', doc.xref_object(int(enc[1].split()[0]), compressed=True))
        code = None
        for tok in re.findall(r'\d+|/[^\s/\[\]]+', diffs.group(1) if diffs else ''):
            if tok[0] != '/':
                code = int(tok)
                continue
            m = re.fullmatch(r'/g(\d+)', tok)
            if m:
                seen.setdefault((re.sub(r'^[A-Z]{6}\+', '', base), chr(code)), set()).add(f'{G.family(base)}|{m.group(1)}')
            code += 1
    return {k: table['gid'][next(iter(ids))] for k, ids in seen.items()
            if len(ids) == 1 and next(iter(ids)) in table['gid']}


def lines(year, level=LEVEL):
    """Every text line of the paper: (page, x, y, bold, text), in reading order."""
    out = []
    glyphs = None
    table = G.load_table()
    with fitz.open(paper_path(year, level)) as doc:
        for pno, page in enumerate(doc, start=1):
            named = named_glyphs(doc, page, table)
            # 2025 draws its Calibri with no Unicode at all: each such glyph is read by its id (jc_music_glyphs.py),
            # and an id the map does not name becomes U+FFFD, which every lift gate refuses. Other years: none.
            unnamed = G.page_unnamed(page)
            origin = G.page_glyphs(page) if unnamed else {}
            if unnamed and glyphs is None:
                import jc_music_glyphs
                glyphs = jc_music_glyphs.load()

            def char(ch, font):
                key = (round(ch['origin'][0], 2), round(ch['origin'][1], 2))
                hit = origin.get(key) if key in unnamed else None
                # A CID glyph with no Unicode reports its own id as the character; a simple font's reports its code,
                # which its /Differences may name by Calibri glyph id (named_glyphs).
                if hit and ord(ch['c'][0]) != hit[1] and (font, ch['c']) in named:
                    return named[(font, ch['c'])]
                if hit and hit[0] == 'Calibri':
                    return glyphs.get(hit[1], '\ufffd')
                return ch['c']

            for block in page.get_text('rawdict')['blocks']:
                for line in block.get('lines', []):
                    texts = [''.join(char(ch, s['font']) for ch in s['chars']) for s in line['spans']]
                    spans = [s for s, t in zip(line['spans'], texts) if t.strip()]
                    if not spans:
                        continue
                    x, y = line['bbox'][0], line['bbox'][1]
                    if y > FOOTER_Y:
                        continue
                    text = fold(''.join(texts))
                    bold = bool(spans[0]['flags'] & 16 or 'Bold' in spans[0]['font'])
                    out.append((pno, round(x), round(y), bold, text))
    out.sort(key=lambda t: (t[0], t[2], t[1]))
    return out


def cover_names(level=LEVEL):
    """Cambria glyph id -> text, read off every cover whose text layer names its glyphs; an id is kept only when
    every sighting agrees."""
    folder = os.path.dirname(paper_path(2000, level))
    seen = {}
    for name in sorted(os.listdir(folder)):
        if not name.endswith(f'-{LEVEL_TOKEN[level]}-paper.pdf'):
            continue
        with fitz.open(os.path.join(folder, name)) as doc:
            for sp in doc[0].get_texttrace():
                if G.family(sp.get('font', '')) != 'Cambria':
                    continue
                for c in sp['chars']:
                    if c[1] >= 0 and 0 <= c[0] < 0xFFFD:
                        seen.setdefault(c[1], set()).add(chr(c[0]))
    return {gid: next(iter(texts)) for gid, texts in seen.items() if len(texts) == 1}


def cover_total(year, level=LEVEL):
    with fitz.open(paper_path(year, level)) as doc:
        m = COVER_TOTAL.search(fold(doc[0].get_text()))
        if not m:
            # 2022's cover draws its Cambria with no Unicode (the trace reads U+FFFD, rawdict "ʹͺͲ"); its glyph ids
            # are the ones the 2023-2026 covers draw "280 marks" with, so each is read by its id, learnt from them.
            names = cover_names(level)
            text = ' '.join(''.join(names.get(c[1], '\ufffd') if c[0] == 0xFFFD else chr(c[0]) for c in sp['chars'])
                            for sp in doc[0].get_texttrace())
            m = COVER_TOTAL.search(fold(text))
    return int(m.group(1)) if m else None


def is_ask(x, text):
    """A line of an ask or introduction: words at the ask margin, not notation glyphs, labels or page notes."""
    if x > ASK_MAX_X or text.startswith('This question continues'):
        return False
    return len(re.findall(r'[A-Za-z]{2,}', text)) >= 3


def summary(year, level=LEVEL):
    """{'questions': [{'n', 'page'}], 'leaves': [{'q', 'label', 'roman', 'page', 'text', 'stem'}], 'total'}."""
    nodes, order = {}, []
    q = letter = roman = None
    questions, pending = [], []
    last = None          # (page, y, key) of the part marker read last
    example = set()       # letters whose first roman is a printed example

    def node(key, pno, y=None):
        if key not in nodes:
            nodes[key] = {'page': pno, 'y': y, 'text': []}
            order.append(key)
        return nodes[key]

    printed = lines(year, level)

    def boxed(pno, x, y):
        # A roman set further in, inside a printed box, is an ask when words are printed on its line (2024 p7 Q2(a):
        # "(i)" at x 113 beside "Andante", "(ii)" at x 334 in the next box on that line, "(iii)" beside "(the dot above
        # the note)"). A label inside a score or figure has nothing on its line (2026 Q1(c) x 137, Q3(f) x 119).
        return x > ROMAN_X[1] and any(p == pno and abs(yy - y) <= 3 and xx != x and not ROMAN.match(t)
                                      and re.search(r'[A-Za-z]{2,}', t) for p, xx, yy, _, t in printed)

    for pno, x, y, bold, text in printed:
        if q is not None and text.startswith(END):
            break
        if bold and x < LEFT and HEAD.match(text):
            n = int(HEAD.match(text).group(1))
            if n != (q or 0) + 1:
                raise AssertionError(f'{SUBJECT} {year}: Question {n} follows Question {q}')
            q, letter, roman, pending = n, None, None, []
            questions.append({'n': n, 'page': pno})
            node((q, None, None), pno)
            continue
        if q is None:
            continue
        if bold and EXCERPT.match(text) and x < ASK_MAX_X:
            if last and last[:2] == (pno, y):
                nodes[last[2]]['text'].append(text)   # set on its roman's own line (2026 Q4(a), x 114)
            else:
                pending.append(text)   # introduces the letter (or roman) printed after it
            continue
        # A part letter printed on one line with its ask (2024 p5 "(c) Select the correct statement ...") opens its
        # part, even right after an excerpt heading: it is never the heading's own line.
        marker = bold and x < LEFT and LETTER.match(text)
        if INSTRUCTION.match(text) or pending and is_ask(x, text) and not marker:
            pending.append(text)       # "• You have eight minutes to answer (c)." and an excerpt's own lines
            continue
        m = LETTER.match(text)
        if bold and x < LEFT and m:
            if m.group(1) != letter:
                letter, roman = m.group(1), None
                node((q, letter, None), pno)['text'].extend(pending)
                pending = []
                last = (pno, y, (q, letter, None))
            rest = m.group(2)
            if rest:
                if EXCERPT.match(rest):
                    nodes[(q, letter, None)]['text'].append(rest)
                else:
                    nodes[(q, letter, roman)]['text'].append(rest)
            continue
        m = ROMAN.match(text)
        if bold and m and (ROMAN_X[0] <= x <= ROMAN_X[1] or x < LEFT or boxed(pno, x, y)):
            if letter and (q, letter) in example and not any(k[:2] == (q, letter) and k[2] for k in order) \
                    and m.group(1) == 'i' and (q, letter, 'example') not in nodes:
                nodes[(q, letter, 'example')] = {'page': pno, 'text': []}   # the completed example row
                roman = 'example'
                continue
            roman = m.group(1)
            node((q, letter, roman), pno, y)['text'].extend(pending)
            pending = []
            last = (pno, y, (q, letter, roman))
            if m.group(2):
                nodes[(q, letter, roman)]['text'].append(m.group(2))
            continue
        if is_ask(x, text):
            if roman == 'example':
                continue
            nodes[(q, letter, roman)]['text'].append(text)
            if letter and roman is None and EXAMPLE.search(text):
                example.add((q, letter))
    leaves = []
    for key in order:
        q, letter, roman = key
        if roman is None and any(k[0] == q and ((k[1] or k[2]) if letter is None else k[1] == letter and k[2]) for k in order):
            continue          # a question or letter with parts under it: an introduction, not an ask
        stem = nodes[(q, None, None)]['text'] if letter else []
        if roman:
            stem = stem + nodes[(q, letter, None)]['text']
        text = nodes[key]['text']
        if roman and not text:
            # A roman that labels a row of a printed table, its words set in the table's own column (2026 Q3(g)
            # "(ii)" at x 90 with "A tempo marking." at x 380 on the same line): the row's words are its text. A row
            # that prints only notation (2026 Q1(d)) stays empty.
            text = [t for p, x, y, _, t in printed if p == nodes[key]['page'] and abs(y - nodes[key]['y']) <= 3
                    and x > ASK_MAX_X and len(re.findall(r'[A-Za-z]{2,}', t)) >= 2]
        leaves.append({'q': q, 'label': letter, 'roman': roman, 'page': nodes[key]['page'],
                       'text': ' '.join(text), 'stem': stem})
    return {'questions': questions, 'leaves': leaves, 'total': cover_total(year, level)}


def key(leaf):
    return (leaf['q'], leaf['label'], leaf['roman'])


def ref(leaf):
    return f"Q{leaf['q']}" + (f"({leaf['label']})" if leaf['label'] else '') + (f"({leaf['roman']})" if leaf['roman'] else '')


if __name__ == '__main__':
    s = summary(int(sys.argv[1]))
    print(len(s['questions']), 'questions,', len(s['leaves']), 'parts, cover total', s['total'])
    for leaf in s['leaves']:
        print(f"{ref(leaf)} p{leaf['page']}: {leaf['text'][:110]}")
        if '--stems' in sys.argv and leaf['stem']:
            print('    stem:', ' / '.join(leaf['stem'])[:160])
