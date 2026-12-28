"""Junior Cycle Classics: the paper reader for the Classics lane.

One Common Level paper a sitting (SEC code 106, JC106CLP000EV), in four
sections with the questions numbered straight through: Section A (Myth and
Daily Life), which every candidate answers, and one of Section B (The World of
Achilles, Rome), Section C (Latin) and Section D (Ancient Greek). Every section
is worth 180 marks; the cover prints the total a candidate is graded on
("360 marks"). The paper prints no marks on the parts: they come from the
scheme.

The reader keys each printed ask as (n, letter, roman): (11, None, None) for a
question that prints no part, (12, 'a', None) for a lettered part and
(2, 'a', 'i') for a numeral under a letter. A letter or question that has
parts under it is not an ask of its own: its lines are the introduction
("stem") of the parts beneath it.

Printed layout (2026, 595 x 842 pt pages): heads "Question N" bold at the left
margin (x = 57), part letters "(a)" to "(i)" bold at x = 57 (2026 Q28 runs to
"(i)", a letter, not a numeral), numerals "(i)" bold at x = 85, ask text at
x = 85. A marker may share its line with its ask ("(b)  In your opinion ...").
A numeral's own words may be set beside it at x = 113 ("Θαλης"). Answer-space
labels ("Explanation:", "Name of god/ goddess 1:") and the rows
of a table to fill in are short lines with no closing stop. The page between
Section A and Section B repeats the choice of sections; the answer pages after
the last question ("Additional writing space") and the acknowledgements hold
no ask.
"""
import os
import re
import sys

import fitz

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SUBJECT = 'jc-classics'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
HEAD = re.compile(r'^Question (\d{1,2})$')
LETTER = re.compile(r'^\(([a-j])\)\s*(.*)$')    # 2022 Q22 runs (a) to (j)
ROMAN = re.compile(r'^\((i|ii|iii|iv|v|vi|vii|viii|ix|x)\)\s*(.*)$')
# 2023-2026 print the total on the instructions page ("a total of 360 marks awarded from two sections"); 2022
# prints it only on the cover ("Afternoon 1:30 - 3:30 360 marks").
COVER_TOTAL = re.compile(r'total of (\d{3}) marks|\d:\d\d - \d:\d\d (\d{3}) marks')
SECTION_HEAD = re.compile(r'^Section ([A-D])$')
# Not an ask: a section's heading and title (the title is a line of its own beside "Section B"), a marks line, the
# rubric between sections, and the number or letter that labels a picture or a table's row ("2.", "A.").
# 2022 sets the choice in title case on a page of its own ("Candidates Must Answer One Of The Following Sections:",
# "B - The World of Achilles, Rome", "or", ...) and heads each section with its title alone on the line.
NOT_ASK = re.compile(r'^(Section [A-D]\b|\d{2,3} marks$|Candidates must answer|OR$|Optional Diagram|\d{1,2}\.$|[A-F]\.$|'
                     r'(Myth and Daily Life|The World of Achilles, Rome|Latin|Ancient Greek) – Classical|Myth and Daily Life$|'
                     r'Candidates Must Answer One Of|[B-D] - (The World|Classical Languages)|or$|The World of Achilles, Rome$|'
                     r'Classical Languages [-–] (Latin|Ancient Greek)$)')
LEFT = 70             # heads and part letters sit at x = 57
ROMAN_X = (78, 92)    # numerals sit at x = 85
FOOTER_Y = 760
END = ('Additional writing space', 'Acknowledgements')


def paper_path(year, level=LEVEL):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-{LEVEL_TOKEN[level]}-paper.pdf')


def fileid(year, level=LEVEL):
    return 'JC106CLP000EV'


ROW = 3


