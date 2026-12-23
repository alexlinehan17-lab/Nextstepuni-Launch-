#!/usr/bin/env python3
"""Junior Cycle Jewish Studies: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_jewish_studies_cards.py 2023 [--check]

The paper is one Common Level booklet, Questions 1-15 in three sections of 120 marks. The scheme marks most parts
on a grid of bands (Excellent to Weak) and three rows (Relevance, Use of skill(s), Factual Accuracy), under the
part's own marking criteria and points of reference. Such a part becomes a grid card (kind "rubric"): one graded
criterion per answer the scheme marks ("5 Marks x2" is two; 2023 Q1's "7 marks x3 + 9 marks" is four, on the
grid's two rows of marks), its guidance the scheme's criteria, examples and notes, its bands the grid's columns.
A part the scheme marks by its right answers (a tick box, a match, an order of events, finished sentences, "name
one") becomes a question card whose rows are those answers, lifted from the scheme.

This reader began as a copy of jc_religious_education_cards.py, whose scheme is set out the same way, and still
reads every layout that one reads: a comment that names a year without naming Jewish Studies describes that year's
Religious Education scheme.

The sitting file (jc-jewish-studies-sittings/<year>.json) says which printed parts share a card and why, the
card's question lines and sources, and where it is filed in the Topic Atlas. Everything the scheme says is read
here from the scheme itself: the part's marks, its criteria and examples (the scheme's .md), and its grid (the
PDF's table lines, read cell by cell). Nothing in the sitting file is trusted: every question line is looked for
in the paper's own text, every scheme part is used once, and the marks must add up per question to the scheme's
parts and in all to the scheme's section totals.

The grid's text in the .md is one reading of the whole table row after row, which no band's line can be traced
in. So this script also writes, under each grid's page in the .md, a reading of the grid column by column (read
from the table's cells, between the two marker lines below); the build traces each band's lines there. It is
rewritten on every run; --check refuses a stale one.

Writes scripts/markbank/authored/jc-jewish-studies.json (the sitting's cards replaced), the Topic Atlas filings
for the cards the deck build kept, and the sitting's entries in the Paper Trail topic tags (the English and the
Irish paper). Run it again after build-deck.mjs so the filings follow the built deck.
"""
import json
import os
import re
import sys

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_census  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SUBJECT = 'jc-jewish-studies'
DECK = os.path.join(ROOT, f'scripts/markbank/authored/{SUBJECT}.json')
FILINGS = os.path.join(ROOT, f'scripts/atlas-model/filings/{SUBJECT}.json')
TAGS = os.path.join(ROOT, f'scripts/paper-trail/topic-tags/tags/{SUBJECT}.json')
BUILT = os.path.join(ROOT, f'components/MarkBank/cards/{SUBJECT}/common.ts')
SITTINGS = os.path.join(HERE, f'{SUBJECT}-sittings')
FILEID = {'ev': 'JC565CLP000EV', 'iv': 'JC565CLP000IV'}
PAGE_W, PAGE_H = 595.28, 841.89
FOOTER_Y = 775
ATTRIBUTION = 'As printed in the SEC Junior Cycle Jewish Studies {year} Common Level paper — © State Examinations Commission.'
NOTE = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The pictures this question asks about, as the examination printed them.',
}
GRID_OPEN = '[The marking grid above, read column by column along its table lines]'
GRID_CLOSE = '[End of the marking grid]'
# A scheme part's heading: "Question 1(a) 6 marks X 2", "Question 1b 14 Marks", "Question 11 7 marks x 2"; 2025
# gives the whole and then the split, on the heading ("Question 4 (a) 10 marks 5M x 2") or on the line under it
# ("Question 3 (a) 14 marks" then "7Mx2").
# 2022 puts a colon after the word on three headings: "Question: 2 (a) 4 Marks x4".
PART_HEAD = re.compile(r'^Question:?\s*(\d+)\s*\(?([a-z])?\)?\s+(\d+)\s*marks?(?:\s*x\s*(\d+))?(?:\s+(\d+)M\s*x\s*(\d+))?(?:\s*\((\d+)\s*(?:M|marks?)\s*x\s*(\d+)\))?\s*$', re.I)
# 2022 prints one part's two answers as a sum ("Question 2 10 + 16 marks"), each with its own row of marks on one grid.
# Jewish Studies 2023 Q1 prints four answers on one grid with two rows of marks: "7 marks x3 + 9 marks".
MIXED_HEAD = re.compile(r'^Question (\d+)\s+(\d+)\s*marks?\s*x\s*(\d+)\s*\+\s*(\d+)\s*marks?\s*$', re.I)
PLUS_HEAD = re.compile(r'^Question (\d+)\s+(\d+)\s*\+\s*(\d+)\s*marks?\s*$', re.I)
# 2022 prints the part's letter on the line under its heading ("Question 2 18 marks" then "(b) Give one ...").
LETTER_LINE = re.compile(r'^\(([a-z])\)(?:\s|$)')
RELIGIONS = r'(?:Buddhism|Christianity|Hinduism|Islam|Judaism)'
# 2022 prints a matching part's answers as lettered lines ("A Bodh Gaya – Buddhism") under its criteria, or as the
# rows of a two-column table under a header line ("Religious Beliefs Religions", then "Moksha Hinduism").
LETTERED = re.compile(rf'^[A-E] \S.* ?[–−-] ?{RELIGIONS}$')
TABLE_HEAD = re.compile(r'^[A-Z][a-z]+(?: [A-Z][a-z]+)* Religions$')
TABLE_ROW = re.compile(rf'^(\S.*?) ({RELIGIONS})$')
CRITERIA_HEAD = re.compile(r'^Marking criteria and', re.I)
# Jewish Studies 2023 prints the part's number in the header row ("Q 2 (a) EXCELLENT ...", "Q15 (d) EXCELLENT ...").
GRID_HEADER = re.compile(r'^Q\s*(?:\d+\s*(?:\(?[a-z]\)?\s*)?)?EXCELLENT\b')
# The grid's own label for its part, in its first cell: "Q 1", "Q 2 (a)", "Q15 (d)".
GRID_Q = re.compile(r'^Q\s*(\d+)\s*(?:\(?([a-z])\)?)?$')
SPLIT_LINE = re.compile(r'^(\d+)\s*M\s*x\s*(\d+)$', re.I)
SECTION_TOTAL = re.compile(r'^Section [ABC] Total: \d+ marks')
# The line of a card's question that asks (its concept is named from it, not from the scene-setting line before it).
ASKS = re.compile(r'(\([a-z]+\) )?(State|Describe|Discuss|Examine|Explain|Name|Outline|Suggest|Match|Tick|Using|From your reading)\b')
SKILL = 'Use of skill(s)'
ROWS = ('Relevance', SKILL, 'Factual Accuracy')
PRACTICE_ONE = ('The scheme marks this answer by impression: place your whole answer in one band of the grid it prints. '
                'Its points of reference are examples of what can earn credit, not a checklist.')
