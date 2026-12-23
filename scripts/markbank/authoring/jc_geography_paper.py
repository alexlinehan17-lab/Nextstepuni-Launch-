"""Junior Cycle Geography: the paper reader for the Geography lane.

One Common Level paper a sitting (SEC code 005, JC005CLP000EV), ten
questions numbered straight through, every question answered, with an
Ordnance Survey map sheet (JC005CLP003EV) and its legend (JC005CLPC00EV) set
beside the paper in most years. The reader keys each printed ask by its
question, part letter and roman, (n, letter, roman or None), and reads the
paper's total off its own cover ("360 marks" in 2026). The paper prints no
question totals; only the scheme does.

Why Geography has its own reader: its part letters and romans do not keep one
margin. 2026: letters at x = 57, but Question 2 (a) at x = 85 and Question
10 (b) at x = 85 set on the line of its ask; romans at x = 85, but Question 7
(a)(ii)-(iii) at x = 57, its (b) romans at x = 90 and Question 6 (a)'s at
x = 99. So a label is found by what it prints -- a bold "(a)" or "(iv)"
starting a line left of the ask text -- never by its margin.

A worked example is not an ask: in a set of fill-in-the-blank statements, the
one the paper prints already filled in (2026 Question 6 (a)(iv), "the birth
and death rates are low.", no blank) is read as an example and left out of
the census (`examples`).

Printed layout (2026, 595 x 842 pt pages): heads at x = 57, page footer below
y = 775. The optional writing pages after the last question hold no ask.
"""
import os
import re
import sys

import fitz

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SUBJECT = 'jc-geography'
LEVEL = 'common'
LEVEL_TOKEN = {'common': 'cl'}
HEAD = re.compile(r'^Question (\d{1,2})$')
LABEL = re.compile(r'^\((?:([a-h])|(i|ii|iii|iv|v|vi|vii|viii))\)(?:\s+(.*))?$')
BOTH = re.compile(r'^\(([a-h])\)\s*\((i|ii|iii|iv|v|vi|vii|viii)\)$')
COVER_TOTAL = re.compile(r'\b(\d{3}) marks\b')
LEFT = 70          # question heads sit at x = 57
LABEL_X = 120      # a part letter or roman starts left of this
FOOTER_Y = 775
BLANK = '___'


ROW_SLACK = 3


def paper_path(year, level=LEVEL):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-{LEVEL_TOKEN[level]}-paper.pdf')


def fileid(year, level=LEVEL):
    return 'JC005CLP000EV'


def fold(text):
    return re.sub(r'[\s ]+', ' ', text).strip()


def is_bold(span):
    return bool(span['flags'] & 16 or 'Bold' in span['font'])


def lines(year, level=LEVEL):
    """Every text line of the paper: (page, x, y, bold, text), in reading order. A bold label that shares its line
    with its ask ("(iii) State one reason ...") is split: the label a line of its own, the ask the line beside it."""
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
                    head = spans[0]
                    both = BOTH.match(fold(head['text']))
                    if both and is_bold(head):
                        # A letter and its first roman printed as one bold piece ("(b) (i)", 2024 Q3(b)): two labels.
                        out.append((pno, round(x), round(y), True, f'({both.group(1)})'))
                        out.append((pno, round(x) + 1, round(y), True, f'({both.group(2)})'))
                        spans = spans[1:]
                        if spans:
                            out.append((pno, round(spans[0]['bbox'][0]), round(y), all(is_bold(s) for s in spans),
                                        fold(''.join(s['text'] for s in spans))))
                        continue
                    label = LABEL.match(fold(head['text']))
                    if len(spans) > 1 and is_bold(head) and label and not label.group(3):
                        out.append((pno, round(x), round(y), True, fold(head['text'])))
                        spans = spans[1:]
                        x = spans[0]['bbox'][0]
                        out.append((pno, round(x), round(y), all(is_bold(s) for s in spans),
                                    fold(''.join(s['text'] for s in spans))))
                        continue
                    out.append((pno, round(x), round(y), all(is_bold(s) for s in spans),
                                fold(''.join(s['text'] for s in spans))))
    # Reading order is by printed row, then left to right. A row is the lines within ROW_SLACK points of its first:
    # the paper sets some asks a point or two above their own label ("Which of the above images ..." at 316, "(i)" at
    # 318), and a sort on the raw height read those asks before the label that opens them.
    out.sort(key=lambda t: (t[0], t[2], t[1]))
    rows, ordered = [], []
    for item in out:
        if rows and rows[-1][0][0] == item[0] and item[2] - rows[-1][0][2] <= ROW_SLACK:
            rows[-1].append(item)
        else:
            rows.append([item])
    for row in rows:
        ordered += sorted(row, key=lambda t: t[1])
    return ordered


