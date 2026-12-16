"""Junior Cycle Graphics: the paper reader for the Graphics lane.

One Common Level paper a sitting (SEC code 137, JC137CLP000EV), Questions 1-5,
all answered; the cover prints the total ("280 marks"). The paper prints no
marks on the parts: they come from the scheme.

The reader keys each printed ask as (n, letter, roman): (1, 'a', None) for a
lettered part with no romans and (1, 'c', 'i') for a roman under a letter. A
letter that has romans under it is not an ask of its own: its lines are the
introduction ("stem") of the romans beneath it, and a question's lines before
its first letter are the question's introduction.

Printed layout (2026): A3 landscape pages (1191 x 842 pt as shown) stored
portrait and turned 90 degrees, so the text layer comes back in the stored
frame; every box is turned back with the page's rotation matrix before it is
read. Each page holds two columns (x < 596 and x >= 596). Heads "1." bold at
the column's left margin (x 38-40 from the column's edge), letters "(a)" at
x 59-62, romans "(i)" at x 87 (Q4(d) and Q5 at 87-88), ask text from x 87 or
116. Everything else on the page is a drawing's lettering (A, B, X, Y, F1, a
list of terms to choose from), short and placed anywhere. The SEC's font sets
"ti", "tt" and "ft" as single glyphs that read as "Ɵ", "Ʃ" and "Ō" (and 2025
the standard "ff" and "ffi" ligatures); every line is folded back to letters.
"""
import os
import re
import sys