PRACTICE_TAIL = 'Its points of reference are examples of what can earn credit, not a checklist.'
NUMBER = {2: 'two', 3: 'three', 4: 'four', 5: 'five'}
PRACTICE_ROW_ANSWERS = ('The scheme marks each of your {n} answers by impression on the grid it prints, once for each: {rows}. '
                        'Place each answer in one band of its row. Its points of reference are examples of what can earn '
                        'credit, not a checklist.')
PRACTICE_SENTENCES = ('The scheme marks each sentence you finish on the grid it prints, once for each sentence: place '
                      'each one in one band of the grid. The sentence the paper completes as an example earns nothing.')
PRACTICE_ROWS = ('The scheme marks this answer by impression on one grid that prints {n} rows of marks, {marks}, under the '
                 'same bands ({skill}): place your answer in one band on each row. Its points of reference are examples '
                 'of what can earn credit, not a checklist.')
PRACTICE_TWO = ('The scheme marks each of your two answers by impression on the grid it prints, once for each: place '
                'your first answer in one band of the first grid and your second in one band of the second. Its points '
                'of reference are examples of what can earn credit, not a checklist.')
# 2022 Q6 and Q11(b) print "6 Marks x5": five answers, five grids (the desk, 23 Dec 07:56: the note must say five).
PRACTICE_MANY = ('The scheme marks each of your {n} answers by impression on the grid it prints, once for each: place '
                 'your first answer in one band of the first grid, your second in one band of the second, and so on '
                 'to the {nth}. Its points of reference are examples of what can earn credit, not a checklist.')
NTH = {3: 'third', 4: 'fourth', 5: 'fifth'}
# A column of the scheme's grid that prints a dash for this question, not a mark, is left off the card: say so
# (2023 Q10(d)'s GOOD column; the desk, 23 Dec 06:27).
PRACTICE_NO_COLUMN = 'The scheme’s {label} column gives no mark for this question, so it is not shown.'


def norm(text):
    """schemeText.mjs normalise(): the same characters survive on both sides."""
    text = text.lower()
    text = re.sub(r'[‐-―−]', '-', text)
    return re.sub(r'[^a-z0-9Ā-ſЀ-ӿ]+', '', text)


def fold(text):
    # The paper's tick box is a symbol-font glyph (U+F050) that reads as nothing: it is a tick.
    return re.sub(r'[\s\u00a0]+', ' ', text.replace('\uf050', '✓')).strip()


def paper_path(year):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-cl-paper.pdf')


def scheme_pdf(year):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf')


def scheme_md(year):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')


def topics():
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    ids = set(re.findall(rf'"id": "({SUBJECT}-\d+-\d+)"', src))
    return sorted(ids, key=lambda t: [int(x) for x in t.split('-')[3:]])


def paper_form(year):
    with fitz.open(paper_path(year)) as doc:
        lines = []
        for page in doc:
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    if line['bbox'][1] < FOOTER_Y:
                        lines.append(fold(''.join(s['text'] for s in line['spans'])))
    return norm(''.join(lines))


def leaves(year):
    """The printed parts the census reads: (q, "a" | "a-i" | "")."""
    keys = paper_census.census_merged(SUBJECT, year, 'cl')[1].keys()
    parents = {(q, a) for (q, a, r) in keys if r}
    out = set()
    for q, a, r in keys:
        if r is None and (q, a) in parents:
            continue
        out.add((int(q), '-'.join(x for x in (a, r) if x)))
    return out


# ---------------------------------------------------------------------------------------------------- the grids

def cell(text):
    # A word broken by a narrow cell with no hyphen (2024 p.6 prints "inadequat" over "e evidence") joins up: a line
    # that starts with one lowercase letter (never the word "a") after a line ending in one is the same word.
    text = re.sub(r'(?<=[a-z])\n(?=[b-z](?:[ \n]|$))', '', text or '')
    return re.sub(r'\s+', ' ', text.replace('\n', ' ')).strip()


def marks_of(text):
    """A grid column's marks: "6 - 5" is 5 and 6, "4" is 4, "-" gives none (a column that carries no mark)."""
    text = cell(text)
    if re.fullmatch(r'[-–−]', text):
        return None
    m = re.fullmatch(r'(\d+)\s*[-–−]\s*(\d+)', text)
    if m:
        a, b = sorted((int(m[1]), int(m[2])))
        return list(range(a, b + 1))
    if re.fullmatch(r'\d+', text):
        return [int(text)]
    raise ValueError(f'grid marks cell {text!r}')


def marks_row(texts):
    """A grid's row of marks. 2022 Q1 prints its row with the numbers between its bands lost ("14 −", "− 12 −",
    "− 10 −", "− 7 −", "6 – 4", "− 3 −", "2 − 0"): a number with a dash hanging off it is read as running down to
    one above the next band's top (14–13, 12–11, 10–8, 7, ...); the build checks that reading against the scheme's
    other grids of the same marks. Returns the marks and whether any cell was so read."""
    hang = [bool(re.fullmatch(r'[-–−]\s*\d+(?:\s*[-–−])?|\d+\s*[-–−]', cell(t))) for t in texts]
    if not any(hang):
        return [marks_of(t) for t in texts], False
    tops = [int(re.search(r'\d+', cell(t))[0]) if h else None for t, h in zip(texts, hang)]
    out = [None if h else marks_of(t) for t, h in zip(texts, hang)]
    for i, h in enumerate(hang):
        if h:
            nxt = next((tops[j] if tops[j] is not None else max(out[j]) for j in range(i + 1, len(texts))
                        if tops[j] is not None or out[j]), -1)
            out[i] = list(range(nxt + 1, tops[i] + 1))
    return out, True


