#!/usr/bin/env python3
"""Junior Cycle Geography: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_geography_cards.py 2026 [--check] [--only q2-c-i,q2-c-ii]

The sitting file (jc-geography-sittings/<year>.json) says how each printed part
is carded: which parts share a card and why, which sources go with it (a box
of a paper page, or a box of the Ordnance Survey map or legend printed beside
the paper), the scheme's rows for it and where it is filed in the Topic Atlas.
Nothing in it is trusted: every line of a card's question is looked for in the
paper's own text, every row, option and note in the scheme's, a set of answers
spread over several cards in the scheme's one line of them, a ticked table in
the tick marks of the scheme page itself, and the marks must add up per
question to the scheme's totals and to the paper's printed total. A card that
fails any of these is refused and nothing is written.

Writes scripts/markbank/authored/jc-geography.json (the sitting's cards
replaced), the Topic Atlas filings for the cards the deck build kept, and the
sitting's entry in the Paper Trail topic tags. Run it again after
build-deck.mjs so the filings follow the built deck.

--only writes just the named cards (the proof of one card shape before the
rest): the checks that need every card (no part left out, the totals) are
skipped and said to be skipped.
"""
import json
import os
import re
import sys

import fitz

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jc_geography_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = P.SUBJECT
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-geography.json')
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-geography.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-geography.json')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-geography/common.ts')
SITTINGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jc-geography-sittings')
CORPUS = os.path.join(ROOT, 'paper-trail-corpus/exampapers')
PAGE_W, PAGE_H = 595.22, 842.0
SEP = ' — '
ATTRIBUTION = 'As printed in the SEC Junior Cycle Geography {year} Common Level paper — © State Examinations Commission.'
SHEET_ATTRIBUTION = {
    'Map': 'The Ordnance Survey map extract supplied with the SEC Junior Cycle Geography {year} Common Level paper — © State Examinations Commission.',
    'Source Paper': 'The Ordnance Survey legend supplied with the SEC Junior Cycle Geography {year} Common Level paper — © State Examinations Commission.',
}
NOTE = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The pictures this question asks about, as the examination printed them.',
    'source-data': 'The chart, graph or table this question asks about, as the examination printed it.',
}
SHEET_NOTE = {
    'Map': 'The official Ordnance Survey map extract supplied with the examination, as printed, cut to the part of the map the question asks about. Enlarge opens the whole sheet.',
    'Source Paper': 'The official legend supplied with the examination, as printed.',
}
# The scheme's marks column: a price at the end of a line (schemeText.mjs MARKS_COLUMN), or a graded one ("4/2/0",
# 2025 Q3(a)(v)), whose answer wraps round it.
MARKS_COLUMN = re.compile(r'(?<=\S)[ \t]+\d{1,3}(?:/\d{1,3})*[ \t]*$', re.M)
TICK = ''            # the scheme's tick mark (Wingdings 2)


SUPERSCRIPT = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
# A lowered digit too (CO₂, 2022 Q5(b)(iv)): the scheme's text layer sets it as a plain "2" in a smaller size, and
# schemeText.mjs reads ₀-₉ as 0-9.
SUBSCRIPT = str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789')
TICK_LINE = 'Tick (✓) the correct box.'


def norm(text):
    """schemeText.mjs normalise(): the same characters survive on both sides."""
    # A raised digit is the printed unit's own (km², m³): read it as the text layer's plain digit.
    text = text.replace('', '✓').translate(SUPERSCRIPT).translate(SUBSCRIPT).lower()
    text = re.sub(r'[‐-―]', '-', text)
    return re.sub(r'[^a-z0-9Ā-ſЀ-ӿ]+', '', text)


def topics():
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    ids = set(re.findall(r'"id": "(jc-geography-\d+-\d+)"', src))
    return sorted(ids, key=lambda t: [int(x) for x in t.split('-')[2:]])


