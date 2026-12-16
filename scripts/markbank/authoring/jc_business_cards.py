#!/usr/bin/env python3
"""Junior Cycle Business Studies: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_business_cards.py 2026 [--check]

The sitting file (jc-business-studies-sittings/<year>.json) says how each printed part
is carded: which parts share a card and why, which pictures go with it, the
scheme's rows for it and where it is filed in the Topic Atlas. Nothing in it is
trusted: every line of a card's question is looked for in the paper's own text,
every row, option and note in the scheme's, a ticked column is read from where
the scheme's tick sits on its page, and the marks must add up per question to
the scheme's totals and to the paper's printed total. The printed parts come
from paper_census.py, so a part with no card, or with two, is refused. A card
that fails any of these is refused and nothing is written.

A part the scheme prices only as a whole ("6m" over a list of points; a Section A
question, which the paper prices by "All questions carry equal marks" under the
section's total) is a questionTotal card on that total with its rows unpriced: a
total is never divided. A form the scheme marks figure by figure is a criterion
row whose parts are the scheme's own printed lines, each on its printed marks.

Writes scripts/markbank/authored/jc-business-studies.json (the sitting's cards replaced),
the Topic Atlas filings for the cards the deck build kept, and the sitting's
entry in the Paper Trail topic tags. Run it again after build-deck.mjs so the
filings follow the built deck.
"""
import hashlib
import json
import os
import re
import sys

import fitz  # PyMuPDF

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_census as C  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SUBJECT = 'jc-business-studies'
FILEID = 'JC042CLP000EV'
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-business-studies.json')
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-business-studies.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-business-studies.json')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-business-studies/common.ts')
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-business-studies.json')
FIGURE_DIR = os.path.join(ROOT, 'public/exam-figures/jc-business-studies/markbank')
SITTINGS = os.path.join(HERE, 'jc-business-studies-sittings')
SEP = ' — '
ATTRIBUTION = 'As printed in the SEC Junior Cycle Business Studies {year} Common Level paper — © State Examinations Commission.'
SCHEME_ATTRIBUTION = 'SEC Junior Cycle Business Studies {year} Common Level marking scheme — © State Examinations Commission.'
NOTE = {
    'source-text': 'The printed material this question is about, exactly as the examination set it.',
    'source-illustration': 'The diagram this question is about, as the examination printed it.',
    'table': 'The table this question works on, exactly as the examination printed it.',
    'form': 'The blank form this question asks you to complete, exactly as the examination printed it.',
    'marking-scheme': 'The marking scheme answers this part with the drawing shown, as printed.',
    'scheme-form': 'The marking scheme\'s completed form for this part, with its marks, as printed.',
    'scheme-working': 'The marking scheme\'s worked answer for this part, with its marks, as printed.',
}
# The scheme's marks column: a price at the end of a line (schemeText.mjs MARKS_COLUMN), and a tariff
# printed inside a line ("correctly 11(1)").
MARKS_COLUMN = re.compile(r'(?<=\S)[ \t]+\d{1,3}[ \t]*$', re.M)
TARIFF = re.compile(r'\b\d{1,2}\(\d{1,2}\)')
# A mark printed inside a line: "5,340 (2m)" (schemeText.mjs INLINE_ASIDE), or a bare "2m" beside a working.
INLINE_ASIDE = re.compile(r'\(\s*\d{1,2}(?:\s*\+\s*\d{1,2})*\s*(?:m|marks?)\s*\)', re.I)
BARE_MARK = re.compile(r'(?<![\w,.])\d{1,2}m\b')
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉', '01234567890123456789')
TICK = ('', '✓')


def norm(text):
    """schemeText.mjs normalise(): the same characters survive on both sides, raised and lowered digits as digits."""
    text = text.replace('', '✓').translate(SUP).lower()
    text = re.sub(r'[‐-―]', '-', text)
    return re.sub(r'[^a-z0-9Ā-ſЀ-ӿ]+', '', text)


def topics():
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    ids = set(re.findall(r'"id": "(jc-business-studies-\d+-\d+)"', src))
    return sorted(ids, key=lambda t: [int(x) for x in t[len(SUBJECT) + 1:].split('-')])


def paper_path(year):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-cl-paper.pdf')


def scheme_pdf(year):
    return os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf')


def paper_forms(year):
    """The paper's text, page by page in the order PyMuPDF reads it, and again block by block sorted top to
    bottom (a stem printed beside its picture is read after the picture's labels)."""
    full, rows = [], []
    with fitz.open(paper_path(year)) as doc:
        for page in doc:
            full.append(norm(page.get_text()))
            blocks = sorted((b for b in page.get_text('blocks') if b[6] == 0), key=lambda b: (round(b[1]), b[0]))
            rows.append(''.join(norm(b[4]) for b in blocks))
    return [''.join(full), ''.join(rows)] + [norm(t) for t in upright_texts(paper_path(year))]