def grids(year):
    """Every marking grid in the scheme, in reading order, read along its table lines."""
    out = []
    with fitz.open(scheme_pdf(year)) as doc:
        # A table's text is read as soon as it is found: PyMuPDF reads it from the page it last searched.
        found = []
        for pno, page in enumerate(doc, start=1):
            words = page.get_text('words')
            found += [(pno, t, t.extract(), words) for t in page.find_tables(strategy='lines_strict').tables]
        for n, (pno, t, rows, words) in enumerate(found):
            # Each row of marks with the table it sits in and that page's words.
            marks_at = [(t.rows[r], rows[r], words) for r in range(5, len(rows))]
            nxt = found[n + 1] if n + 1 < len(found) else None
            if (len(rows) == 5 and nxt and nxt[0] == pno + 1 and len(nxt[1].rows) == 1
                    and re.match(r'\d+ marks', cell(nxt[2][0][0]), re.I)):
                # Jewish Studies 2023 Q9(b): the grid runs over the page break and its row of marks is the first
                # table on the next page. It is this grid's only if its columns stand where this grid's do.
                cont = nxt[1].rows[0]
                mine, theirs = t.rows[1].cells[1:], [c for c in cont.cells[1:] if c]
                if len(mine) == len(theirs) and all(abs(a[0] - b[0]) <= 1.5 and abs(a[2] - b[2]) <= 1.5
                                                    for a, b in zip(mine, theirs)):
                    marks_at = [(cont, nxt[2][0], nxt[3])]
                    rows = rows + [nxt[2][0]]
            # 2022 Q2(a) prints two rows of marks ("10 marks +", "16 marks") under the one grid.
            if len(rows) not in (6, 7) or not all(re.match(r'\d+ marks', cell(r[0]), re.I) for r in rows[5:]):
                continue
            if True:
                top = t.rows[0].bbox
                cols = []
                marks_by_row = []
                for mrow, mtext, mwords in marks_at:
                    texts = []
                    for i, c in enumerate(t.rows[1].cells[1:], start=1):
                        m5 = mrow.cells[i]
                        if m5 and abs(m5[0] - c[0]) <= 1 and abs(m5[2] - c[2]) <= 1:
                            texts.append(mtext[i])
                            continue
                        # The marks row has no line between two columns (2024's two WEAK columns): each
                        # column's marks are the words under it, the dash printed between the two dropped.
                        y0, y1 = mrow.bbox[1], mrow.bbox[3]
                        mw = [w for w in mwords if c[0] - 1 <= (w[0] + w[2]) / 2 <= c[2] + 1
                              and y0 - 1 <= (w[1] + w[3]) / 2 <= y1 + 1]
                        text = ' '.join(w[4] for w in sorted(mw, key=lambda w: w[0]))
                        if re.search(r'\d', text):
                            text = re.sub(r'^[-–−\s]+|[-–−\s]+$', '', text)
                        texts.append(text)
                    marks_by_row.append(marks_row(texts))
                for i, c in enumerate(t.rows[1].cells[1:], start=1):
                    # The header row's labels sit in merged cells: a label is the words over its own column.
                    ws = [w for w in words if c[0] - 1 <= (w[0] + w[2]) / 2 <= c[2] + 1
                          and top[1] - 1 <= (w[1] + w[3]) / 2 < t.rows[1].bbox[1]]
                    if not ws:
                        # One label printed over two columns (2024's WEAK over its two kinds of evidence):
                        # each column takes the label of the header cell above it.
                        over = next(h for h in t.rows[0].cells if h and h[0] - 1 <= (c[0] + c[2]) / 2 <= h[2] + 1)
                        ws = [w for w in words if over[0] - 1 <= (w[0] + w[2]) / 2 <= over[2] + 1
                              and top[1] - 1 <= (w[1] + w[3]) / 2 < t.rows[1].bbox[1]]
                    label = ' '.join(w[4] for w in sorted(ws, key=lambda w: (round(w[1]), w[0])))
                    col = {'label': label, 'marks': marks_by_row[0][0][i - 1],
                           'cells': [cell(rows[r][i]) for r in range(1, 5)]}
                    if len(marks_by_row) > 1:
                        col['marksRows'] = [mr[i - 1] for mr, _ in marks_by_row]
                    cols.append(col)
                heads = [cell(r[0]) for r in rows]
                printed = GRID_Q.match(heads[0])
                if printed and heads[1]:
                    # Jewish Studies prints the part's number there ("Q 2 (a)"): the grid's own word on whose it is.
                    heads[0], heads[1] = heads[1], ''
                elif heads[0] == 'Q' and heads[1]:
                    # 2024 prints "Q" over the grid's first column and its "Evidence of ..." label one row down.
                    heads[0], heads[1] = heads[1], ''
                m = re.match(r'(\d+) marks(?:\s*x\s*(\d+))?', heads[5], re.I)
                assert [h.split(' –')[0].split(' -')[0] for h in heads[2:5]][0] == 'Relevance', heads
                g = {'page': pno, 'y': top[1], 'head': heads[0], 'rows': heads[2:5], 'cols': cols,
                     'top': int(m[1]), 'times': int(m[2] or 1), 'counted': bool(m[2])}
                if printed:
                    g['printed'] = printed[1] + (printed[2] or '')
                if len(marks_by_row) > 1:
                    g['tops'] = [int(re.match(r'\d+', h)[0]) for h in heads[5:]]
                    # Jewish Studies 2023 Q1 counts a row's answers on the row ("7 Marks x3", then "9 Marks").
                    g['rowTimes'] = [int((re.search(r'x\s*(\d+)', h, re.I) or [0, 1])[1]) for h in heads[5:]]
                    g['top'] = sum(t * n for t, n in zip(g['tops'], g['rowTimes']))
                    g['times'], g['counted'] = 1, False
                if any(hung for _, hung in marks_by_row):
                    g['hung'] = True
                out.append(g)
    return out


def grid_reading(g):
    lines = [GRID_OPEN, g['head'], g['rows'][1]]
    for col in g['cols']:
        lines.append(col['label'])
        lines += band_lines(col)
    return lines + [GRID_CLOSE]


def band_lines(col):
    evidence, *rows = col['cells']
    return [evidence] + [f'{name}: {text}' for name, text in zip(ROWS, rows)]


def md_with_readings(year, gs):
    """The scheme's .md with each page's grid readings (re)written at the end of that page's text."""
    md = open(scheme_md(year)).read()
    md = re.sub(rf'\n{re.escape(GRID_OPEN)}\n.*?\n{re.escape(GRID_CLOSE)}(?=\n)', '', md, flags=re.S)
    parts = re.split(r'(?=^## Page \d+\s*$)', md, flags=re.M)
    out = []
    for chunk in parts:
        m = re.match(r'## Page (\d+)', chunk)
        mine = [g for g in gs if m and g['page'] == int(m[1])]
        if mine:
            body = chunk.rstrip('\n')
            for g in mine:
                body += '\n' + '\n'.join(grid_reading(g))
            chunk = body + chunk[len(chunk.rstrip('\n')):]
        out.append(chunk)
    return ''.join(out)


# ---------------------------------------------------------------------------------------------------- the scheme

def join(lines):
    out = ''
    for line in lines:
        out = out + line if not out or out.endswith(('‐', '-')) and not out.endswith(' -') else out + ' ' + line
    return out


def split(part, each, times):
    if each * times != part['marks']:
        raise ValueError(f"part heading {part['head']!r}: {each} x {times} does not make the whole")
    part['marks'], part['times'] = each, times


