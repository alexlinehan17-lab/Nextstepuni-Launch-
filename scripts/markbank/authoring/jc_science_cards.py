#!/usr/bin/env python3
"""Junior Cycle Science: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_science_cards.py 2026 [--check]

The sitting file (jc-science-sittings/<year>.json) says how each printed part
is carded: which parts share a card and why, which pictures go with it, the
scheme's rows for it and where it is filed in the Topic Atlas. Nothing in it is
trusted: every line of a card's question is looked for in the paper's own text,
every row, option and note in the scheme's, a ticked column is read from where
the scheme's tick sits on its page, and the marks must add up per question to
the scheme's totals and to the paper's printed total. The printed parts come
from paper_census.py, so a part with no card, or with two, is refused. A card
that fails any of these is refused and nothing is written.

Writes scripts/markbank/authored/jc-science.json (the sitting's cards replaced),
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
SUBJECT = 'jc-science'
FILEID = 'JC057CLP000EV'
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-science.json')
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-science.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-science.json')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-science/common.ts')
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-science.json')
FIGURE_DIR = os.path.join(ROOT, 'public/exam-figures/jc-science/markbank')
SITTINGS = os.path.join(HERE, 'jc-science-sittings')
PAGE_W, PAGE_H = 595.22, 842.0
SEP = ' — '
ATTRIBUTION = 'As printed in the SEC Junior Cycle Science {year} Common Level paper — © State Examinations Commission.'
SCHEME_ATTRIBUTION = 'SEC Junior Cycle Science {year} Common Level marking scheme — © State Examinations Commission.'
NOTE = {
    'source-text': 'The printed material this question is about, exactly as the examination set it.',
    'source-illustration': 'The diagram this question is about, as the examination printed it.',
    'marking-scheme': 'The marking scheme answers this part with the drawing shown, as printed.',
}
# The scheme's marks column: a price at the end of a line (schemeText.mjs MARKS_COLUMN), and a tariff
# printed inside a line ("correctly 11(1)").
MARKS_COLUMN = re.compile(r'(?<=\S)[ \t]+\d{1,3}[ \t]*$', re.M)
TARIFF = re.compile(r'\b\d{1,2}\(\d{1,2}\)')
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉', '01234567890123456789')
TICK = ('', '✓', '')  # \uf050: the Wingdings 2 tick (2022 scheme page 9)


RAW = '\x00raw:'  # marks the scheme form kept as printed, for symbol-only lines; norm() can never produce it


def norm(text):
    """schemeText.mjs normalise(): the same characters survive on both sides, raised and lowered digits as digits."""
    text = text.replace('', '✓').translate(SUP).lower()
    text = re.sub(r'[‐-―]', '-', text)
    return re.sub(r'[^a-z0-9Ā-ſЀ-ӿ]+', '', text)


def topics():
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    ids = set(re.findall(r'"id": "(jc-science-\d+-\d+)"', src))
    return sorted(ids, key=lambda t: [int(x) for x in t.split('-')[2:]])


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
    return [''.join(full), ''.join(rows)]


def scheme_forms(year):
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    md = re.sub(r'^## Page \d+\s*$', '', md, flags=re.M)
    stripped = MARKS_COLUMN.sub('', md)
    no_lone = '\n'.join(l for l in stripped.split('\n') if not re.fullmatch(r'\s*\d{1,3}\s*', l))
    return [norm(md), norm(stripped), norm(no_lone), norm(TARIFF.sub('', no_lone)), RAW + md]


def found(text, forms):
    """A line is found when its normalised text is in one of the forms; a line that is only a symbol norm()
    drops (a unit mark printed as "Ω" alone) is found when the raw forms carry it, word-bounded, as printed."""
    n = norm(text)
    if n:
        return any(n in f for f in forms)
    t = text.strip()
    return bool(t) and any(re.search(r'(?<!\w)' + re.escape(t) + r'(?!\w)', f) for f in forms if f.startswith(RAW))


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
        if any(o != k and o[0] == k[0] and o[:len([x for x in k if x is not None])] == k[:len([x for x in k if x is not None])]
               for o in parts):
            continue
        q, letter, roman = k
        out[(int(q), '-'.join(x for x in (letter, roman) if x))] = k
    return out


def frag(part):
    return ''.join(f'({x})' for x in part.split('-')) if part else ''


def question_ref(year, q, parts):
    first, last = parts[0], parts[-1]
    a, b = first.split('-'), last.split('-')
    if len(a) == 2 and len(b) == 2 and a[0] != b[0]:
        # sub-parts under more than one letter: one range per letter ("Q5(a)(i)–(iii), (b)(i)–(ii)"), since a range
        # from (a)(i) to (b)(ii) names only its two ends
        groups = {}
        for part in parts:
            groups.setdefault(part.split('-')[0], []).append(part)
        return f'{year} CL Q{q}' + ', '.join(
            frag(g[0]) + (f"–({g[-1].split('-')[1]})" if len(g) > 1 else '') for g in groups.values())
    if all(len(p) == 1 for p in parts) and any(ord(b) - ord(a) != 1 for a, b in zip(parts, parts[1:])):
        return f'{year} CL Q{q}' + ', '.join(frag(p) for p in parts)   # parts joined across a gap: Q13(a), (e)
    ref = f'{year} CL Q{q}{frag(first)}'
    if len(parts) > 1:
        ref += '–' + (f'({b[1]})' if len(a) == 2 and len(b) == 2 and a[0] == b[0] else frag(last))
    return ref


def tick_answer(year, spec, statement):
    """The column the scheme ticks for one statement, read from where its tick sits on the scheme page: the
    statement's own printed lines give the row's height, the header word nearest the tick names its column."""
    with fitz.open(scheme_pdf(year)) as doc:
        words = doc[spec['page'] - 1].get_text('words')
    marks = [((w[0] + w[2]) / 2, (w[1] + w[3]) / 2) for w in words if any(t in w[4] for t in TICK)]
    lines = {}
    for w in words:
        if not any(t in w[4] for t in TICK):
            lines.setdefault((w[5], w[6]), []).append(w)
    texts = {key: norm(' '.join(w[4] for w in sorted(ws, key=lambda w: w[0]))) for key, ws in lines.items()}
    heads = {}
    for w in words:
        for col in spec['columns']:
            if norm(w[4]) == norm(col) and col not in heads:
                heads[col] = (w[0] + w[2]) / 2
    for col in spec['columns']:
        # a heading of several words ("Mainly due to human activity") is matched as a whole printed line
        for key, text in texts.items():
            if col not in heads and ' ' in col and text == norm(col):
                heads[col] = (min(w[0] for w in lines[key]) + max(w[2] for w in lines[key])) / 2
        # ... or as two printed lines, one under the other, where the heading wraps in its cell ("Not genetically" /
        # "controlled"; the scheme may print the second line as a block of its own)
        for key, text in texts.items():
            for nxt, below in texts.items():
                a, b = lines[key], lines[nxt]
                under = 0 <= min(w[1] for w in b) - max(w[3] for w in a) + 3 <= 8
                across = min(w[0] for w in b) < max(w[2] for w in a) and max(w[2] for w in b) > min(w[0] for w in a)
                if col not in heads and ' ' in col and under and across and text + below == norm(col):
                    heads[col] = (min(w[0] for w in a + b) + max(w[2] for w in a + b)) / 2
    target = norm(statement)
    # a short statement ("Oil") is matched only by a whole printed line, so it cannot hit a longer row's text
    hit = [key for key, text in texts.items() if (len(text) >= 5 and text in target) or (text and text == target)]
    # a statement's lines share one block: a short wrapped line ("Mercury.") must not pull in another row
    block = max(hit, key=lambda key: len(texts[key]))[0] if hit else None
    ys = []
    for key in hit:
        if key[0] == block:
            ys += [min(w[1] for w in lines[key]), max(w[3] for w in lines[key])]
    if not ys or len(heads) != len(spec['columns']):
        return None
    hits = [min(heads, key=lambda c: abs(heads[c] - x)) for x, y in marks if min(ys) - 4 <= y <= max(ys) + 4]
    return hits[0] if len(hits) == 1 else None


def across_answer(pdf, page, heading, row, cell):
    """The entry under one cell of a sideways table (headings down the left, one column per item): the cell word
    sits on its heading's printed line, and the answer is the word on the `row` heading's line nearest it across.
    Used where the scheme's text runs a table line by line ("Arrow 1 2 3 Force Tension Friction Weight"), so its
    order cannot pair an item with its entry. With `row` None it only finds the cell, for the paper's own table."""
    with fitz.open(pdf) as doc:
        words = doc[page - 1].get_text('words')

    def line_of(head):
        # a table prints each cell as its own text line: the heading's row is the print level with it on its right
        starts = [w for w in words if norm(w[4]) == norm(head)]
        if len(starts) != 1:
            return None
        h = starts[0]
        mid = (h[1] + h[3]) / 2
        return [w for w in words if w[0] > h[2] and abs((w[1] + w[3]) / 2 - mid) < 3]
    heads = line_of(heading)
    xs = [(w[0] + w[2]) / 2 for w in heads or [] if norm(w[4]) == norm(cell)]
    if len(xs) != 1:
        return None
    if row is None:
        return cell
    entries = line_of(row)
    if not entries:
        return None
    near = min(entries, key=lambda w: abs((w[0] + w[2]) / 2 - xs[0]))
    return near[4] if abs((near[0] + near[2]) / 2 - xs[0]) < 30 else None