def upright_texts(pdf):
    """A page printed sideways (2025 Q17(a)(i), the analysed cash book, is a landscape page) is read the way it is
    seen, turned upright: its words line by line, and its text blocks top to bottom. Unturned, PyMuPDF reads such a
    page's columns as lines, so neither the paper's words nor the scheme's marked lines are found in order."""
    lines, blocks, cells = [], [], []
    with fitz.open(pdf) as doc:
        for page in doc:
            m = page.rotation_matrix if page.rotation else sideways(page)
            if m is None:
                continue
            words = sorted(((fitz.Rect(w[:4]) * m, w[4]) for w in page.get_text('words')),
                           key=lambda w: ((w[0].y0 + w[0].y1) / 2, w[0].x0))
            rows = []
            for r, t in words:
                if rows and abs(rows[-1][0] - (r.y0 + r.y1) / 2) < 2.5:
                    rows[-1][1].append((r.x0, t))
                else:
                    rows.append([(r.y0 + r.y1) / 2, [(r.x0, t)]])
            lines += [' '.join(t for _, t in sorted(ws)) for _, ws in rows]
            cells += folded(words)
            turned = sorted(((fitz.Rect(b[:4]) * m, b[4]) for b in page.get_text('blocks') if b[6] == 0),
                            key=lambda b: (round(b[0].y0), b[0].x0))
            blocks += [t for _, t in turned]
    return ['\n'.join(lines), '\n'.join(blocks), '\n'.join(cells)]


def folded(words):
    """The same turned words, a cell the table wraps over two lines read whole (2024 Q17(a): "Share / Capital",
    "18,450 / OF"): a line printed close under another, with no date of its own, whose every word sits under a cell
    of the line above, is put back into those cells."""
    rows = []
    for r, t in words:
        y = (r.y0 + r.y1) / 2
        if rows and abs(rows[-1]['y'] - y) < 2.5:
            rows[-1]['w'].append([r.x0, r.x1, t])
        else:
            rows.append({'y': y, 'w': [[r.x0, r.x1, t]]})
    out = []
    for row in rows:
        ws = sorted(row['w'])
        prev = out[-1] if out else None
        if prev and row['y'] - prev['y'] < 13 and not re.match(r'\d{1,2}/\d{1,2}', ws[0][2]):
            cells = []  # the line above in runs of words, each run a cell
            for w in prev['w']:
                if cells and w[0] - cells[-1][-1][1] < 6:
                    cells[-1].append(w)
                else:
                    cells.append([w])
            home = [next((c for c in cells if min(w[1], c[-1][1]) - max(w[0], c[0][0]) > 0), None) for w in ws]
            if all(home):
                for w, c in zip(ws, home):
                    c.append([c[-1][1], c[-1][1], w[2]])
                prev['w'] = [w for c in cells for w in c]
                prev['y'] = row['y']
                continue
        out.append({'y': row['y'], 'w': ws})
    return [' '.join(w[2] for w in r['w']) for r in out]


def sideways(page):
    """A table printed sideways on an upright page (2024 Q17(a), the analysed cash book: the page is not turned, its
    lines run up the page) is turned a quarter clockwise, the way the crop viewer's rotate 90 shows it."""
    dirs = [tuple(round(v) for v in line['dir']) for b in page.get_text('dict')['blocks'] for line in b.get('lines', [])]
    if dirs.count((0, -1)) <= dirs.count((1, 0)):
        return None
    return fitz.Matrix(0, 1, -1, 0, page.rect.height, 0)


def page_size(pdf, p):
    """The page as it is seen (a landscape page is 842 wide): a region's fractions are of this, as the app's crop
    viewer measures them on the page turned by its own rotation."""
    with fitz.open(pdf) as doc:
        return doc[p - 1].rect.width, doc[p - 1].rect.height


def scheme_forms(year):
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    md = re.sub(r'^## Page \d+\s*$', '', md, flags=re.M)
    stripped = MARKS_COLUMN.sub('', md)
    no_lone = '\n'.join(l for l in stripped.split('\n') if not re.fullmatch(r'\s*\d{1,3}\s*', l))
    forms = [md, stripped, no_lone, TARIFF.sub('', no_lone)]
    for text in upright_texts(scheme_pdf(year)):
        forms += [text, MARKS_COLUMN.sub('', text)]
    return [norm(f) for f in forms + [BARE_MARK.sub(' ', INLINE_ASIDE.sub(' ', f)) for f in forms]]


def found(text, forms):
    n = norm(text)
    return bool(n) and any(n in f for f in forms)


def found_interleaved(statement, answer, forms):
    """A matching row whose answer the scheme prints beside a statement it wraps over two lines ("The amount of
    money the seller charges a PRICE consumer for a product or service."): the answer sits at one word boundary of
    the statement, the statement's words otherwise unbroken and in order."""
    words = statement.split()
    if any(found(' '.join(words[:i] + [answer] + words[i:]), forms) for i in range(len(words) + 1)):
        return True
    # or the other way about: an answer wrapped over two lines printed around a one-line statement (2025 Q16(a)(ii)
    # "Pension, interest on saving, rental / Source of income for a retired person: / income")
    said = answer.split()
    return any(found(' '.join(said[:i] + [statement] + said[i:]), forms) for i in range(1, len(said)))


def found_headed(claim, forms):
    """A heading and its answer in one row (the desk, 16 Dec 2026: "Source of income for a retired person: Pension,
    interest on saving, rental income"), where the scheme wraps the answer over two lines beside a one-line heading,
    so its text prints the answer around the heading (2025 Q16(a)(ii))."""
    heading, colon, answer = claim.partition(': ')
    return bool(colon and answer) and found_interleaved(heading + ':', answer, forms)


def found_lines(claim, forms):
    """A row of several printed lines that the scheme does not print together (the desk, 16 Dec 2026, 2026
    Q16(c)(ii): the working, then "Answer: - €1,250 million", the question's own "State whether this is a Surplus or a
    Deficit." and "Deficit"): it traces when every line does, as it did when the later lines were notes."""
    lines = [line for line in claim.split('\n') if line.strip()]
    return len(lines) > 1 and all(found(line, forms) for line in lines)