def paper_forms(year):
    """The paper's text in reading order: as printed, without the right-hand answer column, and without part labels."""
    lines = P.lines(year)
    full = ''.join(norm(t) for (_, _, _, _, t) in lines)
    left = ''.join(norm(t) for (_, x, _, _, t) in lines if x < 450)
    # A part label set a point lower than its question's first line reads in the middle of the question ("... shown",
    # "(iii)", "on the map."): read past the labels too.
    unlabelled = ''.join(norm(t) for (_, _, _, _, t) in lines if not re.fullmatch(r'\(([ivx]+|[a-z])\)', t.strip()))
    # A box's heading beside a question ("Optional rough work", 2024 Q5(b)(ii)) reads in the middle of the question:
    # read past it too.
    no_rough = ''.join(norm(t) for (_, _, _, _, t) in lines if not re.fullmatch(r'(optional )?rough work', t.strip().lower()))
    # The PDF's own block order: a table cell wrapped over two lines ("Shops and services / are nearby", 2022
    # Q9(c)(i)) and an ask beside a photograph's printed label ("River", 2022 Q7(a)(i)) are each one block, which the
    # row sort interleaves with their neighbours.
    blocks = []
    with fitz.open(P.paper_path(year, P.LEVEL)) as doc:
        for page in doc:
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    text = ''.join(s['text'] for s in line['spans'])
                    if text.strip() and line['bbox'][1] <= P.FOOTER_Y:
                        blocks.append(norm(P.fold(text)))
    return [full, left, unlabelled, no_rough, ''.join(blocks)]


def scheme_forms(year):
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    md = re.sub(r'^## Page \d+\s*$', '', md, flags=re.M)
    stripped = MARKS_COLUMN.sub('', md)
    no_lone = '\n'.join(l for l in stripped.split('\n') if not re.fullmatch(r'\s*\d{1,3}\s*', l))
    # A part number the scheme sets on a line of its own, between the answers it prices ("Emigrant 2", "(i)",
    # "Donor region"): read past it, so answers printed one under another stay in their printed order.
    no_roman = '\n'.join(l for l in no_lone.split('\n') if not re.fullmatch(r'\s*\([ivx]+\)\s*', l))
    return [norm(md), norm(stripped), norm(no_lone), norm(no_roman)]


BAND_NAME = re.compile(r'N/A|Poor|Weak|Fair|Good|Very [Gg]ood|Excellent')


def scheme_column(year, page, x0, x1):
    """One column of a scheme table, read top to bottom: a banded descriptor's cell runs over several lines that
    the page's reading order interleaves with the band's name and price."""
    path = os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf')
    with fitz.open(path) as doc:
        rows = []
        for block in doc[page - 1].get_text('dict')['blocks']:
            for line in block.get('lines', []):
                text = ''.join(s['text'] for s in line['spans']).strip()
                # A band's name set on a line of its own, level with the middle of its descriptor (2024 p7 "Good"),
                # reads in the middle of the descriptor: read past it.
                if text and x0 <= line['bbox'][0] <= x1 and not BAND_NAME.fullmatch(text):
                    rows.append((line['bbox'][1], text))
    return norm(' '.join(t for _, t in sorted(rows)))


def found(text, forms):
    n = norm(text)
    return bool(n) and any(n in f for f in forms)


def slug(text, words=6):
    stop = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'by', 'for', 'what', 'why', 'is', 'are', 'was', 'were',
            'one', 'two', 'three', 'four', 'six', 'which', 'this', 'you', 'your', 'from', 'on', 'that', 'how', 'with',
            'according', 'give', 'name', 'explain', 'describe', 'use', 'following', 'its', 'his', 'her', 'below',
            'above', 'shown', 'tick', 'correct', 'box', 'state', 'briefly'}
    kept = [w for w in re.findall(r'[a-z0-9]+', text.translate(SUPERSCRIPT).lower().replace('’', '')) if w not in stop]
    return '-'.join(kept[:words])


