"""Junior Cycle Engineering: the paper reader for the Engineering lane.

One Common Level paper a sitting (SEC code 027, JC027CLP000EV), every question answered; the cover prints the total
("120 marks"). The paper prints no marks on the parts: they come from the scheme.

The reader keys each printed ask as (n, letter, roman): (2, 'b', None) for a lettered part with no romans and
(1, 'a', 'i') for a roman under a letter. A letter or question that has parts under it is not an ask of its own: its
lines are the introduction ("stem") of the parts beneath it.

Printed layout (2026, 595 x 842 pt A4 pages): heads "Question N" bold at the left margin (x 58-60), part letters "(a)"
bold at x 58-60, romans "(i)" bold at x 86-89 (once at x 60: 2026 Q2(e)(iii)); 2022-2024 set the romans plain, at x
76-89, so a plain roman counts only as the next one under its letter. A letter and its first roman can share
one printed line ("(e) (i)", "(b) (i) Many ATVs have ..."), and a marker can carry its ask's first words ("(ii) State
one other example ..."). The ask's words wrap round the pictures, so they start anywhere from x 60 to x 131: the
reader does not trust a column. It takes every plain (not bold) line left of x 135 under a marker, except an answer
space's printed label ("Advantage 1:", "Name:", "Rendered Sketch:"). The printed options of a part (bold: "Silicone",
"2.0 mm", "LED"), a picture's captions and letters (right of x 135) and the label lines are not words of the ask; the
card names them itself. The text is only a guide to the reader: the denominator is the markers. The writing space
after the last question ("Additional writing space") and the acknowledgements ("Question 1 images") hold no ask.

Twice-column parts: 2026 Q3(d) prints (i) at the left and (ii) at x 372 on the same row, each with its words under it
(x 104 and x 400). A roman in RIGHT_ROMAN_X opens a right-hand part; plain lines in its own column (its first words'
x, give or take 3 points) are its words, and the left part keeps the lines at the left.

The SEC's font sets its ligatures on code points of their own (Ɵ ti, Ʃ tt, ƫ tti, ƞ tf, Ō ft, and the Latin ligatures
ﬀ ﬁ ﬂ ﬃ): they are read back as letters. Every line is folded: the SEC sets non-breaking spaces between words.
"""
import os
import re
import sys

import fitz

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SUBJECT = 'jc-engineering'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
HEAD = re.compile(r'^Question (\d{1,2})$')
LETTER = re.compile(r'^\(([a-h])\)\s*(.*)$')
ROMAN = re.compile(r'^\((i|ii|iii|iv|v|vi)\)\s*(.*)$')
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
LEFT = 70                  # heads and part letters sit at x 57-60
ROMAN_X = (55, 95)         # romans at x 86-89, and once at x 60 (2026 Q2(e)(iii))
NEXT_ROMAN = {None: 'i', 'i': 'ii', 'ii': 'iii', 'iii': 'iv', 'iv': 'v', 'v': 'vi', 'vi': None}
RIGHT_ROMAN_X = (360, 380) # a roman printed in a right-hand column beside its neighbour (2026 Q3(d)(ii) at x 372)
TEXT_X = 135               # the ask's words wrap between x 60 and x 131; captions and letters sit further right
FOOTER_Y = 770
COLUMN_X = 365             # the right-hand column of a two-column page (paper and scheme) starts here
SCHEME_COLUMNS = ('<!-- jc-engineering columns -->', '<!-- /jc-engineering columns -->')
ROW_Y = 3                  # lines this close vertically are one printed row
END = ('Additional writing space', 'Question 1 images', 'Acknowledgements')
LABEL = re.compile(r"^[A-Z][A-Za-z/’' -]{0,30}( \d)?:$")
LIGATURES = {'Ɵ': 'ti', 'Ʃ': 'tt', 'ƫ': 'tti', 'ƞ': 'tf', 'Ō': 'ft', 'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'ffi',
             'ﬄ': 'ffl'}


def paper_path(year, level=LEVEL):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-{LEVEL_TOKEN[level]}-paper.pdf')


def scheme_path(year, level=LEVEL, ext='pdf'):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-{LEVEL_TOKEN[level]}.{ext}')


def scheme_columns(year, level=LEVEL):
    """The scheme read down its two columns, one line a page column, appended to the scheme's .md (the text the
    deck build checks every answer against). The scheme sets a picture's caption beside an answer's lines, and the
    .md reads across rows, so the caption lands inside the sentence: 2026 Q3(e)(iii) "The use of biometric
    technology helps to match ..." has "Biometric passport" printed at x 475 between its first two lines. The
    .md's own column reading (extract-scheme.py) splits a page only at a 60-point gap between the lines' left
    edges, which a page of answers, mark lines and captions never leaves. Append-only and idempotent, like
    append-scheme-columns.py (which reads Higher and Ordinary schemes only): every line is the SEC's own words in
    its column's order, and a re-run replaces the block."""
    out = []
    with fitz.open(scheme_path(year, level)) as doc:
        for page in doc:
            rows = []
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    text = fold(''.join(s['text'] for s in line['spans']))
                    if text:
                        x, y = line['bbox'][0], line['bbox'][1]
                        rows.append((x >= COLUMN_X, round(y, 1), x, text))
            rows.sort()
            for right in (False, True):
                col = [t for r, _, _, t in rows if r == right]
                if col:
                    out.append(' '.join(col))
    md = scheme_path(year, level, 'md')
    text = open(md, encoding='utf-8').read()
    start, end = SCHEME_COLUMNS
    if start in text:
        text = re.sub(re.escape(start) + r'.*?' + re.escape(end) + r'\n?', '', text, flags=re.S)
    with open(md, 'w', encoding='utf-8') as f:
        f.write(text.rstrip('\n') + '\n\n' + start + '\n' + '\n'.join(out) + '\n' + end + '\n')
    return len(out)