def found_wrapped(claim, forms):
    """A form's line whose label the scheme wraps over two lines, its figures printed beside the first (2023 Q17(a):
    "P&L balance 31/12/22 / Closing 48,360 1m OF" over "reserves/retained profit/earnings"): the claim, label then
    figures, traces when its figures sit at one word boundary of its label."""
    m = re.match(r'(.*?[^\d\s,.()])\s+([\d(][\d,.()\s]*(?:O\.?F\.?)?)$', claim)
    return bool(m) and found_interleaved(m.group(1), m.group(2).strip(), forms)

def cover_total(year):
    with fitz.open(paper_path(year)) as doc:
        text = ' '.join(doc[0].get_text().split())
    m = re.search(r'(\d{3}) marks', text)
    return int(m.group(1)) if m else None


def leaves(year):
    """The paper's printed parts: census keys with no part beneath them, as part ids ('a', 'b-i', '' for a
    question printed without parts)."""
    parts, _, _ = C.census_merged(SUBJECT, year, 'cl')
    out = {}
    for k in parts:
        # k has a part beneath it when another key agrees with it wherever k is printed and prints more; Section A's
        # "(i)"/"(ii)" have no letter, so a plain prefix test would take Q1(i) for the parent of Q1(ii)
        if any(o != k and all(x is None or x == y for x, y in zip(k, o))
               and sum(y is not None for y in o) > sum(x is not None for x in k) for o in parts):
            continue
        q, letter, roman = k
        out[(int(q), '-'.join(x for x in (letter, roman) if x))] = k
    return out


def frag(part):
    return ''.join(f'({x})' for x in part.split('-')) if part else ''


def question_ref(year, q, parts):
    first, last = parts[0], parts[-1]
    a, b = first.split('-'), last.split('-')
    if a[0] != b[0] and (len(a) == 2 or len(b) == 2):
        # sub-parts under more than one letter: one range per letter ("Q5(a)(i)–(iii), (b)(i)–(ii)"), since a range
        # from (a)(i) to (b)(ii) names only its two ends; a part and a later sub-part are listed apart ("Q18(a),
        # (b)(ii)"), since "(a)–(b)(ii)" would claim (b)(i) too
        groups = {}
        for part in parts:
            groups.setdefault(part.split('-')[0], []).append(part)
        return f'{year} CL Q{q}' + ', '.join(
            frag(g[0]) + (f"–({g[-1].split('-')[1]})" if len(g) > 1 else '') for g in groups.values())
    ref = f'{year} CL Q{q}{frag(first)}'
    if len(parts) > 1:
        ref += '–' + (f'({b[1]})' if len(a) == 2 and len(b) == 2 and a[0] == b[0] else frag(last))
    return ref


def heading_places(words, columns):
    """Every printed place each of a row of column headings could be on a page, as (x-centre, top), with the
    page's printed lines (tick marks left out) and their text."""
    lines = {}
    for w in words:
        if not any(t in w[4] for t in TICK):
            lines.setdefault((w[5], w[6]), []).append(w)
    texts = {key: norm(' '.join(w[4] for w in sorted(ws, key=lambda w: w[0]))) for key, ws in lines.items()}
    # every printed place a heading could be, as (x-centre, top); the question's own sentence can hold the same
    # words ("true or false", "in an ethical manner"), so the heading used is the one nearest above the statement
    cands = {col: [] for col in columns}
    for w in words:
        for col in columns:
            if norm(w[4]) == norm(col):
                cands[col].append(((w[0] + w[2]) / 2, w[1]))
    for col in columns:
        # a heading of several words ("Mainly due to human activity") is matched as a whole printed line
        for key, text in texts.items():
            if ' ' in col and text == norm(col):
                cands[col].append(((min(w[0] for w in lines[key]) + max(w[2] for w in lines[key])) / 2,
                                   min(w[1] for w in lines[key])))
        # a heading printed over two lines of one block, the second under the first ("Increased supply of" over
        # "Apple iPhone 14", 2023 Q18(b)(iv)): the two lines read as one
        for (b1, l1), ws1 in lines.items():
            ws2 = lines.get((b1, l1 + 1))
            if ' ' in col and ws2 and texts[(b1, l1)] + texts[(b1, l1 + 1)] == norm(col) \
                    and abs(min(w[0] for w in ws1) - min(w[0] for w in ws2)) < 20:
                cands[col].append(((min(w[0] for w in ws1 + ws2) + max(w[2] for w in ws1 + ws2)) / 2,
                                   min(w[1] for w in ws1)))
        # the same, where the two lines are printed as two blocks ("Decreased demand for" over "books in New
        # Chapter", 2019 Q16(a)(iv)): the second line lies directly under the first, at the same left edge
        for k1, ws1 in lines.items():
            for k2, ws2 in lines.items():
                if ' ' in col and k1[0] != k2[0] and texts[k1] + texts[k2] == norm(col) \
                        and 0 < min(w[1] for w in ws2) - min(w[1] for w in ws1) < 20 \
                        and abs(min(w[0] for w in ws1) - min(w[0] for w in ws2)) < 20:
                    cands[col].append(((min(w[0] for w in ws1 + ws2) + max(w[2] for w in ws1 + ws2)) / 2,
                                       min(w[1] for w in ws1)))
        # a two-word heading printed one word over the other ("Current" over "Revenue"): a pair stacked on a
        # shared centre
        if len(col.split()) == 2:
            top, bottom = (norm(x) for x in col.split())
            for a in words:
                for b in words:
                    if norm(a[4]) == top and norm(b[4]) == bottom and 0 < b[1] - a[1] < 20 \
                            and abs((a[0] + a[2]) / 2 - (b[0] + b[2]) / 2) < 20:
                        cands[col].append((((a[0] + a[2]) / 2 + (b[0] + b[2]) / 2) / 2, a[1]))
        # headings of several words printed side by side on one line ("Shop Steward Labour Court Trade Union",
        # 2022 Q16(a)(ii)): a run of neighbouring words of the line that reads as the heading
        n = len(col.split())
        if n > 1:
            for key, ws in lines.items():
                ws = sorted(ws, key=lambda w: w[0])
                for i in range(len(ws) - n + 1) if len(ws) > n else ():
                    run = ws[i:i + n]
                    if norm(' '.join(w[4] for w in run)) == norm(col):
                        cands[col].append(((run[0][0] + run[-1][2]) / 2, run[0][1]))
    return lines, texts, cands