import fitz

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SUBJECT = 'jc-graphics'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
HEAD = re.compile(r'^(\d)\.(?:\s+(.*))?$')   # "2." alone, or "2. (a)" / "3. Shown below is ..." on the head's line
LETTER = re.compile(r'^\(([a-h])\)\s*(.*)$')
ROMAN = re.compile(r'^\((i|ii|iii|iv|v|vi)\)\s*(.*)$')
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
COLUMN = 596          # the right-hand column starts here
FOOT = 780            # the page's running foot (page number, "Previous Page Running") sits below this
ASK_MAX_X = 130       # ask lines start within this of the column's edge; lettering on a drawing sits further in
FOLD = {'Ɵ': 'ti', 'Ʃ': 'tt', 'ƫ': 'tti', 'Ō': 'ft', 'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'ffi', 'ﬄ': 'ffl', '': ' ', '': '•', ' ': ' '}


def paper_path(year, level=LEVEL):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-{LEVEL_TOKEN[level]}-paper.pdf')


def fileid(year, level=LEVEL):
    return 'JC137CLP000EV'


def fold(text):
    for glyph, letters in FOLD.items():
        text = text.replace(glyph, letters)
    return re.sub(r'\s+', ' ', text).strip()


def degree(spans, i):
    """A span's text, with a degree sign set as a small raised letter o after a number (2024's "360o", no
    superscript flag, only a smaller size) read as the degree sign it is."""
    s = spans[i]
    prev = spans[i - 1] if i else None
    if (s['text'].strip() == 'o' and prev and prev['text'].rstrip()[-1:].isdigit()
            and s['size'] < 0.8 * prev['size']):
        return s['text'].replace('o', '°')
    return s['text']


def lines(year, level=LEVEL):
    """Every text line of the paper as shown: (page, x, y, bold, text), in reading order
    (page, column, top, left), x measured from the page's left edge."""
    out = []
    with fitz.open(paper_path(year, level)) as doc:
        for pno, page in enumerate(doc, start=1):
            if pno > 1 and 'Copyright notice' in fold(page.get_text()):
                continue                                  # the back page: the notice, not a question
            turn = page.rotation_matrix
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    text = fold(''.join(degree(line['spans'], i) for i in range(len(line['spans']))))
                    if not text:
                        continue
                    r = fitz.Rect(line['bbox']) * turn
                    if pno > 1 and r.y0 > FOOT:
                        continue
                    bold = any(s['flags'] & 16 for s in line['spans'] if s['text'].strip())
                    # Ordered by the first letter's baseline, not the box's top: a raised "o" (2024's "360o") lifts the
                    # top of "There are 360o in a full circle." above its own "(ii)", which sits on the same baseline.
                    first = next(s for s in line['spans'] if s['text'].strip())
                    base = (fitz.Point(first['origin']) * turn).y
                    out.append(((pno, r.x0 >= COLUMN, round(base, 1), r.x0), (pno, round(r.x0, 1), round(r.y0, 1), bold, text)))
    out.sort(key=lambda t: t[0])
    return [t for _, t in out]


def cover_total(year, level=LEVEL):
    with fitz.open(paper_path(year, level)) as doc:
        m = COVER_TOTAL.search(fold(doc[0].get_text()))
    return int(m.group(1)) if m else None


def col_x(x):
    return x - COLUMN if x >= COLUMN else x


def is_ask(x, text):
    """A line of an ask or introduction, not a drawing's lettering or a list of terms to choose from."""
    if col_x(x) > ASK_MAX_X:
        return False
    return len(text) >= 20 or text[-1] in '.?:'


def summary(year, level=LEVEL):
    """{'questions': [{'n', 'page'}], 'leaves': [{'q', 'label', 'roman', 'page', 'text', 'stem'}], 'total'}."""
    questions, nodes = [], []
    q = None
    intro = []
    for (p, x, y, bold, text) in lines(year, level):
        if p < 3:
            continue
        m = HEAD.match(text)
        if m and col_x(x) < 50:
            q = int(m.group(1))
            questions.append({'n': q, 'page': p})
            intro = []
            if not m.group(2):
                continue
            text = m.group(2)                             # the head's line goes on: a letter or the introduction
        if q is None:
            continue
        m = LETTER.match(text)
        if m and col_x(x) < 70:
            rest = ROMAN.match(m.group(2))                # "(d) (i)" on one line (2024 Q4): the letter, then its first roman
            nodes.append({'q': q, 'label': m.group(1), 'roman': None, 'page': p,
                          'lines': [m.group(2)] if m.group(2) and not rest else [], 'intro': list(intro), 'x': col_x(x)})
            if rest:
                nodes.append({'q': q, 'label': m.group(1), 'roman': rest.group(1), 'page': p,
                              'lines': [rest.group(2)] if rest.group(2) else [], 'intro': [], 'x': col_x(x)})
            continue
        m = ROMAN.match(text)
        # A roman sits 20-35 pt in from its letter: (a) at 59-62 and (i) at 87 in most columns, but (d) at 31 and (i)
        # at 58 in 2025's Q4 right-hand column.
        if m and nodes and nodes[-1]['q'] == q and 15 <= col_x(x) - nodes[-1].get('x', col_x(x)) <= 45:
            letter = nodes[-1]['label']
            nodes.append({'q': q, 'label': letter, 'roman': m.group(1), 'page': p, 'lines': [m.group(2)] if m.group(2) else [],
                          'intro': [], 'x': nodes[-1]['x']})
            continue
        if not is_ask(x, text):
            continue
        if nodes and nodes[-1]['q'] == q:
            nodes[-1]['lines'].append(text)
        else:
            intro.append(text)
    leaves = []
    for i, node in enumerate(nodes):
        has_romans = node['roman'] is None and any(o['q'] == node['q'] and o['label'] == node['label'] and o['roman'] for o in nodes[i + 1:])
        if has_romans:
            continue
        stem = []
        if node['roman']:
            letter = next(o for o in reversed(nodes[:i]) if o['q'] == node['q'] and o['label'] == node['label'] and o['roman'] is None)
            stem = letter['intro'] + letter['lines']
        else:
            stem = node['intro']
        leaves.append({'q': node['q'], 'label': node['label'], 'roman': node['roman'], 'page': node['page'],
                       'text': ' '.join(node['lines']), 'stem': stem})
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