def scheme_parts(year):
    """Each part the scheme marks, in order: its marks, its criteria, its examples and its notes, lifted from the
    .md's plain reading of each page (not its column reading, not the grid readings)."""
    md = open(scheme_md(year)).read()
    pages = re.split(r'^## Page (\d+)\s*$', md, flags=re.M)
    parts, cur, state, para = [], None, None, []

    def close():
        nonlocal para
        if cur is not None and para:
            if state == 'criteria' and cur['criteria'] is None:
                cur['criteria'] = join(para)
            elif state == 'criteria':
                # The criteria ran on over a page break (2024 Q13(b)): the next page's words are their own line,
                # so each line still reads in the scheme as printed.
                cur['criteriaMore'].append(join(para))
            elif state == 'bullets':
                cur['bullets'].append(join(para))
            elif state == 'note':
                cur['notes'].append(join(para))
        para = []

    for i in range(1, len(pages), 2):
        pno = int(pages[i])
        body = pages[i + 1].split('<!-- columns -->')[0].split(GRID_OPEN)[0]
        for raw in body.split('\n'):
            s = raw.strip()
            if not s or re.fullmatch(r'\d{1,3}', s):
                continue
            mixed = MIXED_HEAD.match(s)
            if mixed:
                close()
                each, n, last = int(mixed[2]), int(mixed[3]), int(mixed[4])
                cur = {'q': int(mixed[1]), 'letter': '', 'marks': each * n + last, 'times': 1, 'page': pno, 'head': s,
                       'criteriaHead': None, 'criteria': None, 'criteriaMore': [], 'bullets': [], 'notes': [],
                       'rowMarks': [each, last], 'rowTimes': [n, 1]}
                parts.append(cur)
                state = 'ask'
                continue
            plus = PLUS_HEAD.match(s)
            if plus:
                close()
                cur = {'q': int(plus[1]), 'letter': '', 'marks': int(plus[2]) + int(plus[3]), 'times': 1,
                       'page': pno, 'head': s, 'criteriaHead': None, 'criteria': None, 'criteriaMore': [], 'bullets': [],
                       'notes': [], 'rowMarks': [int(plus[2]), int(plus[3])], 'letterNext': True}
                parts.append(cur)
                state = 'ask'
                continue
            head = PART_HEAD.match(s)
            if head:
                close()
                cur = {'q': int(head[1]), 'letter': head[2] or '', 'marks': int(head[3]), 'times': int(head[4] or 1),
                       'page': pno, 'head': s, 'criteriaHead': None, 'criteria': None, 'criteriaMore': [], 'bullets': [],
                       'notes': []}
                if head[5]:
                    split(cur, int(head[5]), int(head[6]))
                if head[7]:
                    # 2023 prints the split in brackets on the heading line: "18 marks (9 marks x2)", "8 marks (2Mx4)".
                    split(cur, int(head[7]), int(head[8]))
                if not head[2]:
                    cur['letterNext'] = True
                parts.append(cur)
                state = 'ask'
                continue
            if cur is not None and cur.pop('letterNext', False):
                letter = LETTER_LINE.match(s)
                if letter:
                    cur['letter'] = letter[1]
            split_line = SPLIT_LINE.match(s) if state == 'ask' and cur['times'] == 1 and not cur['criteriaHead'] else None
            if split_line:
                split(cur, int(split_line[1]), int(split_line[2]))
                cur['head'] += ' ' + s
                continue
            if cur is None or state == 'done':
                continue
            # 2024 prints the grid's header row ("Q EXCELLENT VERY GOOD ...") above its "Evidence of" line.
            if s.startswith('Evidence of') or SECTION_TOTAL.match(s) or s.startswith('Coimisiún') or GRID_HEADER.match(s):
                close()
                state = 'done'
            elif state == 'ask' and CRITERIA_HEAD.match(s):
                cur['criteriaHead'] = s
                state = 'criteria'
            elif state == 'ask' and s.startswith('An excellent answer'):
                # 2023 Q15(a) prints its criteria with no "Marking criteria" line above them.
                state = 'criteria'
                para = [s]
            elif state == 'ask':
                continue
            elif s.startswith('Code MC'):
                close()
                state = 'code'
            elif state == 'code':
                if s.startswith('Note:'):
                    state = 'note'
                    para = [s]
            elif state in ('criteria', 'bullets') and LETTERED.match(s):
                close()
                state = 'bullets'
                para = ['• ' + s]
            elif state == 'criteria' and TABLE_HEAD.match(s):
                close()
                state = 'table'
            elif state == 'table' and TABLE_ROW.match(s):
                row = TABLE_ROW.match(s)
                cur['bullets'].append(f'• {row[1]} – {row[2]}')
            elif state in ('criteria', 'bullets') and re.match(r'\d\. [A-Z]', s):
                # Jewish Studies 2023 Q6(a) prints its order of events as numbered lines ("1. Noah builds an Ark (F)").
                close()
                state = 'bullets'
                para = ['• ' + s]
            elif s.startswith('•') or s == 'Etc.':
                close()
                state = 'bullets'
                para = [s]
            elif s.startswith('Note:'):
                close()
                state = 'note'
                para = [s]
            else:
                para.append(s)
        close()
    for p in parts:
        p['key'] = f"{p['q']}{p['letter']}"
        # 2024 prints a matching part's answers inside its criteria ("... i.e. A − Nirvana to Hinduism; B − ...")
        # where 2025 and 2026 print them as bullets: the list is split at its semicolons into the same bullets.
        # Q13(b) prints the list at the top of the next page, its own line there.
        more = p.pop('criteriaMore')
        m = re.match(r'(.* i\.e\.) ([A-E] ?[−–-] ?.*)$', p['criteria'] or '')
        listed = m[2] if m else (re.match(r'i\.e\. ([A-E] ?[−–-] ?.*)$', more[0]) or [None, None])[1] if more else None
        if listed and not p['bullets']:
            if m:
                p['criteria'] = m[1]
            else:
                more.pop(0)
            p['bullets'] = ['• ' + b.strip().rstrip('.') for b in listed.split(';')]
        if more:
            raise ValueError(f'part {p["key"]}: criteria run on over a page break: {more[0][:60]}')
    return parts


def section_total(year):
    """The paper's marks: the scheme prints no total, only each section's ("Section A Total: 120 marks")."""
    md = open(scheme_md(year)).read()
    return sum(int(x) for x in dict(re.findall(r'^Section ([ABC]) Total: (\d+) marks', md, re.M)).values())


# ---------------------------------------------------------------------------------------------------- cards