def tick_answer(year, spec, statement):
    """The column the scheme ticks for one statement, read from where its tick sits on the scheme page: the
    statement's own printed lines give the row's height, the header word nearest the tick names its column."""
    with fitz.open(scheme_pdf(year)) as doc:
        words = doc[spec['page'] - 1].get_text('words')
    marks = [((w[0] + w[2]) / 2, (w[1] + w[3]) / 2) for w in words if any(t in w[4] for t in TICK)]
    lines, texts, cands = heading_places(words, spec['columns'])
    target = norm(statement)
    # a line of five letters or more inside the statement, or the whole of a short one ("Cash", 2025 Q1)
    hit = [key for key, text in texts.items() if (len(text) >= 5 and text in target) or text == target]
    # a statement's lines share one block: a short wrapped line ("Mercury.") must not pull in another row
    block = max(hit, key=lambda key: len(texts[key]))[0] if hit else None
    ys = []
    for key in hit:
        if key[0] == block:
            ys += [min(w[1] for w in lines[key]), max(w[3] for w in lines[key])]
    if not ys:
        return None
    heads = {}
    for col, cs in cands.items():
        above = [c for c in cs if c[1] < min(ys)]
        if above:
            heads[col] = max(above, key=lambda c: c[1])[0]
    if len(heads) != len(spec['columns']):
        return None
    hits = [min(heads, key=lambda c: abs(heads[c] - x)) for x, y in marks if min(ys) - 4 <= y <= max(ys) + 4]
    if not hits:
        # a tick set high in its row, above the statement's line (2025 Q1): the row is then the band between the
        # table's printed rules nearest above and below the statement
        with fitz.open(scheme_pdf(year)) as doc:
            rules = sorted({r.y0 for r in (fitz.Rect(d['rect']) for d in doc[spec['page'] - 1].get_drawings())
                            if r.height < 2 and r.width > 50})
        top = [y for y in rules if y <= min(ys)]
        bottom = [y for y in rules if y >= max(ys)]
        if top and bottom:
            hits = [min(heads, key=lambda c: abs(heads[c] - x)) for x, y in marks if top[-1] < y < bottom[0]]
    return hits[0] if len(hits) == 1 else None


def under_answer(year, spec, heading):
    """The letter the scheme writes under one of a row of printed headings, read from where it sits (2022 Q10: the
    complaint A, B or C placed under the body it goes to; Q18(a)(i): the definition placed under its principle of
    insurance). The scheme prints the letters in the boxes under the headings, so its text runs every heading and
    then every letter and gives no order to pair them. The heading's place is the one with letters close below it
    (the paper's own lettered list sits above the row); its letter is the one close below it that is nearer to it
    than to any other heading of the row."""
    with fitz.open(scheme_pdf(year)) as doc:
        words = doc[spec['page'] - 1].get_text('words')
    _, _, cands = heading_places(words, spec['columns'])
    letters = [((w[0] + w[2]) / 2, w[1], w[4]) for w in words if w[4] in spec['letters']]

    def below(place):
        return [lt for lt in letters if 0 < lt[1] - place[1] < 60]
    heads = {}
    for col, places in cands.items():
        places = [c for c in places if below(c)]
        if len(places) == 1:
            heads[col] = places[0]
    if len(heads) != len(spec['columns']) or heading not in heads:
        return None
    mine = [lt for lt in below(heads[heading]) if min(heads, key=lambda c: abs(heads[c][0] - lt[0])) == heading]
    return mine[0][2] if len(mine) == 1 else None


def numbered_answers(year, spec):
    """The answers the scheme prints as a numbered list with nothing else ("(i) Need (ii) Want (iii) Need", 2019
    Q15), in printed order: each numeral on its own line, its answer on the next."""
    with fitz.open(scheme_pdf(year)) as doc:
        lines = [l.strip() for l in doc[spec['page'] - 1].get_text().split('\n') if l.strip()]
    return [lines[i + 1] for i, l in enumerate(lines[:-1]) if re.fullmatch(r'\(([ivx]+)\)', l)]