def cover_total(year, level=LEVEL):
    with fitz.open(paper_path(year, level)) as doc:
        m = COVER_TOTAL.search(fold(doc[0].get_text()))
    return int(m.group(1)) if m else None


def summary(year, level=LEVEL):
    """{'questions': [{'n', 'page'}], 'leaves': [{'q', 'letter', 'roman', 'page', 'text'}], 'examples', 'total'}.

    A letter that prints romans is not itself a leaf; its romans are."""
    rows = lines(year, level)
    questions, labels = [], []
    q = letter = None
    current = None
    for pno, x, y, bold, text in rows:
        if text.startswith('Optional writing space') or text.startswith('Additional writing space'):
            break
        if bold and x < LEFT and HEAD.match(text):
            n = int(HEAD.match(text).group(1))
            if n != (q or 0) + 1:
                raise AssertionError(f'{SUBJECT} {year}: Question {n} follows Question {q}')
            q, letter, current = n, None, None
            questions.append({'n': n, 'page': pno})
            continue
        m = LABEL.match(text)
        if bold and q and x < LABEL_X and m and not m.group(3):
            if m.group(1) and current and current['roman'] and x > current['x'] + 5:
                # A lettered sentence set right of the open roman is an item of that ask, not a new part (2025
                # Q4(a)(iv): "(a)" to "(e)" at x = 99 under "(iv)" at x = 85, five sentences to complete from one box).
                current['text'].append(text)
                current['last'] = y
                continue
            if m.group(1):
                letter = m.group(1)
                current = {'q': q, 'letter': letter, 'roman': None, 'page': pno, 'x': x, 'y': y, 'last': y, 'text': []}
            else:
                if not letter:
                    raise AssertionError(f'{SUBJECT} {year}: Q{q} roman ({m.group(2)}) before any letter')
                current = {'q': q, 'letter': letter, 'roman': m.group(2), 'page': pno, 'x': x, 'y': y, 'last': y, 'text': []}
            labels.append(current)
            continue
        if current and pno == current['page'] and current['x'] < x <= current['x'] + 70 and -ROW_SLACK <= y - current['last'] <= 24:
            current['text'].append(text)
            current['last'] = y
    with_romans = {(l['q'], l['letter']) for l in labels if l['roman']}
    leaves, examples = [], []
    for l in labels:
        if not l['roman'] and (l['q'], l['letter']) in with_romans:
            continue
        leaf = {'q': l['q'], 'letter': l['letter'], 'roman': l['roman'], 'page': l['page'], 'text': ' '.join(l['text'])}
        leaves.append(leaf)
    # A filled-in statement among blanks is the paper's worked example.
    for key in with_romans:
        siblings = [l for l in leaves if (l['q'], l['letter']) == key]
        blanks = [l for l in siblings if BLANK in l['text']]
        if len(blanks) >= 2:
            for l in siblings:
                if BLANK not in l['text']:
                    examples.append(l)
    leaves = [l for l in leaves if l not in examples]
    keys = [(l['q'], l['letter'], l['roman']) for l in leaves]
    if len(set(keys)) != len(keys):
        raise AssertionError(f'{SUBJECT} {year}: two printed asks share one key')
    return {'questions': questions, 'leaves': leaves, 'examples': examples, 'total': cover_total(year, level)}


def ref(leaf):
    return f"Q{leaf['q']}({leaf['letter']})" + (f"({leaf['roman']})" if leaf['roman'] else '')


if __name__ == '__main__':
    s = summary(int(sys.argv[1]))
    print(len(s['questions']), 'questions,', len(s['leaves']), 'parts, cover total', s['total'])
    for leaf in s['leaves']:
        print(f"{ref(leaf)} p{leaf['page']}: {leaf['text'][:100]}")
    for leaf in s['examples']:
        print(f"example, not an ask: {ref(leaf)} p{leaf['page']}: {leaf['text'][:80]}")