def slug(text, words=6):
    stop = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'by', 'for', 'what', 'why', 'is', 'are', 'was', 'were',
            'one', 'two', 'three', 'four', 'six', 'which', 'this', 'you', 'your', 'from', 'on', 'that', 'how', 'with',
            'according', 'give', 'name', 'explain', 'describe', 'use', 'following', 'its', 'his', 'her', 'evidence',
            'above', 'below', 'state', 'outline', 'suggest', 'examine', 'using', 'examples', 'example', 'could', 'be'}
    kept = [w for w in re.findall(r'[a-z0-9]+', text.lower().replace('’', '')) if w not in stop]
    return '-'.join(kept[:words])


def source_material(year, src):
    regions = []
    for box in src.get('boxes') or [src['box']]:
        # A box is [x0, y0, x1, y1] on the source's page, or {"p": page, "box": [...]} on a page of its own.
        page, box = (box['p'], box['box']) if isinstance(box, dict) else (src['p'], box)
        x0, y0, x1, y1 = box
        region = {'p': page, 'r': [round(x0 / PAGE_W, 3), round(y0 / PAGE_H, 3), round(x1 / PAGE_W, 3), round(y1 / PAGE_H, 3)]}
        # Print inside the box that belongs to the question, not the source (its heading, a part's label, the
        # instruction above an account): left blank, as paper, so the box can take in the whole picture or shading.
        holes = [h for h in src.get('holes', []) if x0 <= h[0] and y0 <= h[1] and h[2] <= x1 and h[3] <= y1]
        if holes:
            region['h'] = [[round(h[0] / PAGE_W, 3), round(h[1] / PAGE_H, 3), round(h[2] / PAGE_W, 3), round(h[3] / PAGE_H, 3)] for h in holes]
        regions.append(region)
    out = {'kind': src['kind'], 'label': src['label'], 'title': src['title'], 'pages': sorted({r['p'] for r in regions}),
           'regions': regions,
           'attribution': ATTRIBUTION.format(year=year), 'presentationNote': NOTE[src['kind']]}
    if src.get('inline'):
        # Drawn on the card under the question: the box of words the sentences are finished from.
        out = {'kind': out['kind'], 'displayInline': True, **{k: v for k, v in out.items() if k != 'kind'}}
    return out


def paren(p):
    """ "a-i" -> "(a)(i)", "" -> "" """
    return ''.join(f'({x})' for x in p.split('-') if x)


def card_id(year, q, parts):
    if not parts:
        return f'{SUBJECT}-{year}-cl-q{q}'
    if len(parts) > 1 and all('-' in p for p in parts) and len({p.split('-')[0] for p in parts}) == 1:
        return f'{SUBJECT}-{year}-cl-q{q}-{parts[0]}-' + '-'.join(p.split('-')[1] for p in parts[1:])
    return f'{SUBJECT}-{year}-cl-q{q}-' + '-'.join(parts)


def card_ref(year, q, parts):
    if not parts:
        return f'{year} CL Q{q}'
    if len(parts) == 1:
        return f'{year} CL Q{q}{paren(parts[0])}'
    last = parts[-1].split('-')[-1]
    return f'{year} CL Q{q}{paren(parts[0])}–({last})'


def criteria_for(part, grid, sentences=False):
    """One graded criterion per answer the scheme marks on this grid ("x 2" is two), each with the grid's bands;
    the scheme's criteria, examples and notes are the first one's guidance. A part that finishes sentences from a
    box on a grid (2023 Q13(a) "2Mx4") labels each answer with the scheme's own finished sentence, so the student
    knows which mark is for which; the sentences then leave the guidance."""
    if grid.get('tops'):
        return rows_criteria(part, grid)
    labels = [grid['head']] * part['times']
    if sentences:
        labels = [re.sub(r'^•\s*', '', b) for b in part['bullets']]
        guidance = [part['criteriaHead'], part['criteria']] + part['notes'] + [grid['rows'][1]]
    else:
        guidance = [part['criteriaHead'], part['criteria']] + part['bullets'] + part['notes'] + [grid['rows'][1]]
    guidance = [g for g in guidance if g]
    bands = [{'label': col['label'], 'marks': col['marks'], 'guidance': band_lines(col)}
             for col in grid['cols'] if col['marks'] is not None]
    base = (part['letter'] + '-' if part['letter'] else '') + slug(grid['head'], 4)
    out = []
    for n in range(1, part['times'] + 1):
        out.append({'id': f'{base}-{n}' if part['times'] > 1 else base, 'label': labels[n - 1], 'maxMarks': part['marks'],
                    'permittedMarks': list(range(part['marks'] + 1)), 'guidance': guidance if n == 1 else [],
                    'bands': [dict(b, guidance=list(b['guidance'])) for b in bands]})
    return out


def skills(grid):
    # The skill row names one skill for each row of marks: "Use of skill(s) – identify + account of a reason".
    names = re.split(r'\s*\+\s*', re.split(r'\s+[–-]\s+', grid['rows'][1], maxsplit=1)[1])
    if len(names) != len(grid['tops']):
        raise ValueError(f'grid {grid["head"][:40]!r}: {len(grid["tops"])} rows of marks, skills {names}')
    return names


def rows_criteria(part, grid):
    """A grid with more than one row of marks. 2022 Q2(a) ("10 + 16 marks") gives a row to each skill: one criterion
    for each row, named by the skill the skill row gives in the same order. Jewish Studies 2023 Q1 ("7 marks x3 + 9
    marks") gives the rows to its answers, the four cards in the order the paper prints them: the first three on
    the row of 7 marks, the fourth on the row of 9; each is named by the scheme's own words for it, its bullet up to
    the examples. Each criterion takes its row's marks in the grid's bands."""
    guidance = [g for g in [part['criteriaHead'], part['criteria']] + part['bullets'] + part['notes'] + [grid['rows'][1]] if g]
    base = (part['letter'] + '-' if part['letter'] else '') + slug(grid['head'], 4)
    times = grid.get('rowTimes') or [1] * len(grid['tops'])
    if any(n > 1 for n in times):
        labels = [re.split(r'\s+[-–]\s+', re.sub(r'^•\s*', '', b), maxsplit=1)[0] for b in part['bullets']]
        if len(labels) != sum(times):
            raise ValueError(f'part {part["key"]}: {sum(times)} answers on the grid, {len(labels)} bullets to name them')
        rows = [r for r, n in enumerate(times) for _ in range(n)]
    else:
        labels = [name[0].upper() + name[1:] for name in skills(grid)]
        rows = list(range(len(grid['tops'])))
    out = []
    for k, (label, r) in enumerate(zip(labels, rows), start=1):
        top = grid['tops'][r]
        bands = [{'label': col['label'], 'marks': col['marksRows'][r], 'guidance': band_lines(col)}
                 for col in grid['cols'] if col['marksRows'][r] is not None]
        out.append({'id': f'{base}-{k}', 'label': label, 'maxMarks': top,
                    'permittedMarks': list(range(top + 1)), 'guidance': guidance if k == 1 else [], 'bands': bands})
    return out