def paper_order(year, spec, statements):
    """Whether the statements are printed on the paper's page in the card's order, top to bottom (the scheme's
    numbered list pairs its answers with the paper's rows by order alone)."""
    with fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/papers/{year}-cl-paper.pdf')) as doc:
        page = doc[spec['paper'] - 1]
        tops = []
        for st in statements:
            hits = [l['bbox'][1] for b in page.get_text('dict')['blocks'] for l in b.get('lines', [])
                    if norm(''.join(sp['text'] for sp in l['spans'])) == norm(st)]
            tops.append(hits[0] if len(hits) == 1 else None)
    return None not in tops and tops == sorted(tops)


def blank_answer(year, spec, statement):
    """The word the scheme writes on a statement's blank, read from where it sits on the scheme page: the
    statement's own printed line holds the blank (a run of underscores), and the answer is the print lying over
    that run. Used where the scheme fills a passage's blanks in place, so its text gives no order to pair them."""
    with fitz.open(scheme_pdf(year)) as doc:
        words = doc[spec['page'] - 1].get_text('words')
    lines = {}
    for w in words:
        lines.setdefault((w[5], w[6]), []).append(w)
    target = norm(statement)
    found_words = []
    for key, ws in lines.items():
        text = norm(' '.join(w[4] for w in sorted(ws, key=lambda w: w[0])))
        if len(text) < 5 or not (text in target or target in text):
            continue
        for b in (w for w in ws if set(w[4].rstrip('.,')) == {'_'}):
            over = [w for w in words if (w[5], w[6]) != key and set(w[4]) != {'_'}
                    and b[0] <= (w[0] + w[2]) / 2 <= b[2] and b[1] - 8 <= (w[1] + w[3]) / 2 <= b[3]]
            if over:
                found_words.append(' '.join(w[4] for w in sorted(over, key=lambda w: w[0])))
    return found_words[0] if len(found_words) == 1 else None


def beside_answer(year, spec, statement):
    """The figure the scheme prints beside a form's label, read at the label's printed height: the paper's own line
    gives the height and where the label ends, and the answer is the scheme's print to the right of it on that
    height, its marks left out. Used where the scheme's copy of the form loses a label (2023 Q3, the credit note:
    the scheme prints no "Total (including VAT)", its "23%" slipped down beside the total), so its text no longer
    puts the answer after the label. The scheme's form must sit where the paper's does (it is the same page)."""
    with fitz.open(paper_path(year)) as doc:
        pwords = doc[spec['paper'] - 1].get_text('words')
    with fitz.open(scheme_pdf(year)) as doc:
        swords = doc[spec['page'] - 1].get_text('words')
    lines = {}
    for w in pwords:
        lines.setdefault((w[5], w[6]), []).append(w)
    target = norm(statement)
    hit = [ws for ws in lines.values() if norm(' '.join(w[4] for w in sorted(ws, key=lambda w: w[0]))) == target]
    if len(hit) != 1:
        return None
    y0, y1, x1 = min(w[1] for w in hit[0]), max(w[3] for w in hit[0]), max(w[2] for w in hit[0])
    beside = [w for w in swords if w[0] > x1 and y0 - 6 <= (w[1] + w[3]) / 2 <= y1 + 6]
    text = BARE_MARK.sub(' ', ' '.join(w[4] for w in sorted(beside, key=lambda w: w[0])))
    return ' '.join(text.split()) or None


def solution_figure(year, key, sol):
    """The scheme's own print of an answer it gives as a drawing, cut from the scheme page and registered as the
    card's solution figure (held back until the answer is shown)."""
    path = os.path.join(FIGURE_DIR, f'{key}.png')
    with fitz.open(scheme_pdf(year)) as doc:
        png = doc[sol['p'] - 1].get_pixmap(clip=fitz.Rect(*sol['box']), dpi=200).tobytes('png')
    return path, png, {
        'src': f'/exam-figures/{SUBJECT}/markbank/{key}.png', 'md5': hashlib.md5(png).hexdigest(),
        'alt': sol['alt'], 'solution': True, 'lettersVisible': [], 'labelMeanings': [],
        'questionRef': sol['ref'], 'year': year, 'level': 'common',
        'attribution': f'SEC Junior Cycle Business Studies {year} Common Level — © State Examinations Commission',
    }


def question_figure(year, key, src, labels):
    """A diagram whose lettered labels the question asks about, registered as the card's question figure so it
    can carry the key to its letters (a source region cannot). Cut from the paper exactly as the source region."""
    path = os.path.join(FIGURE_DIR, f'{key}.png')
    with fitz.open(paper_path(year)) as doc:
        png = doc[src['p'] - 1].get_pixmap(clip=fitz.Rect(*src['box']), dpi=200).tobytes('png')
    return path, png, {
        'src': f'/exam-figures/{SUBJECT}/markbank/{key}.png', 'md5': hashlib.md5(png).hexdigest(),
        'alt': labels['alt'], 'lettersVisible': [k['letter'] for k in labels['labelKey']], 'labelMeanings': [],
        'questionRef': labels['ref'], 'year': year, 'level': 'common',
        'attribution': f'SEC Junior Cycle Business Studies {year} Common Level examination paper — © State Examinations Commission',
    }