def fileid(year, level=LEVEL):
    return 'JC027CLP000EV'


def fold(text):
    for a, b in LIGATURES.items():
        text = text.replace(a, b)
    return re.sub(r'[\s ]+', ' ', text).strip()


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
                    # A part marker set on one line with its ask ("(ii) State one other example ...") is bold and its
                    # ask is not: the line's first span decides.
                    bold = bool(spans[0]['flags'] & 16 or 'Bold' in spans[0]['font'])
                    out.append((pno, round(x), round(y), bold, text))
    out.sort(key=lambda t: (t[0], t[2], t[1]))
    # One printed row, left to right: a marker and its ask's first words can sit a point or two apart in y.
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


def is_ask(x, bold, text):
    """A plain line of an ask or introduction: left of the captions, not an answer space's label, not a lone bullet."""
    return not bold and x < TEXT_X and text != '•' and not LABEL.match(text) and not re.fullmatch(r'[A-Z]_+.*', text)


def summary(year, level=LEVEL):
    """{'questions': [{'n', 'page'}], 'leaves': [{'q', 'label', 'roman', 'page', 'text', 'stem'}], 'total'}."""
    nodes, order = {}, []
    q = letter = roman = None
    right = None              # (key, x of its words) of a roman printed in a right-hand column
    questions = []

    def node(key, pno):
        if key not in nodes:
            nodes[key] = {'page': pno, 'text': []}
            order.append(key)
        return nodes[key]

    for pno, x, y, bold, text in lines(year, level):
        if text.startswith(END):
            if q is not None:
                break
            continue
        if bold and x < LEFT and HEAD.match(text):
            n = int(HEAD.match(text).group(1))
            if n != (q or 0) + 1:
                raise AssertionError(f'{SUBJECT} {year}: Question {n} follows Question {q}')
            q, letter, roman, right = n, None, None, None
            questions.append({'n': n, 'page': pno})
            node((q, None, None), pno)
            continue
        if q is None:
            continue
        m = LETTER.match(text)
        if bold and x < LEFT and m:
            letter, roman, right = m.group(1), None, None
            node((q, letter, None), pno)
            text = m.group(2)
            if not text:
                continue
            # "(e) (i)" or "(b) (i) Many ATVs have ...": the letter's first roman on the same printed line.
            m = ROMAN.match(text)
            if m:
                roman = m.group(1)
                node((q, letter, roman), pno)
                if m.group(2):
                    nodes[(q, letter, roman)]['text'].append(m.group(2))
            else:
                nodes[(q, letter, None)]['text'].append(text)
            continue
        m = ROMAN.match(text)
        if bold and m and RIGHT_ROMAN_X[0] <= x <= RIGHT_ROMAN_X[1] and letter and roman:
            right = [(q, letter, m.group(1)), None]
            node(right[0], pno)
            if m.group(2):
                nodes[right[0]]['text'].append(m.group(2))
            continue
        if right and not bold and not LABEL.match(text) and x > RIGHT_ROMAN_X[1] and \
                (right[1] is None or abs(x - right[1]) <= 3):
            right[1] = right[1] or x
            nodes[right[0]]['text'].append(text)
            continue
        # 2022-2024 set the romans in plain Calibri ("(i)" at x 76-89); a plain line is a marker only when it is the
        # next roman under its letter, so an ask's words that open "(i) ..." are never taken for one.
        if m and ROMAN_X[0] <= x <= ROMAN_X[1] and letter and (bold or m.group(1) == NEXT_ROMAN[roman]):
            roman, right = m.group(1), None
            node((q, letter, roman), pno)
            if m.group(2):
                nodes[(q, letter, roman)]['text'].append(m.group(2))
            continue
        if is_ask(x, bold, text):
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
    if '--scheme-columns' in sys.argv:
        y = int(sys.argv[1])
        print(f'{y}: appended {scheme_columns(y)} column runs to {os.path.relpath(scheme_path(y, ext="md"), ROOT)}')
        sys.exit(0)
    s = summary(int(sys.argv[1]))
    print(len(s['questions']), 'questions,', len(s['leaves']), 'parts, cover total', s['total'])
    for leaf in s['leaves']:
        print(f"{ref(leaf)} p{leaf['page']}: {leaf['text'][:110]}")
        if '--stems' in sys.argv and leaf['stem']:
            print('    stem:', ' / '.join(leaf['stem'])[:160])
