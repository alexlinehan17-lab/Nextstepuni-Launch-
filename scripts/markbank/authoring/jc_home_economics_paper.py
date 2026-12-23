"""Junior Cycle Home Economics: the paper reader for the Home Economics lane.

One Common Level paper a sitting (SEC code 052, JC052CLP000EV). Section A
holds ten short questions (8 marks each), Section B Questions 11 to 13 (80
marks each), all answered; the cover prints the total ("320 marks"). The paper
prints no marks on the parts: they come from the scheme.

The reader keys each printed ask as (n, letter, roman): (1, None, None) for a
Section A question, (11, 'a', None) for a lettered part with no romans and
(11, 'b', 'i') for a roman under a letter. A letter or question that has parts
under it is not an ask of its own: its lines are the introduction ("stem") of
the parts beneath it.

Printed layout (2026, 595 x 842 pt pages): heads "Question N" bold at the left
margin (x 57-64), part letters "(a)" bold at x 50-57, romans "(i)" bold at
x = 85, ask text at x 71-142. Answer-space labels and the rows of a table to
fill in ("1.", "Calcium", "Gross income", "Positive impact", a dish name, a
true-or-false statement) sit at x 88-100 or are short lines with no closing
stop; the card names them itself. A letter repeated at the top of a page
("(b)" above "(ii)") continues its part. The answer pages after the last
question ("Additional space for Section B.") and the acknowledgements hold no
ask. Every line is folded: the SEC sets non-breaking spaces between words.
"""
import os
import re
import sys

import fitz

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SUBJECT = 'jc-home-economics'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
HEAD = re.compile(r'^Question (\d{1,2})$')
LETTER = re.compile(r'^\(([a-h])\)\s*(.*)$')
ROMAN = re.compile(r'^\((i|ii|iii|iv|v|vi)\)\s*(.*)$')
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
SECTION = re.compile(r'^(Section [AB]|\d{2,3} marks|Answer all questions\.)$')
LEFT = 70             # heads and part letters sit at x 50-64
ROMAN_X = (76, 92)
# 2023 Q12(d) sets its letter and first roman on one line ("(d) (i)", bold, at x 85) and its
# second roman further in, under the first one's ask (x 113). Read only under a letter set that way.
LETTER_ROMAN = re.compile(r'^\(([a-h])\)\s*\((i|ii|iii|iv|v|vi)\)\s*(.*)$')
SET_IN_ROMAN_X = (108, 118)    # romans sit at x = 85 (78 for a lone "(i)" in 2025)
LABEL_X = (88, 100)   # answer-space labels and table rows
ASK_MAX_X = 145       # an introduction beside a head starts at x 135-142
FOOTER_Y = 775
END = ('Additional space', 'Acknowledgements')


def paper_path(year, level=LEVEL):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-{LEVEL_TOKEN[level]}-paper.pdf')


def fileid(year, level=LEVEL):
    return 'JC052CLP000EV'


def fold(text):
    # 2025 sets "ti" as one ligature glyph that reads as "Ɵ" ("nutriƟonal", Q12(c)(i)).
    return re.sub(r'[\s ]+', ' ', text.replace('Ɵ', 'ti')).strip()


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
                    # A part marker set on one line with its ask ("(a) Homes have ...", "(iii) Discuss ...") is
                    # bold and its ask is not: the line's first span decides.
                    bold = bool(spans[0]['flags'] & 16 or 'Bold' in spans[0]['font'])
                    out.append((pno, round(x), round(y), bold, text))
    out.sort(key=lambda t: (t[0], t[2], t[1]))
    return out


def cover_total(year, level=LEVEL):
    with fitz.open(paper_path(year, level)) as doc:
        m = COVER_TOTAL.search(fold(doc[0].get_text()))
    return int(m.group(1)) if m else None


def is_ask(x, text):
    """A line of an ask or introduction, not an answer label or a row of a table to fill in."""
    if x > ASK_MAX_X or LABEL_X[0] <= x <= LABEL_X[1] or SECTION.match(text):
        return False
    return len(text) >= 25 or text[-1] in '.?:'


def summary(year, level=LEVEL):
    """{'questions': [{'n', 'page'}], 'leaves': [{'q', 'label', 'roman', 'page', 'text', 'stem'}], 'total'}."""
    nodes, order = {}, []
    q = letter = roman = None
    set_in = False
    questions = []

    def node(key, pno):
        if key not in nodes:
            nodes[key] = {'page': pno, 'text': []}
            order.append(key)
        return nodes[key]

    for pno, x, y, bold, text in lines(year, level):
        if q is not None and text.startswith(END):
            break                 # (the instructions page also speaks of "additional space")
        if bold and x < LEFT and HEAD.match(text):
            n = int(HEAD.match(text).group(1))
            if n != (q or 0) + 1:
                raise AssertionError(f'{SUBJECT} {year}: Question {n} follows Question {q}')
            q, letter, roman, set_in = n, None, None, False
            questions.append({'n': n, 'page': pno})
            node((q, None, None), pno)
            continue
        if q is None:
            continue
        m = LETTER_ROMAN.match(text)
        # A bold "(d) (i)" sets letter and roman together: at the roman column (2023 Q12(d), whose "(ii)" is then
        # set in at x 108-118) or at the letter margin (2022 Q12(a), whose "(ii)" sits at the roman column).
        if bold and m and (ROMAN_X[0] <= x <= ROMAN_X[1] or x < LEFT):
            letter, roman, set_in = m.group(1), m.group(2), ROMAN_X[0] <= x
            node((q, letter, None), pno)
            node((q, letter, roman), pno)
            if m.group(3):
                nodes[(q, letter, roman)]['text'].append(m.group(3))
            continue
        m = LETTER.match(text)
        if bold and x < LEFT and m:
            if m.group(1) != letter:
                letter, roman, set_in = m.group(1), None, False
                node((q, letter, None), pno)
            rest = m.group(2)
            if rest:
                nodes[(q, letter, roman)]['text'].append(rest)
            continue
        m = ROMAN.match(text)
        if bold and m and (ROMAN_X[0] <= x <= ROMAN_X[1] or set_in and SET_IN_ROMAN_X[0] <= x <= SET_IN_ROMAN_X[1]):   # under a letter, or straight under the question (2024 Q9)
            roman = m.group(1)
            node((q, letter, roman), pno)
            if m.group(2):
                nodes[(q, letter, roman)]['text'].append(m.group(2))
            continue
        if is_ask(x, text):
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