def source_material(year, src):
    x0, y0, x1, y1 = src['box']
    w, h = page_size(scheme_pdf(year) if src.get('scheme') else paper_path(year), src['p'])
    region = {'p': src['p'], 'r': [round(x0 / w, 3), round(y0 / h, 3), round(x1 / w, 3), round(y1 / h, 3)]}
    if src.get('rotate'):
        region['rotate'] = src['rotate']  # a table printed sideways on an upright page: shown turned clockwise
    if src.get('scheme'):
        # The scheme's own drawing for an answer it prints as a picture: shown after the answer is revealed.
        return {'kind': 'marking-scheme', 'documentKind': 'scheme', 'displayInline': True, 'label': 'ORIGINAL MARKING GUIDANCE',
                'title': src['title'], 'pages': [src['p']], 'regions': [region], 'sourceFileid': FILEID,
                'attribution': SCHEME_ATTRIBUTION.format(year=year), 'presentationNote': NOTE[src.get('note', 'marking-scheme')]}
    out = {'kind': src['kind'], 'label': src['label'], 'title': src['title'], 'pages': [src['p']], 'regions': [region],
           'attribution': ATTRIBUTION.format(year=year), 'presentationNote': NOTE[src.get('note', src['kind'])]}
    if src.get('inline', True):
        # A diagram carries the question: drawn on the card, whole, never behind a button.
        out = {'kind': out['kind'], 'displayInline': True, **{k: v for k, v in out.items() if k != 'kind'}}
    return out


def slug(text, words=6):
    stop = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'by', 'for', 'what', 'why', 'is', 'are', 'was', 'were',
            'one', 'two', 'three', 'four', 'which', 'this', 'you', 'your', 'from', 'on', 'that', 'how', 'with',
            'give', 'name', 'explain', 'describe', 'use', 'following', 'its', 'state', 'identify', 'put', 'tick'}
    kept = [w for w in re.findall(r'[a-z0-9]+', text.lower().replace('’', '')) if w not in stop]
    return '-'.join(kept[:words])


def make_row(spec, ids, priced=True):
    kind = spec['kind']
    if kind == 'anyN' and 'verbatim' not in spec:
        # The row's heading is its options as the scheme lists them (a tariff alone is not a heading).
        spec = {**spec, 'verbatim': ' / '.join(spec['group']['options'])}
    base = slug(spec['verbatim'].split(SEP)[0], 4) or kind
    rid, n = base, 2
    while rid in ids:
        rid, n = f'{base}-{n}', n + 1
    ids.add(rid)
    row = {'id': rid, 'kind': kind, 'verbatim': spec['verbatim']}
    if spec.get('ask'):
        # The scheme answers with a drawing and prints no words to claim: the row restates the part's own ask
        # and the answer is the scheme's print, the card's solution figure.
        row['ask'] = True
    if kind == 'anyN':
        g = dict(spec['group'])
        steps = g.get('perOptionSteps')
        if steps and 'perOption' not in g:
            g = {'claimMax': g['claimMax'], 'perOption': max(steps), **{k: v for k, v in g.items() if k != 'claimMax'}}
        row['marks'] = sum(steps) if steps else g['claimMax'] * g['perOption']
        row['group'] = g
        if spec.get('openList'):
            # A guidance list the student counts points against ("Valid point 1"): group.responseSlotsOnly.
            row['openList'] = True
    elif not priced:
        # A questionTotal card: the scheme prices the part as a whole, so its rows carry no marks of their own.
        row['marks'] = None
    elif spec.get('parts'):
        # A form the scheme marks line by line: each part is one of its printed lines, on its printed marks.
        pids, row['parts'] = set(), []
        for p in spec['parts']:
            base = slug(p['verbatim'], 4) or 'line'
            pid, n = base, 2
            while pid in pids:
                pid, n = f'{base}-{n}', n + 1
            pids.add(pid)
            row['parts'].append({'id': pid, 'verbatim': p['verbatim'], 'marks': p['marks'],
                                 'permittedMarks': list(range(p['marks'] + 1))})
        row['marks'] = sum(p['marks'] for p in spec['parts'])
        row['permittedMarks'] = list(range(row['marks'] + 1))
    else:
        row['marks'] = spec['marks']
    if spec.get('contextNote'):
        row['contextNote'] = '\n'.join(spec['contextNote'])
    # `steps`: the marks a row can earn where the scheme names exact values ("Award 2 for incomplete processing").
    if not priced:
        pass
    elif spec.get('steps'):
        row['permittedMarks'] = list(spec['steps'])
    elif spec.get('each'):
        row['permittedMarks'] = list(range(spec['marks'] + 1))
    if 'permittedMarks' in row:
        # A row the scheme marks in steps is claimed as a mark, not a tick: the deck's criterion kind.
        row['kind'] = 'criterion'
    return row