def quoted(text):
    """The answers a criteria line quotes ("by correctly ticking 'Mezuzah'", "identifying 'Spain' and 'Hungary'")."""
    # 2022 Q9(a) opens its answer with a right quote ("’True’").
    return re.findall(r"(?:^|(?<=\s))[‘'’]([^‘’']+)[’'](?=[\s.,;]|$)", text or '')


# How "split" answers come apart, each a cell or sentence of the scheme's own table or list:
SPLITS = {
    'letters': r'\s(?=[A-Z] [A-Z])',         # 2022 Q2(a): "E Bimah C Holy Ark B Menorah ..."
    'dash-letters': r'\s(?=[A-Z] – )',      # 2022 Q15(a): "A – Sacredness of human life B – Care for ..."
    'etc': r'(?<=etc\.)\s',                 # 2022 Q4(b): each word with its description, ending "etc."
}


def split_items(spec, part):
    """The answers the scheme prints after the words spec["after"] (and before spec["before"]), parted by
    spec["split"] (none: the one answer, its alternatives with it); "ellipsis" takes each sentence the scheme finishes
    after "…" (2022 Q10(c)). spec["example"] names the paper's own worked example, which the student does not answer."""
    text = part['criteria']
    if text.count(spec['after']) != 1:
        raise ValueError(f'part {part["key"]}: {spec["after"]!r} is not in its criteria once')
    tail = text.split(spec['after'], 1)[1].strip()
    if spec.get('before'):
        if tail.count(spec['before']) != 1:
            raise ValueError(f'part {part["key"]}: {spec["before"]!r} is not in its criteria once')
        tail = tail.split(spec['before'], 1)[0].strip()
    how = spec.get('split')
    if how == 'ellipsis':
        items = re.findall(r'\S.*?… [^\s.]+\.?', tail)
        if ''.join(items).replace(' ', '') != tail.replace(' ', ''):
            raise ValueError(f'part {part["key"]}: the sentences do not make up the list: {items}')
    else:
        items = [i.strip() for i in re.split(SPLITS[how], tail)] if how else [tail]
    if spec.get('example'):
        drop = [i for i in items if i.startswith(spec['example'])]
        if len(drop) != 1:
            raise ValueError(f'part {part["key"]}: the example {spec["example"]!r} is {len(drop)} of {items}')
        items.remove(drop[0])
    return items


def answer_rows(spec, part):
    """A part the scheme marks by its right answers, each a row the student claims with its marks:
    "quoted": the answers the criteria quote (a tick box, "identify which two");
    "listed": the criteria's own list after the words spec["after"], at its semicolons (a match);
    "points": the scheme's bullets or numbered lines, one answer each (finished sentences, an order of events);
    "split":  the scheme's own table or list after spec["after"], cell by cell (split_items);
    "oneOf":  any one of the scheme's examples, its bullets, the list after its "e.g." or its split list (split_items),
              earns the part's marks;
    "match":  any of the scheme's bullets, as many as the part has answers (Religious Education's matching).
    spec["contextUntil"]: the criteria shown with the answers stop after these words, when what follows is the scheme's
    own example table read across its columns (2022 2(a) and 4(b)): the rows carry that table's answers cell by cell."""
    criteria = part['criteria']
    if spec.get('contextUntil'):
        if (criteria or '').count(spec['contextUntil']) != 1:
            raise ValueError(f'part {part["key"]}: {spec["contextUntil"]!r} is not in its criteria once')
        criteria = criteria.split(spec['contextUntil'], 1)[0] + spec['contextUntil']
    context = [x for x in [part['criteriaHead'], criteria] + part['notes'] if x]
    kind = spec.get('answers') or ('match' if spec.get('match') else 'points')
    each, n = part['marks'], part['times']
    if kind in ('match', 'oneOf'):
        if spec.get('after'):
            options = split_items(spec, part)
        elif part['bullets']:
            options = [re.sub(r'^•\s*', '', b) for b in part['bullets'] if b != 'Etc.']
            # "Etc.", the scheme's last bullet, says the list is not closed: it stays with the criteria.
            context += [b for b in part['bullets'] if b == 'Etc.']
        else:
            listed = re.search(r'\be\.g\. (.*?)(?:,? etc\.)?$', part['criteria'])
            options = [o.strip() for o in listed[1].split(',')] if listed else []
        verbatim = spec['match']['verbatim'] if kind == 'match' else part['criteria']
        # The row prints the criteria above its answers: the note under them does not print the sentence again,
        # and the scheme's heading is not left there alone (2023 Q12(b), Q15(b); 2022 Q15(a); the desk, 23 Dec).
        context = [x for x in context if x != verbatim]
        if context == [part['criteriaHead']]:
            context = []
        return [{'id': slug(verbatim, 4), 'kind': 'anyN', 'verbatim': verbatim, 'marks': each * n,
                 'group': {'claimMax': n, 'perOption': each, 'options': options},
                 'contextNote': '\n'.join(context)}]
    if kind == 'quoted':
        answers = quoted(part['criteria'])
    elif kind == 'split':
        answers = split_items(spec, part)
    elif kind == 'listed':
        tail = part['criteria'].split(spec['after'] + ' ', 1)
        answers = [a.strip() for a in tail[1].rstrip('.').split(';')] if len(tail) == 2 else []
    else:
        answers = [re.sub(r'^•\s*', '', b) for b in part['bullets'][spec.get('points', {}).get('skip', 0):]]
    if len(answers) != n:
        raise ValueError(f'part {part["key"]}: {n} answers marked, {len(answers)} read: {answers}')
    rows = []
    for k, text in enumerate(answers, start=1):
        row = {'id': f'{slug(text, 4) or "answer"}-{k}' if n > 1 else slug(text, 4) or 'answer', 'kind': 'point',
               'verbatim': text, 'marks': each}
        if k == 1:
            row['contextNote'] = '\n'.join(context)
        rows.append(row)
    return rows