def column_answers(year, spec):
    """The scheme's answers to a table printed as one column, top to bottom, with no statement beside them (2019
    Q3(a): "2 3 1 4"): read from inside the box on the scheme page, one answer per printed line."""
    with fitz.open(scheme_pdf(year)) as doc:
        words = doc[spec['page'] - 1].get_text('words', clip=fitz.Rect(*spec['box']))
    lines = {}
    for w in words:
        lines.setdefault((w[5], w[6]), []).append(w)
    rows = sorted(lines.values(), key=lambda ws: min(w[1] for w in ws))
    return [' '.join(w[4] for w in sorted(ws, key=lambda w: w[0])) for ws in rows]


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


def cut(pdf, spec):
    """A box of a page at 200 dpi as PNG bytes. `erase` lists print of a neighbour that no rectangle can leave out
    (2019 Q2: the corner of part (a)'s answer box beside the block), painted white on the cut, in page points."""
    with fitz.open(pdf) as doc:
        pix = doc[spec['p'] - 1].get_pixmap(clip=fitz.Rect(*spec['box']), dpi=200)
    for e in spec.get('erase', []):
        # A clipped pixmap keeps its place on the page: its own pixels are addressed from pix.irect, not from 0
        pix.set_rect(fitz.IRect(*(round(v * 200 / 72) for v in e)) & pix.irect, (255, 255, 255))
    return pix.tobytes('png')