def fold(text):
    return re.sub(r'[\s\u00a0]+', ' ', text).strip()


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
                    # 2025 Q7(c), p17. The opening words of the two answer boxes are drawn as
                    # outlines. Restore only the missing prefix on each verified printed line.
                    if year == 2025 and pno == 17:
                        if round(y) == 432 and text == 'building, structure or public space 1:':
                            text = 'Name of ' + text
                        elif round(y) == 597 and text == 'of building, structure or public space 2:':
                            text = 'Name ' + text
                    bold = bool(spans[0]['flags'] & 16 or 'Bold' in spans[0]['font'])
                    out.append((pno, round(x), round(y), bold, text))
    out.sort(key=lambda t: (t[0], t[2], t[1]))
    # One printed row, read left to right: a part's label can sit a point or two below the first line of its ask
    # (2026 p6 "(a)" at y 574 beside "Read the following statements…" at y 572), so lines within ROW points of a
    # row's first line belong to that row.
    rows, row = [], []
    for t in out:
        if row and (t[0] != row[0][0] or t[2] - row[0][2] > ROW):
            rows.append(row)
            row = []
        row.append(t)
    rows.append(row)
    return [t for r in rows for t in sorted(r, key=lambda t: t[1])]


def cover_total(year, level=LEVEL):
    with fitz.open(paper_path(year, level)) as doc:
        for page in doc:
            m = COVER_TOTAL.search(fold(page.get_text()))
            if m:
                return int(m.group(1) or m.group(2))
    return None


def is_ask(x, text):
    """A line of an ask or introduction, not an answer label or a row of a table to fill in."""
    if NOT_ASK.match(text):
        return False
    return len(text) >= 25 or text[-1] in '.?'


def summary(year, level=LEVEL):
    """{'questions': [{'n', 'page', 'section'}], 'leaves': [{'q', 'label', 'roman', 'page', 'text', 'stem'}], 'total'}."""
    nodes, order = {}, []
    q = letter = roman = section = None
    at = None             # where the current numeral is printed: (page, y)
    questions = []

    def node(key, pno):
        if key not in nodes:
            nodes[key] = {'page': pno, 'text': []}
            order.append(key)
        return nodes[key]

    for pno, x, y, bold, text in lines(year, level):
        if q is not None and text.startswith(END):
            break
        if bold and x < LEFT and SECTION_HEAD.match(text):
            section = SECTION_HEAD.match(text).group(1)
            continue
        if bold and x < LEFT and HEAD.match(text):
            n = int(HEAD.match(text).group(1))
            if n != (q or 0) + 1:
                raise AssertionError(f'{SUBJECT} {year}: Question {n} follows Question {q}')
            q, letter, roman = n, None, None
            questions.append({'n': n, 'page': pno, 'section': section})
            node((q, None, None), pno)
            continue
        if q is None:
            continue
        m = LETTER.match(text)
        # "(i)" at the letter margin is a letter (2026 Q28 runs (a) to (i)); at x = 85 it is a numeral.
        if bold and x < LEFT and m:
            letter, roman = m.group(1), None
            node((q, letter, None), pno)
            if m.group(2):
                nodes[(q, letter, None)]['text'].append(m.group(2))
            continue
        m = ROMAN.match(text)
        if bold and m and ROMAN_X[0] <= x <= ROMAN_X[1] and letter is not None:
            roman, at = m.group(1), (pno, y)
            node((q, letter, roman), pno)
            if m.group(2):
                nodes[(q, letter, roman)]['text'].append(m.group(2))
            continue
        if roman and at and at[0] == pno and abs(y - at[1]) <= 4:
            # A numeral's own words set beside it at x = 113, however short (2026 Q21(b)(i) "Θαλης", Q14(a)(i) the
            # family of English words; the example's answer "rex" printed under it is not the ask).
            nodes[(q, letter, roman)]['text'].append(text)
        elif is_ask(x, text):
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
    secs = {}
    for qq in s['questions']:
        secs.setdefault(qq['section'], []).append(qq['n'])
    print(len(s['questions']), 'questions,', len(s['leaves']), 'parts, cover total', s['total'],
          '; sections', {k: f'Q{v[0]}-{v[-1]}' for k, v in secs.items()})
    for leaf in s['leaves']:
        print(f"{ref(leaf)} p{leaf['page']}: {leaf['text'][:110]}")
        if '--stems' in sys.argv and leaf['stem']:
            print('    stem:', ' / '.join(leaf['stem'])[:160])