def sheet_size(year, fileid):
    # A sheet printed as a picture (2023's map, JC005CLP003EV.jpg) carries its extension, and its box is in its own
    # pixels (fitz would give the jpg at 96 dpi, three quarters of them).
    if os.path.splitext(fileid)[1]:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        with Image.open(os.path.join(CORPUS, str(year), fileid)) as im:
            return im.size
    with fitz.open(os.path.join(CORPUS, str(year), f'{fileid}.pdf')) as doc:
        r = doc[0].rect
    return r.width, r.height


def source_material(year, src, sheets):
    if src.get('sheet'):
        # A sheet printed beside the paper (the map, its legend): build-deck.mjs resolves the label to the sheet's
        # file in the Paper Trail index, and the box is read off that sheet.
        out = {'kind': src['kind'], 'label': src['label'], 'title': src['title'], 'pages': [1], 'sourceLabel': src['sheet']}
        if src.get('box'):
            w, h = sheet_size(year, sheets[src['sheet']])
            x0, y0, x1, y1 = src['box']
            out['regions'] = [{'p': 1, 'r': [round(x0 / w, 4), round(y0 / h, 4), round(x1 / w, 4), round(y1 / h, 4)]}]
        if src.get('measure'):
            out['measurementRequired'] = True
        out.update({'attribution': SHEET_ATTRIBUTION[src['sheet']].format(year=year), 'presentationNote': SHEET_NOTE[src['sheet']]})
        return out
    # A chart, graph or table is a picture to the reader (its kinds are text, illustration, question and scheme); the
    # sitting file keeps the difference for the note under it.
    kind = 'source-illustration' if src['kind'] == 'source-data' else src['kind']
    x0, y0, x1, y1 = src['box']
    region = {'p': src['p'], 'r': [round(x0 / PAGE_W, 3), round(y0 / PAGE_H, 3), round(x1 / PAGE_W, 3), round(y1 / PAGE_H, 3)]}
    out = {'kind': kind, 'label': src['label'], 'title': src['title'], 'pages': [src['p']], 'regions': [region],
           'attribution': ATTRIBUTION.format(year=year), 'presentationNote': NOTE[src['kind']]}
    if src.get('measure'):
        # A map extract printed in the paper at its own scale (2024 Q4(b)): measured on the printed page.
        out['measurementRequired'] = True
    if src.get('inline'):
        out = {'kind': out['kind'], 'displayInline': True, **{k: v for k, v in out.items() if k != 'kind'}}
    return out


def make_row(spec, ids):
    kind = spec['kind']
    base = slug(spec['verbatim'].split(SEP)[0], 4) or kind
    rid, n = base, 2
    while rid in ids:
        rid, n = f'{base}-{n}', n + 1
    ids.add(rid)
    row = {'id': rid, 'kind': kind, 'verbatim': spec['verbatim']}
    if kind == 'anyN':
        g = dict(spec['group'])
        steps = g.get('perOptionSteps')
        row['marks'] = sum(steps) if steps else g['claimMax'] * g['perOption']
        if spec.get('openList'):
            row['openList'] = True
        row['group'] = g
    else:
        row['marks'] = spec['marks']
    notes = list(spec.get('contextNote', []))
    if spec.get('bands'):
        notes += [f'{label} ({marks} marks): {text}' for label, marks, text in spec['bands']['rows']]
    if notes:
        row['contextNote'] = '\n'.join(notes)
    if spec.get('permitted'):
        # The scheme's own ladder: "[Graded: 2/1/0]", "Banded descriptor @ 0/3/6/9 marks".
        row['permittedMarks'] = sorted(spec['permitted'])
    if spec.get('parts'):
        row['parts'] = [{'id': slug(p['name'], 4) or f'part-{i}', 'verbatim': p['name'], 'marks': p['marks'],
                         'permittedMarks': sorted(p['permitted'])} for i, p in enumerate(spec['parts'], start=1)]
        if not spec.get('permitted'):
            row['permittedMarks'] = list(range(spec['marks'] + 1))
    return row