def build(year):
    sit = json.load(open(os.path.join(SITTINGS, f'{year}.json')))
    leaf = leaves(year)
    pforms, sforms = paper_forms(year), scheme_forms(year)
    known = set(topics())
    cards, refusals, seen, figures = [], [], [], {}
    per_q = {}
    for spec in sit['cards']:
        q, parts = spec['q'], spec['parts']
        qs = sit['questions'][str(q)]
        cid = f'{SUBJECT}-{year}-cl-q{q}' + ''.join('-' + p for p in parts if p)
        ref = question_ref(year, q, parts)
        for p in parts:
            if (q, p) not in leaf:
                refusals.append(f'{cid}: Q{q}{frag(p)} is not a printed part')
            seen.append((q, p))
        qtext = '\n'.join(spec['text'])
        stem = spec.get('stem', qs.get('stem', []))
        for line in qtext.split('\n') + stem:
            words = re.sub(r'^(\((?:[a-z]|[ivx]+)\)\s*)+', '', line)
            if not found(words, pforms):
                refusals.append(f'{cid}: not in the paper: {line[:90]}')
        choices = spec.get('choices')
        if choices and qtext.split('\n')[-len(choices):] != choices:
            refusals.append(f'{cid}: tick-box options are not the last lines of the question')
        ids, rows = set(), []
        priced = 'total' not in spec
        for r in spec['rows']:
            row = make_row(r, ids, priced)
            if r.get('ask'):
                if norm(r['verbatim']) not in norm('\n'.join([qtext] + stem)) or not spec.get('solution'):
                    refusals.append(f'{cid}: an ask row must restate the card\'s question and carry the scheme\'s drawing')
                rows.append(row)
                continue
            claims = [r['verbatim']] if r['kind'] != 'anyN' else list(r['group']['options'])
            matched = [c for c in claims if SEP in c]
            claims = [c for c in claims if SEP not in c]
            if spec.get('numbered') and matched:
                # the scheme's numbered list pairs with the paper's rows by order: the card keeps the paper's order
                numbered = numbered_answers(year, spec['numbered'])
                if not paper_order(year, spec['numbered'], [c.rsplit(SEP, 1)[0] for c in matched]):
                    refusals.append(f'{cid}: the statements are not the paper\'s rows in printed order')
            for c in matched:
                # A matching row: the statement is the paper's and its answer the scheme's, read either from the
                # scheme's own line ("Small intestine E") or from the column its tick sits in.
                statement, answer = c.rsplit(SEP, 1)
                if not found(re.sub(r'^\((?:[a-z]|[ivx]+)\)\s*', '', statement), pforms):
                    refusals.append(f'{cid}: statement not in the paper: {statement[:80]}')
                if spec.get('numbered'):
                    k = sum(1 for r2 in spec['rows'][:spec['rows'].index(r)] for c2 in
                            ([r2['verbatim']] if r2['kind'] != 'anyN' else r2['group']['options']) if SEP in c2) \
                        + matched.index(c)
                    word = numbered[k] if k < len(numbered) else None
                    if word is None or norm(word) != norm(answer):
                        refusals.append(f'{cid}: the scheme numbers {word!r} for this row, the card says {answer!r}: {statement[:60]}')
                elif spec.get('blanks'):
                    word = blank_answer(year, spec['blanks'], statement)
                    if word is None or norm(word) != norm(answer):
                        refusals.append(f'{cid}: the scheme writes {word!r} on this blank, the card says {answer!r}: {statement[:60]}')
                elif spec.get('under'):
                    word = under_answer(year, spec['under'], statement)
                    if word is None or word != answer:
                        refusals.append(f'{cid}: the scheme writes {word!r} under this heading, the card says {answer!r}: {statement[:60]}')
                elif spec.get('beside'):
                    word = beside_answer(year, spec['beside'], statement)
                    if word is None or norm(word) != norm(answer):
                        refusals.append(f'{cid}: the scheme prints {word!r} beside this label, the card says {answer!r}: {statement[:60]}')
                elif spec.get('ticks'):
                    col = tick_answer(year, spec['ticks'], re.sub(r'^\((?:[a-z]|[ivx]+)\)\s*', '', statement))
                    if col != answer:
                        refusals.append(f'{cid}: the scheme ticks {col!r}, the card says {answer!r}: {statement[:60]}')
                elif not found(statement + answer, sforms) and not found_interleaved(statement, answer, sforms):
                    refusals.append(f'{cid}: answer not the scheme\'s: {c[:90]}')
            if r['kind'] == 'anyN' and 'verbatim' in r:
                claims.append(r['verbatim'])
            # A set limited inside the menu ("(e) Any three") carries the scheme's own words for its limit.
            subset_words = [re.sub(r'^\((?:[a-z]|[ivx]+)\)\s*', '', st['label']) for st in r.get('group', {}).get('subsets', [])]
            notes = r.get('contextNote', []) if isinstance(r.get('contextNote'), list) else []
            for c in claims + notes + subset_words + [p['verbatim'] for p in r.get('parts', [])]:
                # a note's answer may be printed around the row's own statement (2025 Q16(a)(ii), a two-column
                # table whose answer wraps above and below the statement)
                if not found(c, sforms) and not (c in notes and found_interleaved(r['verbatim'], c, sforms)) \
                        and not found_headed(c, sforms) and not found_lines(c, sforms) \
                        and not found_wrapped(c, sforms):
                    refusals.append(f'{cid}: not in the scheme: {c[:90]}')
            rows.append(row)
        total = spec['total'] if not priced else sum(r['marks'] for r in rows)
        per_q[q] = per_q.get(q, 0) + total
        for t in [spec['topic']] + spec.get('also', []):
            if t not in known:
                refusals.append(f'{cid}: unknown topic {t}')
        card = {
            'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': 'common', 'section': f'Q{q}', 'questionRef': ref,
            'topicId': spec['topic'], 'conceptId': spec.get('concept') or f'{SUBJECT}-' + slug(spec['text'][0]),
            'questionText': qtext,
        }
        if stem:
            card['stem'] = '\n'.join(stem)
        if choices:
            card['questionChoices'] = choices
        if spec.get('partChoices'):
            card['partChoices'] = spec['partChoices']
        if spec.get('practiceNotes'):
            # Our own words, never the scheme's: each names one of the card's parts.
            for note in spec['practiceNotes']:
                # a part is named by its label ("(b)(i)", or "(ii)" under a question printed without letters)
                named = re.match(r'\(([a-h])\)(?:\(([ivx]+)\))?|\(([ivx]+)\)', note)
                names = {n for n in ([named.group(1), '-'.join(x for x in named.groups()[:2] if x), named.group(3)]
                                     if named else []) if n}
                if parts != [''] and not (names & set(parts)):
                    refusals.append(f'{cid}: a practice note must name one of the card\'s parts: {note[:60]}')
            card['practiceNotes'] = spec['practiceNotes']
        labels = spec.get('labels')
        if labels:
            # The lettered diagram travels as the question figure with its key; it is not shown again as a source.
            key = f'{SUBJECT}-{year}-CL-paper-q{q}' + ''.join('-' + p for p in parts if p)
            card.update({'questionFigureKey': key, 'questionFigureIncludesPrompt': False, 'labelKey': labels['labelKey']})
            figures[key] = question_figure(year, key, qs['sources'][labels['source']], {**labels, 'ref': ref})
            for k in labels['labelKey']:
                if not found(k['meaning'], sforms):
                    refusals.append(f'{cid}: label meaning not in the scheme: {k["meaning"]}')
        srcs = [source_material(year, qs['sources'][s]) for s in spec.get('sources', []) if not labels or s != labels['source']]
        if srcs:
            card['sourceMaterial'] = srcs[0]
        if len(srcs) > 1:
            card['additionalSourceMaterials'] = srcs[1:]
        card.update({'kind': 'question', 'totalMarks': total, 'tariffModel': {'kind': 'fixed' if priced else 'questionTotal'}, 'rows': rows,
                     'schemePages': spec['schemePages']})
        if spec.get('also'):
            card['additionalTopicIds'] = spec['also']
        if spec.get('solution'):
            # Named after the part the drawing answers (a ladder card's drawing answers one of its parts).
            key = f'{SUBJECT}-{year}-CL-scheme-q{q}' + ''.join('-' + p for p in [spec['solution'].get('part', '-'.join(x for x in parts if x))] if p)
            card['figureKey'] = key
            figures[key] = solution_figure(year, key, {**spec['solution'], 'ref': ref})
        gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
        if len(parts) > 1:
            gates += ['wording-join', 'parts-joined']
        card['qa'] = {'gates': gates, 'humanReviewedBy': 'agent-verified', 'humanReviewedAt': '2026-12-16'}
        cards.append(card)
    missing = sorted(set(leaf) - set(seen))
    twice = sorted({k for k in seen if seen.count(k) > 1})
    if missing:
        refusals.append(f'printed parts with no card: {missing}')
    if twice:
        refusals.append(f'parts carded twice: {twice}')
    for q, qs in sit['questions'].items():
        if per_q.get(int(q)) != qs['schemeTotal']:
            refusals.append(f'Q{q}: cards total {per_q.get(int(q))}, scheme {qs["schemeTotal"]}')
    printed = cover_total(year)
    if sum(per_q.values()) != printed:
        refusals.append(f'cards total {sum(per_q.values())}, paper prints {printed}')
    return sit, cards, refusals, figures