def practice(spec, used):
    notes = list(spec.get('practice', []))
    graded = [(p, g) for p, g in used if g]
    if len(graded) > 1:
        # A joined card prints one grid per part: say so, and which part's grid is used once for each answer.
        twice = [f"part ({p['letter']})" + "’s " + NUMBER[p['times']] + ' answers' for p, _ in graded if p['times'] > 1]
        notes.append('The scheme marks each part by impression on its own grid'
                     + (', ' + ' and '.join(twice) + ' once each' if twice else '')
                     + ': place each answer in one band of its grid. ' + PRACTICE_TAIL)
    elif graded and any(n > 1 for n in graded[0][1].get('rowTimes', [])):
        g, k, said = graded[0][1], 1, []
        for top, n in zip(g['tops'], g['rowTimes']):
            said.append(f'answer {k} on its row of {top} marks' if n == 1 else f'answers {k} to {k + n - 1} on its row of {top} marks')
            k += n
        notes.append(PRACTICE_ROW_ANSWERS.format(n=NUMBER[k - 1], rows=' and '.join(said)))
    elif graded and graded[0][1].get('tops'):
        g = graded[0][1]
        notes.append(PRACTICE_ROWS.format(n=NUMBER[len(g['tops'])], skill=g['rows'][1],
                                          marks=' and '.join(f'{t} marks' for t in g['tops'])))
    elif graded and spec.get('sentences'):
        notes.append(PRACTICE_SENTENCES)
    elif graded:
        times = graded[0][0]['times']
        notes.append(PRACTICE_ONE if times == 1 else PRACTICE_TWO if times == 2
                     else PRACTICE_MANY.format(n=NUMBER[times], nth=NTH[times]))
    for _, g in graded:
        for col in g['cols']:
            if col['marks'] is None and all(m is None for m in col.get('marksRows') or [None]):
                notes.append(PRACTICE_NO_COLUMN.format(label=col['label']))
    return notes


def build(year):
    sit = json.load(open(os.path.join(SITTINGS, f'{year}.json')))
    printed = leaves(year)
    pform = paper_form(year)
    parts = scheme_parts(year)
    gs = grids(year)
    by_key = {p['key']: p for p in parts}
    refusals = []
    if len(by_key) != len(parts):
        refusals.append('the scheme names a part twice')
    # Each grid belongs to the last part heading before it: on its page, above it (2024 prints a part's grid on the
    # page that opens with the next part's heading, below that heading's own text).
    with fitz.open(scheme_pdf(year)) as doc:
        for p in parts:
            # The heading's words in order ("Question 5 (b)", "Question 1b", "Question 9"), its marks wherever they sit.
            want = re.match(r'(Question:? ?\d+\s*(?:\(?[a-z]\)?)?)\s+\d+(?:\s*\+\s*\d+)?\s*marks', p['head'], re.I)[1].split()
            ws = [w[4] for w in doc[p['page'] - 1].get_text('words')]
            ys = [w[1] for w in doc[p['page'] - 1].get_text('words')]
            hits = [ys[i] for i in range(len(ws) - len(want) + 1) if ws[i:i + len(want)] == want
                    and (i + len(want) == len(ws) or not re.fullmatch(r'\(?[a-z]\)?', ws[i + len(want)]))]
            if not hits:
                refusals.append(f'part {p["key"]}: heading not found on scheme page {p["page"]}')
            p['y'] = hits[0] if hits else 0
    grid_of = {}
    for g in gs:
        before = [p for p in parts if (p['page'], p['y']) < (g['page'], g['y'])]
        owner = before[-1]['key'] if before else None
        if owner in grid_of:
            refusals.append(f'two grids under part {owner}')
        grid_of[owner] = g
        # A grid that prints no count ("10 marks") is the grid for one answer: 2023 Q5 prints it under a heading of
        # "20 marks (10 marks x2)". A grid that prints a count must agree with the heading's.
        if before and (g['top'] != before[-1]['marks']
                       or (g['times'] != before[-1]['times'] and (g['counted'] or before[-1]['times'] == 1))):
            refusals.append(f'part {owner}: grid marks {g["top"]} x {g["times"]}, heading {before[-1]["head"]}')
        if g.get('printed') and g['printed'] != owner:
            refusals.append(f'the grid printed for Q{g["printed"]} falls under part {owner}')
        if before and g.get('rowTimes') and g['rowTimes'] != before[-1].get('rowTimes', [1] * len(g['tops'])):
            refusals.append(f'part {owner}: grid answers a row {g["rowTimes"]}, heading {before[-1]["head"]}')
        if before and g.get('tops') and g['tops'] != before[-1].get('rowMarks'):
            refusals.append(f'part {owner}: grid rows of marks {g["tops"]}, heading {before[-1]["head"]}')
        for r, top in enumerate(g.get('tops') or [g['top']]):
            covered = sorted(m for c in g['cols'] for m in (c['marksRows'][r] if 'marksRows' in c else c['marks']) or [])
            if covered != list(range(top + 1)):
                refusals.append(f'part {owner}: grid bands cover {covered}')
        if g.get('hung'):
            # A row read across lost numbers must read as the scheme's other grids of the same marks print theirs.
            mine = [c['marks'] for c in g['cols']]
            others = [[c['marks'] for c in o['cols']] for o in gs if o is not g and o['top'] == g['top'] and not o.get('hung')]
            if not others or any(o != mine for o in others):
                refusals.append(f'part {owner}: grid marks read as {mine}, the other {g["top"]}-mark grids {others}')
    known = set(topics())
    cards, seen, used_parts, per_q = [], [], [], {}
    for spec in sit['cards']:
        q, cparts = spec['q'], spec['parts']
        cid, ref = card_id(year, q, cparts), card_ref(year, q, cparts)
        for p in cparts or ['']:
            if (q, p) not in printed:
                refusals.append(f'{cid}: Q{q}{paren(p)} is not a printed part')
            seen.append((q, p))
        qtext = '\n'.join(spec['text'])
        for line in spec['text']:
            if not norm(line) or norm(line) not in pform:
                refusals.append(f'{cid}: not in the paper: {line[:90]}')
        used = []
        for key in spec['scheme']:
            if key not in by_key:
                refusals.append(f'{cid}: the scheme has no part {key}')
                continue
            used_parts.append(key)
            part = by_key[key]
            if part['q'] != q:
                refusals.append(f'{cid}: scheme part {key} is not Q{q}')
            if not part['criteria']:
                refusals.append(f'{cid}: part {key} has no marking criteria')
            if spec.get('sentences') and len(part['bullets']) != part['times']:
                refusals.append(f'{cid}: part {key} marks {part["times"]} sentences, the scheme finishes {len(part["bullets"])}')
            used.append((part, grid_of.get(key)))
        graded = [g for _, g in used if g]
        if graded and len(graded) != len(used):
            refusals.append(f'{cid}: a card mixes graded and listed parts')
        total = sum(p['marks'] * p['times'] for p, _ in used)
        per_q[q] = per_q.get(q, 0) + total
        for t in [spec['topic']] + spec.get('also', []):
            if t not in known:
                refusals.append(f'{cid}: unknown topic {t}')
        ask = next((l for l in spec['text'] if ASKS.match(l)), spec['text'][0])
        card = {'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': 'common', 'section': f'Q{q}', 'questionRef': ref,
                'topicId': spec['topic'], 'conceptId': f'{SUBJECT}-' + (spec.get('concept') or slug(re.sub(r'^\([a-z]+\) ', '', ask))),
                'questionText': qtext}
        if spec.get('choices'):
            # A tick box: its printed options, the last lines of the question as the paper prints them.
            if spec['text'][-len(spec['choices']):] != spec['choices']:
                refusals.append(f'{cid}: the choices are not the last lines of the question')
            card['questionChoices'] = list(spec['choices'])
        # spec["inline"]: the sources this card draws under its question, a box of choices it points at ("the
        # countries listed in the box above"), as Q2(b) draws its table; a source other cards share stays a row there.
        for s in spec.get('inline', []):
            if s not in spec.get('sources', []):
                refusals.append(f'{cid}: inline source {s} is not one of its sources')
        srcs = [source_material(year, dict(sit['questions'][str(q)]['sources'][s], **({'inline': True} if s in spec.get('inline', []) else {})))
                for s in spec.get('sources', [])]
        if srcs:
            card['sourceMaterial'] = srcs[0]
        if len(srcs) > 1:
            card['additionalSourceMaterials'] = srcs[1:]
            # The deck builder writes a marking-grid card with its first source only and drops the rest unseen:
            # a grid card cuts everything it needs into one source (`boxes`) instead.
            if graded:
                refusals.append(f'{cid}: a grid card takes one source; give it one cut in several boxes')
        pages = sorted({p['page'] for p, _ in used} | {g['page'] for _, g in used if g})
        if graded:
            criteria = [c for p, g in used for c in criteria_for(p, g, spec.get('sentences', False))]
            card.update({'kind': 'rubric', 'totalMarks': total,
                         'rubric': {'system': 'french', 'taskRequirements': [], 'criteria': criteria,
                                    'markingGuideNote': '', 'practiceNotes': practice(spec, used)},
                         'schemePages': pages})
        else:
            rows = [r for p, _ in used for r in answer_rows(spec, p)]
            if sum(r['marks'] for r in rows) != total:
                refusals.append(f'{cid}: rows total {sum(r["marks"] for r in rows)}, scheme {total}')
            card.update({'kind': 'question', 'totalMarks': total, 'tariffModel': {'kind': 'fixed'}, 'rows': rows,
                         'schemePages': pages})
            if spec.get('practice'):
                card['practiceNotes'] = list(spec['practice'])
        if spec.get('also'):
            card['additionalTopicIds'] = spec['also']
        gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
        if len(cparts) > 1:
            gates += ['wording-join', 'parts-joined']
        card['qa'] = {'gates': gates, 'humanReviewedBy': 'agent-verified', 'humanReviewedAt': sit['reviewed']}
        cards.append(card)
    missing = sorted(printed - set(seen))
    twice = sorted({k for k in seen if seen.count(k) > 1})
    if missing:
        refusals.append(f'printed parts with no card: {missing}')
    if twice:
        refusals.append(f'parts carded twice: {twice}')
    unused = [k for k in by_key if k not in used_parts]
    if unused or len(used_parts) != len(set(used_parts)):
        refusals.append(f'scheme parts unused {unused} or used twice')
    scheme_q = {}
    for p in parts:
        scheme_q[p['q']] = scheme_q.get(p['q'], 0) + p['marks'] * p['times']
    for q, m in sorted(scheme_q.items()):
        if per_q.get(q) != m:
            refusals.append(f'Q{q}: cards total {per_q.get(q)}, scheme {m}')
    if sum(per_q.values()) != section_total(year):
        refusals.append(f'cards total {sum(per_q.values())}, the scheme\'s sections {section_total(year)}')
    return sit, cards, gs, refusals