def scheme_ticks(year, page):
    """[(y, x)] of every tick the scheme page prints, and its text lines [(y0, y1, text)]."""
    path = os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf')
    ticks, lines = [], []
    with fitz.open(path) as doc:
        for block in doc[page - 1].get_text('rawdict')['blocks']:
            for line in block.get('lines', []):
                text = ''
                for span in line['spans']:
                    for ch in span['chars']:
                        if ch['c'] == TICK:
                            ticks.append(((ch['bbox'][1] + ch['bbox'][3]) / 2, (ch['bbox'][0] + ch['bbox'][2]) / 2))
                        else:
                            text += ch['c']
                if text.strip():
                    lines.append((line['bbox'][1], line['bbox'][3], line['bbox'][0], text.strip()))
    return ticks, lines


def tick_answers(year, table):
    """The column the scheme ticks for each statement of a ticked table, read off the tick marks' positions."""
    ticks, lines = scheme_ticks(year, table['page'])
    out = {}
    for statement in table['statements']:
        first = norm(statement.split()[0] + statement.split()[1])
        rows = [ln for ln in lines if norm(ln[3]).startswith(first) and ln[2] < 330]
        if len(rows) != 1:
            out[statement] = None
            continue
        y0 = rows[0][0]
        # The statement's own lines run on until the next statement starts.
        nexts = [ln[0] for ln in lines if ln[0] > y0 + 2 and ln[2] < 330 and ln[3][:1].isupper()]
        y1 = min(nexts) if nexts else y0 + 40
        hit = [x for (y, x) in ticks if y0 - 2 <= y < y1]
        if len(hit) != 1:
            out[statement] = None
            continue
        out[statement] = min(table['columns'], key=lambda name: abs(table['columns'][name] - hit[0]))
    return out