def update_tags(year, cards):
    tags = [t for t in json.load(open(TAGS)) if not (t['year'] == year and t['lang'] == 'ev')] if os.path.exists(TAGS) else []
    entry = {'subjectId': SUBJECT, 'level': 'common', 'lang': 'ev', 'year': year,
             'fileid': f'{FILEID}.pdf', 'paperKey': 'single', 'q': []}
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
    tags.sort(key=lambda t: (t['lang'], -t['year']))
    return tags


def update_filings(year, cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': 'curriculum.ts jc-business-studies outline (Junior Cycle Business Studies: strands of the specification)',
               'groups': [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': topics()}],
               'asks': {}}
    # File exactly the cards the deck build kept: a card the build dropped is not an ask the Atlas can show.
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k[len(SUBJECT) + 1:].split('-')[0]) != year}
    for c in cards:
        if c['id'] in built:
            fil['asks'][c['id']] = [[c['topicId']] + c.get('additionalTopicIds', []), 'r1']
    fil['asks'] = dict(sorted(fil['asks'].items()))
    return fil


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def main():
    year = int(sys.argv[1])
    sit, cards, refusals, figures = build(year)
    for r in refusals:
        print('REFUSED', r)
    print(f'{year}: {len(cards)} cards, {sum(c["totalMarks"] for c in cards)} marks, {len(refusals)} refusals')
    if refusals or '--check' in sys.argv:
        sys.exit(1 if refusals else 0)
    old = json.load(open(DECK)) if os.path.exists(DECK) else []
    deck = sorted([c for c in old if c['year'] != year] + cards, key=lambda c: (-c['year'], c['id']))
    filings, tags = update_filings(year, cards), update_tags(year, cards)
    manifest = json.load(open(FIGURES)) if os.path.exists(FIGURES) else {}
    manifest = {k: v for k, v in manifest.items() if v.get('year') != year}
    os.makedirs(FIGURE_DIR, exist_ok=True)
    for key, (path, png, rec) in figures.items():
        manifest[key] = rec
        if not os.path.exists(path) or open(path, 'rb').read() != png:
            with open(path, 'wb') as f:
                f.write(png)
    for path, obj in ((DECK, deck), (FILINGS, filings), (TAGS, tags), (FIGURES, dict(sorted(manifest.items())))):
        text = dump(obj)
        with open(path, 'w') as f:
            f.write(text)
    print('wrote', os.path.relpath(DECK, ROOT), os.path.relpath(FILINGS, ROOT), os.path.relpath(TAGS, ROOT))


if __name__ == '__main__':
    main()
