"""Junior Cycle History: the paper reader for the History lane.

One Common Level paper a sitting (SEC code 004, JC004CLP000EV), eight
questions numbered straight through, every question answered. The reader keys
each printed ask by its question and part letter, (n, letter, None), and reads
the paper's total off its own cover ("360 marks" in 2026).

Why History has its own reader rather than the census's merged walker: the
SEC sets each head as "Question" + a NON-BREAKING space + the number, and on
2026 page 7 the merged walker missed "Question 2" outright, then keyed the
parts after it to Question 1. Here a head is a bold line, left margin, reading
"Question N" once the spaces are folded; a part is a bold "(a)" on the same
margin, its ask the plain lines beside it at the ask indent.

Printed layout (2026, 595 x 842 pt pages): heads and part letters at x = 57,
ask text at x = 85, answer-space labels at x >= 90, page footer below
y = 775. The optional writing pages after the last question hold no ask.
"""
import os
import re
import sys

import fitz

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SUBJECT = 'jc-history'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
HEAD = re.compile(r'^Question (\d{1,2})$')
PART = re.compile(r'^\(([a-z])\)$')
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
LEFT = 70          # heads and part letters sit at x = 57
ASK_X = (80, 89)   # the ask text sits at x = 85
FOOTER_Y = 775


def paper_path(year, level=LEVEL):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-{LEVEL_TOKEN[level]}-paper.pdf')


def fileid(year, level=LEVEL):
    return 'JC004CLP000EV'


def fold(text):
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
                    every = line['spans']
                    head = spans[0]
                    if len(spans) > 1 and (head['flags'] & 16 or 'Bold' in head['font']) and PART.match(fold(head['text'])):
                        # The part letter and its ask set on one line (2025 page 6: " (e) When was the resolution
                        # ..."): the bold letter is a line of its own, the ask the line beside it.
                        out.append((pno, round(x), round(y), True, fold(head['text'])))
                        every = every[every.index(head) + 1:]
                        spans = spans[1:]
                        x = spans[0]['bbox'][0]
                    text = fold(''.join(s['text'] for s in every))
                    bold = all(s['flags'] & 16 or 'Bold' in s['font'] for s in spans)
                    out.append((pno, round(x), round(y), bold, text))
    out.sort(key=lambda t: (t[0], t[2], t[1]))
    return out


def cover_total(year, level=LEVEL):
    with fitz.open(paper_path(year, level)) as doc:
        m = COVER_TOTAL.search(fold(doc[0].get_text()))
    return int(m.group(1)) if m else None


def summary(year, level=LEVEL):
    """{'questions': [{'n', 'page'}], 'leaves': [{'q', 'label', 'page', 'text'}], 'total'}."""
    rows = lines(year, level)
    # An ask set a point or two above its part letter (2024 page 6: the ask at y 604, "(a)" at y 605) sorts before
    # the letter and was lost: it moves down to the letter's line.
    letters = {(p, y) for (p, x, y, b, t) in rows if b and x < LEFT and PART.match(t)}
    for i, (p, x, y, b, t) in enumerate(rows):
        below = next((y + d for d in (1, 2) if (p, y + d) in letters), None)
        if below is not None and ASK_X[0] <= x <= ASK_X[1]:
            rows[i] = (p, x, below, b, t)
    rows.sort(key=lambda r: (r[0], r[2], r[1]))
    questions, leaves = [], []
    q = None
    current = None
    for pno, x, y, bold, text in rows:
        if text.startswith('Optional writing space'):
            break
        if bold and x < LEFT:
            head = HEAD.match(text)
            if head:
                n = int(head.group(1))
                if n != (q or 0) + 1:
                    raise AssertionError(f'{SUBJECT} {year}: Question {n} follows Question {q}')
                q = n
                questions.append({'n': n, 'page': pno})
                current = None
                continue
            part = PART.match(text)
            if part and q and current and current['q'] == q and current['label'] == part.group(1):
                # The same letter again over a "(Continued):" page (2022 page 23, Q8(g)): no new ask.
                current = None
                continue
            if part and q:
                current = {'q': q, 'label': part.group(1), 'page': pno, 'y': y, 'text': []}
                leaves.append(current)
                continue
        beside = current and pno == current['page'] and y == current['y'] and LEFT <= x < ASK_X[0] and not current['text']
        if beside or current and pno == current['page'] and ASK_X[0] <= x <= ASK_X[1] and 0 <= y - current['y'] <= 16 * (len(current['text']) + 1):
            current['text'].append(text)
    for leaf in leaves:
        leaf['text'] = ' '.join(leaf.pop('text'))
        leaf.pop('y')
    keys = [(l['q'], l['label']) for l in leaves]
    if len(set(keys)) != len(keys):
        raise AssertionError(f'{SUBJECT} {year}: two printed asks share one key')
    return {'questions': questions, 'leaves': leaves, 'total': cover_total(year, level)}


if __name__ == '__main__':
    s = summary(int(sys.argv[1]))
    print(len(s['questions']), 'questions,', len(s['leaves']), 'parts, cover total', s['total'])
    for leaf in s['leaves']:
        print(f"Q{leaf['q']}({leaf['label']}) p{leaf['page']}: {leaf['text'][:110]}")