def update_tags(year, cards):
    langs = [lang for lang in ('ev', 'iv')
             if os.path.exists(os.path.join(ROOT, f'paper-trail-corpus/exampapers/{year}/{FILEID[lang]}.pdf'))]
    tags = [t for t in json.load(open(TAGS)) if not (t['year'] == year and t['lang'] in langs)]
    for lang in langs:
        entry = {'subjectId': SUBJECT, 'level': 'common', 'lang': lang, 'year': year,
                 'fileid': f'{FILEID[lang]}.pdf', 'paperKey': 'single', 'q': []}
        for q in sorted({int(c['section'][1:]) for c in cards}):
            counts = {}
            for c in cards:
                if c['section'] == f'Q{q}':
                    for t in [c['topicId']] + c.get('additionalTopicIds', []):
                        counts[t] = counts.get(t, 0) + (2 if t == c['topicId'] else 1) * c['totalMarks']
            ranked = sorted(counts, key=lambda t: (-counts[t], t))
            item = {'n': str(q), 'primary': ranked[0]}
            if len(ranked) > 1:
                item['secondary'] = ranked[1]
            entry['q'].append(item)
        tags.append(entry)
    tags.sort(key=lambda t: (t['year'], t['lang']))
    return tags


def update_filings(year, cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': f'curriculum.ts {SUBJECT} outline (Junior Cycle Jewish Studies: the learning outcomes of the specification)',
               'groups': [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': topics()}],
               'asks': {}}
    for group in fil['groups']:
        group['topics'] = topics()
    # File exactly the cards the deck build kept: a card the build dropped is not an ask the Atlas can show.
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k.split('-')[3]) != year}
    for c in cards:
        if c['id'] in built:
            fil['asks'][c['id']] = [[c['topicId']] + c.get('additionalTopicIds', []), 'r1']
    fil['asks'] = dict(sorted(fil['asks'].items()))
    return fil


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def main():
    year = int(sys.argv[1])
    check = '--check' in sys.argv
    sit, cards, gs, refusals = build(year)
    md = md_with_readings(year, gs)
    stale = md != open(scheme_md(year)).read()
    if stale and check:
        refusals.append('the scheme .md lacks the current grid readings: run without --check')
    for r in refusals:
        print('REFUSED', r)
    print(f'{year}: {len(cards)} cards, {sum(c["totalMarks"] for c in cards)} marks, {len(gs)} grids, {len(refusals)} refusals')
    if refusals and not (stale and check and len(refusals) == 1):
        sys.exit(1)
    if check:
        sys.exit(1 if refusals else 0)
    if stale:
        open(scheme_md(year), 'w').write(md)
    old = json.load(open(DECK)) if os.path.exists(DECK) else []
    deck = sorted([c for c in old if c['year'] != year] + cards, key=lambda c: (-c['year'], c['id']))
    for path, obj in ((DECK, deck), (FILINGS, update_filings(year, cards)), (TAGS, update_tags(year, cards))):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            f.write(dump(obj) if path != TAGS else dump(obj).rstrip('\n'))
    print('wrote', *(os.path.relpath(p, ROOT) for p in (DECK, FILINGS, TAGS)), '(and the grid readings)' if stale else '')


if __name__ == '__main__':
    main()