def build(year, only=None):
    sit = json.load(open(os.path.join(SITTINGS, f'{year}.json')))
    leaves = P.summary(year)['leaves']
    leaf = {(int(lf['q']), lf['letter'] + ('-' + lf['roman'] if lf['roman'] else '')): lf for lf in leaves}
    pforms, sforms = paper_forms(year), scheme_forms(year)
    known = set(topics())
    sheets = sit.get('sheets', {})
    cards, refusals, seen = [], [], []
    per_q = {}
    answers_of = {}
    for spec in sit['cards']:
        q, parts = spec['q'], spec['parts']
        qs = sit['questions'][str(q)]
        cid = f'{SUBJECT}-{year}-cl-q{q}-' + '-'.join([parts[0]] + [p.split('-')[-1] for p in parts[1:]])
        ref = f'{year} CL Q{q}' + ''.join(f'({x})' for x in parts[0].split('-')) + (
            '' if len(parts) == 1 else f'–({parts[-1].split("-")[-1]})')
        if only and cid.replace(f'{SUBJECT}-{year}-cl-', '') not in only:
            seen.extend((q, p) for p in parts)
            continue
        for p in parts:
            if (q, p) not in leaf:
                refusals.append(f'{cid}: Q{q}({p}) is not a printed part')
            seen.append((q, p))
        qtext = '\n'.join(spec['text'])
        letter = parts[0].split('-')[0]
        stem = spec['stem'] if 'stem' in spec else qs.get('stem', []) + qs.get('intro', {}).get(letter, [])
        for line in qtext.split('\n') + stem:
            words = line.split(SEP)[0]
            if not found(words, pforms):
                refusals.append(f'{cid}: not in the paper: {line[:90]}')
        ids, rows = set(), []
        for r in spec['rows']:
            row = make_row(r, ids)
            # A row's own words and every option it lists are the scheme's.
            claims = [r['verbatim']] + (list(r['group']['options']) if r['kind'] == 'anyN' else [])
            if SEP in r['verbatim']:
                # A matching or ticked-table row: the statement is the paper's, the answer the scheme's (checked
                # below against the scheme's own order, or against its tick marks).
                statement, answer = r['verbatim'].rsplit(SEP, 1)
                claims = [answer]
                if not found(statement, pforms):
                    refusals.append(f'{cid}: statement not in the paper: {statement[:80]}')
            claims += r.get('contextNote', [])
            if r.get('bands'):
                # A banded descriptor: each band's name and price as the scheme prints them, its descriptor read from
                # the table's own column.
                b = r['bands']
                column = scheme_column(year, b['page'], *b['x'])
                for label, marks, text in b['rows']:
                    claims += [label, f'{marks} marks']
                    if norm(text) not in column:
                        refusals.append(f'{cid}: band {label} is not the scheme\'s descriptor: {text[:80]}')
            for c in claims:
                if not found(c, sforms):
                    refusals.append(f'{cid}: not in the scheme: {c[:90]}')
            for p in r.get('parts', []):
                if not found(p['name'], pforms):
                    refusals.append(f'{cid}: part name not in the paper: {p["name"]}')
                if sorted(p['permitted'])[-1] != p['marks'] or 0 not in p['permitted']:
                    refusals.append(f'{cid}: part {p["name"]} ladder {p["permitted"]} does not run 0..{p["marks"]}')
            if r.get('parts') and sum(p['marks'] for p in r['parts']) != row['marks']:
                refusals.append(f'{cid}: parts of {row["id"]} add to {sum(p["marks"] for p in r["parts"])}, row {row["marks"]}')
            if r.get('permitted') and (max(r['permitted']) != row['marks'] or 0 not in r['permitted']):
                refusals.append(f'{cid}: ladder {r["permitted"]} does not run 0..{row["marks"]}')
            rows.append(row)
        if spec.get('sequence'):
            # The scheme prints a matching table's answers one under another in the paper's order, the paper's own
            # example among them: the card's answers must be those, in that order.
            given = [r['verbatim'].rsplit(SEP, 1)[1] for r in spec['rows'] if SEP in r['verbatim']]
            seq = spec['sequence']
            if not found(''.join(seq), sforms) or [s for s in seq if s not in spec.get('example', [])] != given:
                refusals.append(f'{cid}: answers {given} are not the scheme\'s {seq}')
        if spec.get('ticked'):
            table = sit['ticked'][spec['ticked']]
            read = tick_answers(year, table)
            for r in spec['rows']:
                statement, answer = r['verbatim'].rsplit(SEP, 1)
                if read.get(statement) is None or not answer.startswith(read[statement]):
                    refusals.append(f'{cid}: the scheme ticks {read.get(statement)} for {statement[:50]}, card says {answer}')
        for r in spec['rows']:
            if r['kind'] == 'point' and SEP not in r['verbatim']:
                answers_of[(q, parts[0])] = r['verbatim']
        total = sum(r['marks'] for r in rows)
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
        srcs = [source_material(year, qs['sources'][s] if s in qs['sources'] else sit['sources'][s], sheets) for s in spec['sources']]
        if srcs:
            card['sourceMaterial'] = srcs[0]
        if len(srcs) > 1:
            card['additionalSourceMaterials'] = srcs[1:]
        card.update({'kind': 'question', 'totalMarks': total, 'tariffModel': {'kind': 'fixed'}, 'rows': rows,
                     'schemePages': spec['schemePages']})
        if spec.get('also'):
            card['additionalTopicIds'] = spec['also']
        lines = qtext.split('\n')
        ticks = [k for k, line in enumerate(lines) if line.endswith(TICK_LINE)]
        opts = None
        if spec.get('choices'):
            # The tick instruction sits in the question's introduction (2026 Q7(b), 2025 Q8(b)) or the part
            # stands alone: the printed options are the card's last `choices` lines.
            opts = lines[-spec['choices']:]
            if len(lines) <= spec['choices']:
                refusals.append(f'{cid}: choices={spec["choices"]} leaves no question above the options')
        elif ticks and len(rows) == 1:
            # One box to tick: the printed options are the buttons the student taps (the lines after "Tick (✓) the
            # correct box."). A table of several ticks (2026 Q6(b)) keeps its rows.
            opts = lines[ticks[-1] + 1:]
        if opts is not None:
            # The scheme's answer must be one of the options, or, where the scheme words it differently (2025
            # Q7(b)(iv): "3-6 mm" for the printed "3 mm – 6 mm"), the option named in `chosen`.
            # A tick whose scheme marks only the justification, either box (2023 Q3(b)(iv): "Answer can reference
            # population rise or population fall, or both"), has buttons and no answer among them (`either`).
            pick = spec.get('chosen') or rows[0]['verbatim']
            if len(rows) != 1 or len(opts) < 2 or (pick not in opts and not spec.get('either')):
                refusals.append(f'{cid}: tick options {opts} do not hold the answer {pick}')
            card['questionChoices'] = opts
        elif len(rows) == 1 and re.search(r'tick(?:ing)? \(✓\)', qtext + '\n' + '\n'.join(stem), re.I):
            refusals.append(f'{cid}: a one-answer tick question has no buttons (set choices=)')
        gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
        if len(parts) > 1:
            gates += ['wording-join', 'parts-joined']
        card['qa'] = {'gates': gates, 'humanReviewedBy': 'agent-verified', 'humanReviewedAt': '2026-12-16'}
        cards.append(card)
    for s in sit.get('sequences', []):
        # Answers to several parts printed as one line ("True True False True False"): each card holds its own one.
        if not found(''.join(s['answers']), sforms):
            refusals.append(f'Q{s["q"]}({s["letter"]}): the scheme does not print {s["answers"]} in that order')
        for roman, ans in zip(s['romans'], s['answers']):
            key = (s['q'], f'{s["letter"]}-{roman}')
            if key in answers_of and answers_of[key] != ans:
                refusals.append(f'Q{s["q"]}({s["letter"]})({roman}): card answers {answers_of[key]}, scheme {ans}')
    if only:
        print('--only: the whole-sitting checks (every part carded, the totals) are skipped')
        return sit, cards, refusals
    missing = sorted(set(leaf) - set(seen))
    twice = sorted({k for k in seen if seen.count(k) > 1})
    if missing:
        refusals.append(f'printed parts with no card: {missing}')
    if twice:
        refusals.append(f'parts carded twice: {twice}')
    for q, qs in sit['questions'].items():
        if per_q.get(int(q)) != qs['schemeTotal']:
            refusals.append(f'Q{q}: cards total {per_q.get(int(q))}, scheme {qs["schemeTotal"]}')
    printed = P.cover_total(year)
    if sum(per_q.values()) != printed:
        refusals.append(f'cards total {sum(per_q.values())}, paper prints {printed}')
    return sit, cards, refusals


