"""Junior Cycle Wood Technology: the paper reader for the Wood Technology lane.

One Common Level paper a sitting (SEC code 126, JC126CLP000EV), every question answered; the cover prints the total
("120 marks"). The paper prints no marks on the parts: they come from the scheme.

The reader keys each printed ask as (n, letter, roman): (4, 'a', None) for a lettered part with no romans and
(1, 'a', 'i') for a roman under a letter. A letter or question that has parts under it is not an ask of its own: its
lines are the introduction ("stem") of the parts beneath it.

Printed layout (2026, 595 x 842 pt A4 pages): heads "Question N" bold at the left margin (x 57), part letters "(a)"
bold at x 57-60, romans "(i)" bold at x 85. A letter's own words start at x 85, a roman's at x 113, a bullet's at x
106. Answer-space labels ("Name:", "A:", "Function of A:", "Step 1:", "Sketch:") and the rows of a table to fill in
("Acrylic is a thermosetting plastic", "Base") sit at x 88-100; the rows of a table set further in ("Generally slow
growing"), the options of a tick box ("Intarsia"), the list a part chooses from ("Scots Pine, Sycamore, Beech") and the
letters on a picture sit right of x 120. The card names all of these itself. The writing space after the last question
("Additional writing space.") and the acknowledgements hold no ask. Every line is folded: the SEC sets non-breaking
spaces between words.
"""
import os
import re
import sys

import fitz

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SUBJECT = 'jc-wood-technology'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
HEAD = re.compile(r'^Question (\d{1,2})$')
LETTER = re.compile(r'^\(([a-h])\)\s*(.*)$')
ROMAN = re.compile(r'^\((i|ii|iii|iv|v|vi)\)\s*(.*)$')
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
LEFT = 70                  # heads and part letters sit at x 57-60
ROMAN_X = (80, 90)         # romans at x 85
ASK_X = ((83, 88), (104, 120))   # a letter's words at x 85; a bullet's at 106, a roman's at 113-114
FOOTER_Y = 775
ROW_Y = 3                  # lines this close vertically are one printed row
END = ('Additional writing space', 'Acknowledgements')


def paper_path(year, level=LEVEL):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-{LEVEL_TOKEN[level]}-paper.pdf')


def fileid(year, level=LEVEL):
    return 'JC126CLP000EV'


def fold(text):
    return re.sub(r'[\s ]+', ' ', text.replace('Ɔ', 'ti')).strip()


def lines(year, level=LEVEL):
    """Every text line of the paper: (page, x, y, bold, text), in reading order."""
    out = []
    with fitz.open(paper_path(year, level)) as doc:
        for pno, page in enumerate(doc, start=1):
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    spans = [s for s in line['spans'] if s['text'].strip()]
                    if not spans:
                        continue
                    x, y = line['bbox'][0], line['bbox'][1]
                    if y > FOOTER_Y:
                        continue
                    text = fold(''.join(s['text'] for s in line['spans']))
                    # A part marker set on one line with its ask ("(b) The image shows ...", "(iii) Food for a tree")
                    # is bold and its ask is not: the line's first span decides.
                    bold = bool(spans[0]['flags'] & 16 or 'Bold' in spans[0]['font'])
                    out.append((pno, round(x), round(y), bold, text))
    out.sort(key=lambda t: (t[0], t[2], t[1]))
    # One printed row, left to right: 2026 Q2(d)(i) sets its ask 2 pt above its own "(i)" (y 194 against 196), so a
    # plain top-to-bottom order put the ask before its numeral, under the letter.
    rows, row = [], []
    for t in out:
        if row and (t[0] != row[0][0] or t[2] - row[0][2] > ROW_Y):
            rows.append(sorted(row, key=lambda u: u[1]))
            row = []
        row.append(t)
    if row:
        rows.append(sorted(row, key=lambda u: u[1]))
    return [t for r in rows for t in r]


def cover_total(year, level=LEVEL):
    with fitz.open(paper_path(year, level)) as doc:
        m = COVER_TOTAL.search(fold(doc[0].get_text()))
    return int(m.group(1)) if m else None


def is_ask(x, text):
    """A line of an ask or introduction: in one of the ask columns, and not a lone bullet."""
    return any(a <= x < b for a, b in ASK_X) and text != '•'


def summary(year, level=LEVEL):
    """{'questions': [{'n', 'page'}], 'leaves': [{'q', 'label', 'roman', 'page', 'text', 'stem'}], 'total'}."""
    nodes, order = {}, []
    q = letter = roman = None
    questions = []
    # 2022 sets a roman's words at x 121, past the ask column (x 113 in 2023-2026): the words printed on a marker's
    # own row fix that part's column, and its later lines at that x are its ask too ("(iii) Food for a tree ... /
    # Name any two of the raw materials ... / place in a leaf.").
    marker = col = None

    def node(key, pno):
        if key not in nodes:
            nodes[key] = {'page': pno, 'text': []}
            order.append(key)
        return nodes[key]

    for pno, x, y, bold, text in lines(year, level):
        if q is not None and text.startswith(END):
            break
        if bold and x < LEFT and HEAD.match(text):
            n = int(HEAD.match(text).group(1))
            if n != (q or 0) + 1:
                raise AssertionError(f'{SUBJECT} {year}: Question {n} follows Question {q}')
            q, letter, roman = n, None, None
            marker = col = None
            questions.append({'n': n, 'page': pno})
            node((q, None, None), pno)
            continue
        if q is None:
            continue
        m = LETTER.match(text)
        if bold and x < LEFT and m:
            letter, roman = m.group(1), None
            marker, col = (pno, x, y), None
            node((q, letter, None), pno)
            if m.group(2):
                nodes[(q, letter, None)]['text'].append(m.group(2))
            continue
        m = ROMAN.match(text)
        if bold and m and ROMAN_X[0] <= x <= ROMAN_X[1]:
            roman = m.group(1)
            marker, col = (pno, x, y), None
            node((q, letter, roman), pno)
            if m.group(2):
                nodes[(q, letter, roman)]['text'].append(m.group(2))
            continue
        if marker and col is None and pno == marker[0] and x > marker[1] and abs(y - marker[2]) <= ROW_Y:
            col = x
        if is_ask(x, text) or (col is not None and pno == marker[0] and abs(x - col) <= 1 and text != '•'):
            nodes[(q, letter, roman)]['text'].append(text)
    leaves = []
    for key in order:
        q, letter, roman = key
        if roman is None and any(k[0] == q and ((k[1] or k[2]) if letter is None else k[1] == letter and k[2]) for k in order):
            continue          # a question or letter with parts under it: an introduction, not an ask
        stem = nodes[(q, None, None)]['text'] if letter else []
        if roman:
            stem = stem + nodes[(q, letter, None)]['text']
        leaves.append({'q': q, 'label': letter, 'roman': roman, 'page': nodes[key]['page'],
                       'text': ' '.join(nodes[key]['text']), 'stem': stem})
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