def solution_figure(year, key, sol):
    """The scheme's own print of an answer it gives as a drawing, cut from the scheme page and registered as the
    card's solution figure (held back until the answer is shown)."""
    path = os.path.join(FIGURE_DIR, f'{key}.png')
    png = cut(scheme_pdf(year), sol)
    return path, png, {
        'src': f'/exam-figures/{SUBJECT}/markbank/{key}.png', 'md5': hashlib.md5(png).hexdigest(),
        'alt': sol['alt'], 'solution': True, 'lettersVisible': [], 'labelMeanings': [],
        'questionRef': sol['ref'], 'year': year, 'level': 'common',
        'attribution': f'SEC Junior Cycle Science {year} Common Level — © State Examinations Commission',
    }


def question_figure(year, key, src, labels):
    """A diagram whose lettered labels the question asks about, registered as the card's question figure so it
    can carry the key to its letters (a source region cannot). Cut from the paper exactly as the source region."""
    path = os.path.join(FIGURE_DIR, f'{key}.png')
    png = cut(paper_path(year), src)
    return path, png, {
        'src': f'/exam-figures/{SUBJECT}/markbank/{key}.png', 'md5': hashlib.md5(png).hexdigest(),
        'alt': labels['alt'], 'lettersVisible': [k['letter'] for k in labels['labelKey']], 'labelMeanings': [],
        'questionRef': labels['ref'], 'year': year, 'level': 'common',
        'attribution': f'SEC Junior Cycle Science {year} Common Level examination paper — © State Examinations Commission',
    }


def source_material(year, src):
    x0, y0, x1, y1 = src['box']
    region = {'p': src['p'], 'r': [round(x0 / PAGE_W, 3), round(y0 / PAGE_H, 3), round(x1 / PAGE_W, 3), round(y1 / PAGE_H, 3)]}
    if src.get('scheme'):
        # The scheme's own drawing for an answer it prints as a picture: shown after the answer is revealed.
        return {'kind': 'marking-scheme', 'documentKind': 'scheme', 'displayInline': True, 'label': 'ORIGINAL MARKING GUIDANCE',
                'title': src['title'], 'pages': [src['p']], 'regions': [region], 'sourceFileid': FILEID,
                'attribution': SCHEME_ATTRIBUTION.format(year=year), 'presentationNote': NOTE['marking-scheme']}
    out = {'kind': src['kind'], 'label': src['label'], 'title': src['title'], 'pages': [src['p']], 'regions': [region],
           'attribution': ATTRIBUTION.format(year=year), 'presentationNote': NOTE[src['kind']]}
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