def update_tags(year, cards):
    tags = [t for t in json.load(open(TAGS)) if not (t['year'] == year and t['lang'] == 'ev')]
    entry = {'subjectId': SUBJECT, 'level': 'common', 'lang': 'ev', 'year': year,
             'fileid': f'{P.fileid(year)}.pdf', 'paperKey': 'single', 'q': []}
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
               'headingSource': 'curriculum.ts jc-geography outline (Junior Cycle Geography: strands of the specification)',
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
    only = None
    if '--only' in sys.argv:
        only = set(sys.argv[sys.argv.index('--only') + 1].split(','))
    sit, cards, refusals = build(year, only)
    for r in refusals:
        print('REFUSED', r)
    print(f'{year}: {len(cards)} cards, {sum(c["totalMarks"] for c in cards)} marks, {len(refusals)} refusals')
    if refusals or '--check' in sys.argv:
        sys.exit(1 if refusals else 0)
    old = json.load(open(DECK)) if os.path.exists(DECK) else []
    deck = sorted([c for c in old if c['year'] != year] + cards, key=lambda c: (-c['year'], c['id']))
    filings = update_filings(year, cards)
    outs = [(DECK, deck), (FILINGS, filings)]
    if not only:
        outs.append((TAGS, update_tags(year, cards)))
    for path, obj in outs:
        with open(path, 'w') as f:
            f.write(dump(obj))
    print('wrote', ' '.join(os.path.relpath(p, ROOT) for p, _ in outs))


if __name__ == '__main__':
    main()