def make_row(spec, ids):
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
    if spec.get('route'):
        # One side of the scheme's "or" (2023 Q6(a): circle the pooter, the net OR the pitfall trap): the student takes
        # one route and is paid for it alone. The deck labels each route with the heading before " — ".
        row['route'] = spec['route']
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
    else:
        row['marks'] = spec['marks']
    if spec.get('contextNote'):
        row['contextNote'] = '\n'.join(spec['contextNote'])
    # `steps`: the marks a row can earn where the scheme names exact values ("Award 2 for incomplete processing").
    if spec.get('steps'):
        row['permittedMarks'] = list(spec['steps'])
    elif spec.get('each'):
        row['permittedMarks'] = list(range(spec['marks'] + 1))
    if 'permittedMarks' in row:
        # A row the scheme marks in steps is claimed as a mark, not a tick: the deck's criterion kind.
        row['kind'] = 'criterion'
    return row


def card_total(rows):
    """The card's marks: rows on no route, plus ONE route, since a student takes one side of the scheme's "or".
    Every route must reach the same total (the deck's tariffFault drops a card whose routes differ)."""
    common = sum(r['marks'] for r in rows if not r.get('route'))
    by_route = {}
    for r in rows:
        if r.get('route'):
            by_route[r['route']] = by_route.get(r['route'], 0) + r['marks']
    if by_route and len(set(by_route.values())) != 1:
        raise ValueError(f'routes pay different totals: {by_route}')
    return common + (next(iter(by_route.values())) if by_route else 0)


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
        # A column of answers with no statement beside them pairs with the card's matching rows in printed order,
        # and the paper must print those rows' statements in that same order.
        column = column_answers(year, spec['column']) if spec.get('column') else None
        col_k, col_at = 0, 0
        for r in spec['rows']:
            row = make_row(r, ids)
            if r.get('ask'):
                if norm(r['verbatim']) not in norm(qtext) or not spec.get('solution'):
                    refusals.append(f'{cid}: an ask row must restate the card\'s question and carry the scheme\'s drawing')
                rows.append(row)
                continue
            # Response slots keep the full printed requirement above the claims.
            claims = [r['verbatim']] if r['kind'] != 'anyN' or r['group'].get('responseSlotsOnly') else list(r['group']['options'])
            if r.get('route') and SEP in r['verbatim']:
                # A route's heading is the scheme's own ("Pooter", "Line graph"), printed above its points rather than
                # beside each one, so heading and point are each found in the scheme, not as one run.
                heading, point = r['verbatim'].split(SEP, 1)
                claims = [heading, point]
            matched = [c for c in claims if SEP in c]
            claims = [c for c in claims if SEP not in c]
            for c in matched:
                # A matching row: the statement is the paper's and its answer the scheme's, read either from the
                # scheme's own line ("Small intestine E") or from the column its tick sits in.
                statement, answer = c.rsplit(SEP, 1)
                across = spec.get('across')
                if across:
                    # "Arrow 1": the heading and its cell, which the paper's own table must print on one line
                    head, _, cell = statement.partition(' ')
                    if head != across['heading'] or across_answer(paper_path(year), across['paper'], head, None, cell) is None:
                        refusals.append(f'{cid}: the paper\'s table prints no {statement!r}')
                    word = across_answer(scheme_pdf(year), across['page'], head, across['row'], cell)
                    if word is None or norm(word) != norm(answer):
                        refusals.append(f'{cid}: the scheme puts {word!r} under {statement!r}, the card says {answer!r}')
                    continue
                if not found(re.sub(r'^\((?:[a-z]|[ivx]+)\)\s*', '', statement), pforms):
                    refusals.append(f'{cid}: statement not in the paper: {statement[:80]}')
                if spec.get('blanks'):
                    word = blank_answer(year, spec['blanks'], statement)
                    if word is None or norm(word) != norm(answer):
                        refusals.append(f'{cid}: the scheme writes {word!r} on this blank, the card says {answer!r}: {statement[:60]}')
                elif spec.get('ticks'):
                    col = tick_answer(year, spec['ticks'], re.sub(r'^\((?:[a-z]|[ivx]+)\)\s*', '', statement))
                    if col != answer:
                        refusals.append(f'{cid}: the scheme ticks {col!r}, the card says {answer!r}: {statement[:60]}')
                elif column is not None:
                    word = column[col_k] if col_k < len(column) else None
                    if word is None or norm(word) != norm(answer):
                        refusals.append(f'{cid}: the scheme\'s column gives {word!r} here, the card says {answer!r}: {statement[:60]}')
                    at = pforms[1].find(norm(statement), col_at)
                    if at < 0:
                        refusals.append(f'{cid}: the paper does not print {statement[:60]!r} after the row before it')
                    col_at, col_k = max(at, col_at), col_k + 1
                elif not found(statement + answer, sforms):
                    refusals.append(f'{cid}: answer not the scheme\'s: {c[:90]}')
            if r['kind'] == 'anyN' and 'verbatim' in r:
                claims.append(r['verbatim'])
            # A set limited inside the menu ("(e) Any three") carries the scheme's own words for its limit.
            subset_words = [re.sub(r'^\((?:[a-z]|[ivx]+)\)\s*', '', st['label']) for st in r.get('group', {}).get('subsets', [])]
            for c in claims + r.get('contextNote', []) + subset_words:
                if not found(c, sforms):
                    refusals.append(f'{cid}: not in the scheme: {c[:90]}')
            rows.append(row)
        if column is not None and col_k != len(column):
            refusals.append(f'{cid}: the scheme\'s column prints {len(column)} answers, the card pairs {col_k}')
        total = card_total(rows)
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
                named = re.match(r'\(([a-z])\)(?:\(([ivx]+)\))?', note)
                if not named or not ({named.group(1), '-'.join(x for x in named.groups() if x)} & set(parts)):
                    refusals.append(f'{cid}: a practice note must name one of the card\'s parts: {note[:60]}')
            card['practiceNotes'] = spec['practiceNotes']
        labels = spec.get('labels')
        if labels:
            # The lettered diagram travels as the question figure with its key; it is not shown again as a source.
            key = f'{SUBJECT}-{year}-CL-paper-q{q}-' + '-'.join(parts)
            card.update({'questionFigureKey': key, 'questionFigureIncludesPrompt': False, 'labelKey': labels['labelKey']})
            figures[key] = question_figure(year, key, qs['sources'][labels['source']], {**labels, 'ref': ref})
            for k in labels['labelKey']:
                if not found(k['meaning'], sforms):
                    refusals.append(f'{cid}: label meaning not in the scheme: {k["meaning"]}')
        fig = spec.get('figure')
        if fig:
            # A diagram that must be cut as a picture (its source carries `erase`), shown as the question figure.
            key = f'{SUBJECT}-{year}-CL-paper-q{q}-' + '-'.join(parts)
            card.update({'questionFigureKey': key, 'questionFigureIncludesPrompt': False})
            figures[key] = question_figure(year, key, qs['sources'][fig['source']], {'alt': fig['alt'], 'labelKey': [], 'ref': ref})
        srcs = [source_material(year, qs['sources'][s]) for s in spec.get('sources', [])
                if (not labels or s != labels['source']) and (not fig or s != fig['source'])]
        if srcs:
            card['sourceMaterial'] = srcs[0]
        if len(srcs) > 1:
            card['additionalSourceMaterials'] = srcs[1:]
        card.update({'kind': 'question', 'totalMarks': total, 'tariffModel': {'kind': 'fixed'}, 'rows': rows,
                     'schemePages': spec['schemePages']})
        if spec.get('also'):
            card['additionalTopicIds'] = spec['also']
        if spec.get('solution'):
            # Named after the part the drawing answers (a ladder card's drawing answers one of its parts).
            key = f'{SUBJECT}-{year}-CL-scheme-q{q}-' + spec['solution'].get('part', '-'.join(parts))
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
               'headingSource': 'curriculum.ts jc-science outline (Junior Cycle Science: strands of the specification)',
               'groups': [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': topics()}],
               'asks': {}}
    # File exactly the cards the deck build kept: a card the build dropped is not an ask the Atlas can show.
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k.split('-')[2]) != year}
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
