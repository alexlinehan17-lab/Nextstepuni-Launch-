#!/usr/bin/env python3
"""Junior Cycle Wood Technology: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_wood_technology_cards.py 2026 [--check]

The sitting file (jc-wood-technology-sittings/<year>.json) says how each printed part is carded: which printed
pictures go with it (cut whole from the paper, labels and all), the scheme's marking points for it, the scheme's own
sketch or ticked table that answers it (held back until the reveal) and where it is filed in the Topic Atlas. Nothing
in it is trusted: every line of a card's question is looked for in the paper's own text, every answer in the
scheme's, a ticked answer is read off the scheme's own ticks, and the marks must add up per question to the scheme's
totals and to the paper's printed total. A card that fails any of these is refused and nothing is written.

Marks are the scheme's as printed: "(1 each)" moves in ones; "(2 + 4)" is the first point at 2 and the second at 4,
in the printed order; a design graded in levels gives only the levels' marks. Nothing finer is made up.

Writes scripts/markbank/authored/jc-wood-technology.json (the sitting's cards replaced), the scheme's answer pictures
and their entries in components/MarkBank/figures-jc-wood-technology.json, the Topic Atlas filings for the cards the
deck build kept, and the sitting's entries in the Paper Trail topic tags (the English paper and, where Paper Trail
holds it, the Irish version of the same paper). Run it again after build-deck.mjs so the filings follow the built deck.
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fitz  # noqa: E402
import jc_wood_technology_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = P.SUBJECT
DECK = os.path.join(ROOT, f'scripts/markbank/authored/{SUBJECT}.json')
FILINGS = os.path.join(ROOT, f'scripts/atlas-model/filings/{SUBJECT}.json')
TAGS = os.path.join(ROOT, f'scripts/paper-trail/topic-tags/tags/{SUBJECT}.json')
BUILT = os.path.join(ROOT, f'components/MarkBank/cards/{SUBJECT}/common.ts')
FIGURES = os.path.join(ROOT, f'components/MarkBank/figures-{SUBJECT}.json')
SITTINGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{SUBJECT}-sittings')
CORPUS = os.path.join(ROOT, 'paper-trail-corpus/exampapers')
SEP = ' — '
ATTRIBUTION = 'As printed in the SEC Junior Cycle Wood Technology {year} Common Level paper — © State Examinations Commission.'
NOTE = 'The picture as the examination printed it, with its labels.'
DPI = 200          # an answer picture's resolution: the scheme sketches in fine lines
DARK = 120         # a tick pixel: every channel below this (the scheme's ticks are black)
ASKS = re.compile(r'(Name|State|Give|List|Describe|Draw|Complete|Indicate|Use|Using|With)\b')
# A sentence of a question's introduction that points at a picture ("The image shows a watch stand ...", "... as
# shown.") or leans on one ("A pillar drill is to be used to drill these holes."). The sitting's stemPictures names,
# for each such sentence of an introduction in order, the picture it is about, a list when it is about more than one
# ("The battery powered tool below was used to shape this former.": the tool and the former), or null when it is
# about none. A card that does not carry every picture a sentence names leaves the sentence out and keeps the
# introduction's other printed sentences (the desk's rule, 22 Dec 2026: an introduction never points at a picture
# the card does not show). Graphics' form, with the leaning sentence and the list added.
POINTS = re.compile(r'\bshown\b|\bshows?\b|\bopposite\b|\bbelow\b|\babove\b|\bacross\b|\bth(?:is|ese)\b', re.I)


def norm(text):
    """schemeText.mjs normalise(), with the tick and the subscripts the cards show read as the text layer has them."""
    text = text.replace('', '✓').replace('₁', '1').replace('₂', '2').lower()
    text = re.sub(r'[‐-―]', '-', text)
    return re.sub(r'[^a-z0-9Ā-ſЀ-ӿ]+', '', text)


def topics():
    """The strands' topics, read from curriculum.ts."""
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    ids = set(re.findall(rf'"id": "({SUBJECT}-\d+-\d+)"', src))
    return sorted(ids, key=lambda t: [int(x) for x in t.split('-')[3:]])


def paper_forms(year):
    """The paper's text in reading order, without a picture's own letters (which sit among the lines), and without
    an answer space's printed label, which can sit level with an ask's broken lines (2024 Q5(a)(iii) "Defect name:")."""
    lines = P.lines(year)
    label = re.compile(r'[A-Z][a-z]*( [a-z0-9]+)?:')
    return [''.join(norm(t) for (_, _, _, _, t) in lines),
            ''.join(norm(t) for (_, _, _, _, t) in lines if len(norm(t)) > 3),
            ''.join(norm(t) for (_, _, _, _, t) in lines if len(norm(t)) > 3 and not label.fullmatch(t.strip()))]


def scheme_forms(year):
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    md = re.sub(r'^## Page \d+\s*$', '', md, flags=re.M)
    no_lone = '\n'.join(line for line in md.split('\n') if not re.fullmatch(r'\s*\d{1,3}\s*', line))
    # The marks column printed on an answer's line ("• Brushing 2 marks").
    no_column = re.sub(r'[ \t]+\d{1,3} marks?[ \t]*$', '', no_lone, flags=re.M)
    return [norm(md), norm(no_lone), norm(no_column)]


def found(text, forms):
    n = norm(text)
    return bool(n) and any(n in f for f in forms)


def named(pic):
    return [] if pic is None else [pic] if isinstance(pic, str) else list(pic)


def carries(qs, spec, pic):
    """The card shows the named picture: it carries it, or the same printed picture (same page and box) under
    another name."""
    one = qs['sources'][pic]
    return any(s == pic or (qs['sources'][s]['p'], qs['sources'][s]['box']) == (one['p'], one['box'])
               for s in spec.get('sources', []))


def intro_lines(sit, qs, spec, key):
    """The introduction's printed lines this card shows: each pointing sentence only where the card carries every
    picture it names."""
    lines, pics = sit['stems'][key], sit.get('stemPictures', {}).get(key, [])
    pointing = [line for line in lines if POINTS.search(line)]
    if len(pics) != len(pointing):
        return lines
    keep = {line for line, pic in zip(pointing, pics) if all(carries(qs, spec, one) for one in named(pic))}
    return [line for line in lines if line not in pointing or line in keep]


def fractions(box, w, h):
    x0, y0, x1, y1 = box
    return [round(x0 / w, 4), round(y0 / h, 4), round(x1 / w, 4), round(y1 / h, 4)]


def source_material(year, src, doc):
    r = doc[src['p'] - 1].rect
    region = {'p': src['p'], 'r': fractions(src['box'], r.width, r.height)}
    if src.get('h'):
        region['h'] = [fractions(hole, r.width, r.height) for hole in src['h']]
    return {'kind': 'source-illustration', 'label': 'Image', 'title': src['title'], 'pages': [src['p']],
            'regions': [region], 'attribution': ATTRIBUTION.format(year=year), 'presentationNote': NOTE}


def slug(text, words=4):
    stop = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'by', 'for', 'is', 'are', 'one', 'two', 'this', 'from',
            'on', 'that', 'how', 'with', 'its', 'give', 'name', 'state', 'list', 'describe'}
    kept = [w for w in re.findall(r'[a-z0-9]+', text.lower().replace('’', '')) if w not in stop]
    return '-'.join(kept[:words])


def make_row(spec, ids):
    kind = spec['kind']
    base = slug(spec['verbatim'].split(SEP)[0]) or kind
    rid, n = base, 2
    while rid in ids:
        rid, n = f'{base}-{n}', n + 1
    ids.add(rid)
    row = {'id': rid, 'kind': kind, 'verbatim': spec['verbatim']}
    if kind == 'anyN':
        # "(2 + 4)": the points at their printed values, in the printed order (desk, 16 Dec 2026).
        g = dict(spec['group'])
        steps = g.get('perOptionSteps')
        if steps:
            assert len(steps) == g['claimMax'] and g['perOption'] == steps[0], spec['verbatim']
        row['marks'] = sum(steps) if steps else g['claimMax'] * g['perOption']
        if spec.get('openList'):
            # The scheme's "Any other appropriate …" (or its list running on "…").
            row['openList'] = True
        row['group'] = g
    else:
        row['marks'] = spec['marks']
    if spec.get('contextNote'):
        row['contextNote'] = '\n'.join(spec['contextNote'])
    if spec.get('each'):
        # "(1 each)": the row moves in its printed unit.
        assert spec['marks'] % spec['each'] == 0, spec['verbatim']
        row['permittedMarks'] = list(range(0, spec['marks'] + 1, spec['each']))
    elif spec.get('steps'):
        # A design graded in levels: only the levels' marks.
        row['permittedMarks'] = list(spec['steps'])
    if spec.get('route'):
        row['route'] = spec['route']
    if spec.get('ask'):
        row['ask'] = True
    return row


def part_key(lf):
    return '-'.join(x for x in (lf['label'], lf['roman']) if x)


def paren(p):
    return ''.join(f'({x})' for x in p.split('-') if x)


def card_id(year, q, parts):
    if len(parts) > 1 and all('-' in p for p in parts) and len({p.split('-')[0] for p in parts}) == 1:
        return f'{SUBJECT}-{year}-cl-q{q}-{parts[0]}-' + '-'.join(p.split('-')[1] for p in parts[1:])
    return f'{SUBJECT}-{year}-cl-q{q}-' + '-'.join(parts)


def card_ref(year, q, parts):
    if len(parts) == 1:
        return f'{year} CL Q{q}{paren(parts[0])}'
    return f'{year} CL Q{q}{paren(parts[0])}–({parts[-1].split("-")[-1]})'


def scheme_ticks(year, page, grid):
    """The scheme's ticks, top to bottom: for each row of the sitting file's grid (page points), the column whose
    cell holds the tick. The ticks are printed in black inside a picture, so they are counted as dark pixels."""
    doc = fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf'))
    pg = doc[page - 1]

    def ink(x0, y0, x1, y1):
        pix = pg.get_pixmap(dpi=300, clip=fitz.Rect(x0, y0, x1, y1))
        s, n = pix.samples, pix.n
        return sum(1 for i in range(0, len(s), n) if max(s[i:i + 3]) < DARK)
    said = []
    for y0, y1 in grid['rows']:
        counts = {name: ink(x0, y0, x1, y1) for name, (x0, x1) in grid['cols'].items()}
        best = max(counts, key=counts.get)
        rest = max([v for k, v in counts.items() if k != best], default=0)
        said.append(best if counts[best] > 50 and counts[best] > 4 * rest else None)
    return said


def scheme_letters(year, picture, text, key):
    """The letters the scheme prints in its picture of the question's list (2025 Q1(b)), top to bottom, against
    the list's printed lines in the paper's order: the scheme copies the paper's list and writes a letter by each."""
    meanings = {k['meaning'] for k in key}
    listed = [line for line in text if line in meanings]
    with fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf')) as doc:
        words = [w for w in doc[picture['p'] - 1].get_text('words')
                 if fitz.Rect(w[:4]) in fitz.Rect(picture['box']) and re.fullmatch(r'[A-Z]', w[4])]
    letters = [w[4] for w in sorted(words, key=lambda w: (round(w[1]), w[0]))]
    return dict(zip(letters, listed)) if len(letters) == len(listed) else {}


def build(year):
    sit = json.load(open(os.path.join(SITTINGS, f'{year}.json')))
    leaves = P.summary(year)['leaves']
    leaf = {(int(lf['q']), part_key(lf)): lf for lf in leaves}
    pforms, sforms = paper_forms(year), scheme_forms(year)
    known = set(topics())
    paper = fitz.open(P.paper_path(year))
    cards, refusals, seen = [], [], []
    per_q = {}
    ticks = {}
    for spec in sit['cards']:
        q, parts = spec['q'], spec['parts']
        qs = sit['questions'][str(q)]
        cid, ref = card_id(year, q, parts), card_ref(year, q, parts)
        for p in parts:
            if (q, p) not in leaf:
                refusals.append(f'{cid}: Q{q}{paren(p)} is not a printed part')
            seen.append((q, p))
        qtext = '\n'.join(spec['text'])
        # The question's introduction first, then the part's own lead-in, each printed line kept (Wood is in
        # stemText.ts's stemKeepsPrintedBreaks since release 5).
        for key in spec.get('stem', []):
            pointing = [line for line in sit['stems'][key] if POINTS.search(line)]
            pics = sit.get('stemPictures', {}).get(key, [])
            if len(pics) != len(pointing):
                refusals.append(f'{cid}: the introduction {key} has {len(pointing)} sentence(s) pointing at a picture; '
                                f'name each in stemPictures ({len(pics)} named)')
            for one in (one for pic in pics for one in named(pic)):
                if one not in qs['sources']:
                    refusals.append(f'{cid}: stemPictures names {one}, not a picture of Q{q}')
        intro = {key: intro_lines(sit, qs, spec, key) for key in spec.get('stem', [])}
        groups = [key for key in spec.get('stem', []) if intro[key]]
        stem = [line for key in groups for line in intro[key]]
        for line in spec['text'] + stem:
            if not found(line.lstrip('• '), pforms):
                refusals.append(f'{cid}: not in the paper: {line[:90]}')
        ids, rows = set(), []
        # A tick the scheme prints only inside its picture (a ticked table, a ticked box): the rows that name it are
        # read off the picture's own pixels below, not found in the scheme's words (woodTechnologyScheme.mjs).
        ticked = set()
        if spec.get('tick') and spec.get('answerPicture'):
            ticked = {0} if spec.get('choices') else set(range(len(spec['rows'])))
        for i, r in enumerate(spec['rows']):
            row = make_row(r, ids)
            if r.get('ask'):
                # The part's own words, answered by the scheme's own picture (a sketch).
                if norm(r['verbatim']) not in norm(qtext) or not spec.get('answerPicture'):
                    refusals.append(f'{cid}: an ask row must be the card\'s own words, answered by the scheme\'s picture')
            elif i in ticked:
                pass
            else:
                claims = list(r['group']['options']) if r['kind'] == 'anyN' else [r['verbatim']]
                claims += r.get('contextNote', [])
                for c in claims:
                    if not found(c, sforms):
                        refusals.append(f'{cid}: not in the scheme: {c[:90]}')
            rows.append(row)
        if spec.get('choices'):
            opts = spec['choices']
            if spec['text'][-len(opts):] != opts:
                refusals.append(f'{cid}: the options are not the last lines of the question')
            # The answer is the first row; a reason the part also asks for follows it (2023 Q3(a)).
            if not rows or (rows[0]['verbatim'] not in opts and not rows[0].get('ask')):
                refusals.append(f'{cid}: the answer {rows[0]["verbatim"]} is not one of the options')
        read = {}  # letter -> meaning, read from the scheme's own picture where it prints no words for it
        table, lead = None, len(spec['text'])  # a printed tick table's column heads; where its rows start
        if spec.get('tick'):
            t = spec['tick']
            grid = t.get('grid', str(t['p']))  # a page with two ticked pictures names each grid (2023 page 9)
            if grid not in ticks:
                ticks[grid] = scheme_ticks(year, t['p'], sit['tickGrids'][grid])
            said = ticks[grid]
            if said != t['says']:
                refusals.append(f'{cid}: the scheme ticks {said}, the card says {t["says"]}')
            elif spec.get('choices'):
                # A tick against one of the printed options: the ticked line is the card's answer.
                marked = [i for i, s in enumerate(said) if s]
                alt = (spec.get('answerPicture') or {}).get('alt', '')
                # The card's first row names the ticked line, and where the tick is only in the scheme's picture
                # (2022 Q4(a)(ii), 2025 Q2(a)) that picture's description names it too.
                ok = (len(marked) == 1 and not rows[0].get('ask') and spec['choices'][marked[0]] == rows[0]['verbatim']
                      and (0 not in ticked or f'ticks {rows[0]["verbatim"]}.' in alt))
                if ok and len((spec.get('labels') or {}).get('labelKey', [])) == 1:
                    # The one lettered part is the ticked line (2025 Q2(a): "Identify the wood defect, labelled A").
                    read[spec['labels']['labelKey'][0]['letter']] = spec['choices'][marked[0]]
                if not ok:
                    refusals.append(f'{cid}: the scheme ticks line {marked}, the card answers {rows[0]["verbatim"]}')
            else:
                # One marking row a printed line of the table, naming the column the scheme ticks against it
                # ("Manufactured boards grow naturally — False"), and the picture's description gives the same tick.
                # Each row takes the table's column heads as buttons (partChoices, rows "1", "2", ...: Business
                # Studies' form, release 5). The heads are the scheme grid's columns, each found in the paper; the
                # rows are the question's last lines; the lead-in and instruction above the table join the stem.
                alt = (spec.get('answerPicture') or {}).get('alt', '')
                table, lead = list(sit['tickGrids'][grid]['cols']), len(spec['text']) - len(rows)
                lines = spec['text'][lead:]
                if (lead < 1 or len(rows) != len(said) or not spec.get('answerPicture')
                        or any(r.get('ask') or s not in table or r['verbatim'] != f'{line}{SEP}{s}'
                               for r, line, s in zip(rows, lines, said))):
                    refusals.append(f'{cid}: a tick table\'s rows must be the question\'s last lines, '
                                    'each naming the column the scheme ticks')
                elif any(f'. {line}: {s}.' not in alt for line, s in zip(lines, said)):
                    refusals.append(f'{cid}: the answer picture\'s description does not give the scheme\'s ticks')
                for col in table:
                    if not found(col, pforms):
                        refusals.append(f'{cid}: column head not in the paper: {col}')
        total = sum(r['marks'] for r in rows if not r.get('route') or r.get('route') == 'a')
        per_q[q] = per_q.get(q, 0) + total
        if spec['topic'] not in known:
            refusals.append(f'{cid}: unknown topic {spec["topic"]}')
        card = {'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': 'common', 'section': f'Q{q}', 'questionRef': ref,
                'topicId': spec['topic'], 'conceptId': f'{SUBJECT}-{spec["concept"]}', 'questionText': qtext}
        if spec.get('choices'):
            card['questionChoices'] = spec['choices']
        if groups:
            card['stem'] = '\n\n'.join('\n'.join(intro[key]) for key in groups)
        if table:
            card['questionText'] = '\n'.join(line for row in spec['text'][lead:] for line in [row, *table])
            card['stem'] = '\n\n'.join(x for x in [card.get('stem'), '\n'.join(spec['text'][:lead])] if x)
            card['partChoices'] = [{'part': str(i + 1), 'options': table} for i in range(len(spec['text']) - lead)]
        if spec.get('sketchNote'):
            # The scheme gives each step (or characteristic) one sum for its note and its sketch together, and the
            # card keeps the scheme's words as one button each; our own line says what to do with half an answer.
            n = spec['sketchNote']
            # The noun is the paper's, or the scheme's where the paper asks for a "process" (2025 Q1(c): "Any other
            # appropriate step").
            asked = ' '.join(spec['text'])
            if 'notes and' not in asked or not (n['noun'] in asked or found(f'Any other appropriate {n["noun"]}', sforms)):
                refusals.append(f'{cid}: a sketch note belongs on a part that asks for notes and sketches of {n["noun"]}s')
            each = f'In ({n["part"]}), each' if n.get('part') else 'Each'
            card['practiceNotes'] = [f'{each} {n["noun"]} needs a note and a sketch. If you gave only one of the two, '
                                     'choose your own grade below.']
        labels = spec.get('labels')
        if labels:
            # A picture whose letters the part names travels as the question figure with the key to its letters
            # (a source region cannot carry one); it is not shown again as a source.
            card.update({'questionFigureKey': paper_key(year, q, parts), 'questionFigureIncludesPrompt': False,
                         'labelKey': labels['labelKey']})
            if labels['source'] not in spec['sources']:
                refusals.append(f'{cid}: the lettered picture {labels["source"]} is not one of the card\'s sources')
            alt = (spec.get('answerPicture') or {}).get('alt', '')
            if not read and spec.get('answerPicture'):
                read = scheme_letters(year, spec['answerPicture'], spec['text'], labels['labelKey'])
            for k in labels['labelKey']:
                # A meaning the scheme gives only in its picture (letters against a printed list, a ticked box) is
                # one of the question's printed lines, the scheme's picture puts that letter against it, and the
                # description of that picture names it.
                printed = (k['meaning'] in spec['text'] and read.get(k['letter']) == k['meaning']
                           and f'{k["letter"]}: {k["meaning"]}.' in alt)
                # A letter the scheme never names (2022 Q1(c)(ii): "the function of part labelled A on the saw") is
                # keyed by where it points, and only on the part that asks about it, which never shows its own key.
                unnamed = k['letter'] in labels.get('unnamed', []) and k['askedInThisQuestion']
                if not printed and not unnamed and not found(k['meaning'], sforms):
                    refusals.append(f'{cid}: label meaning not in the scheme: {k["meaning"]}')
        srcs = [source_material(year, qs['sources'][s], paper) for s in spec['sources']
                if not labels or s != labels['source']]
        if srcs:
            card['sourceMaterial'] = srcs[0]
        if len(srcs) > 1:
            card['additionalSourceMaterials'] = srcs[1:]
        card.update({'kind': 'question', 'totalMarks': total, 'tariffModel': {'kind': 'fixed'}, 'rows': rows,
                     'schemePages': spec['schemePages']})
        if spec.get('answerPicture'):
            # The scheme's own sketch or ticked table, shown after the reveal.
            card['figureKey'] = answer_key(year, q, parts)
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
    printed = P.cover_total(year)
    if sum(per_q.values()) != printed:
        refusals.append(f'cards total {sum(per_q.values())}, paper prints {printed}')
    return sit, cards, refusals


def update_tags(year, cards):
    """The English paper's entry, and the same topics on the Irish version of the paper where Paper Trail holds it
    (the same questions, set in Irish): both replace the sitting's old entries."""
    tags = json.load(open(TAGS)) if os.path.exists(TAGS) else []
    tags = [t for t in tags if t['year'] != year]
    qs = []
    for q in sorted({int(c['section'][1:]) for c in cards}):
        counts = {}
        for c in cards:
            if c['section'] == f'Q{q}':
                counts[c['topicId']] = counts.get(c['topicId'], 0) + c['totalMarks']
        ranked = sorted(counts, key=lambda t: (-counts[t], t))
        item = {'n': str(q), 'primary': ranked[0]}
        if len(ranked) > 1:
            item['secondary'] = ranked[1]
        qs.append(item)
    for lang in ('ev', 'iv'):
        fileid = P.fileid(year)[:-2] + lang.upper()
        if lang == 'iv' and not os.path.exists(os.path.join(CORPUS, str(year), f'{fileid}.pdf')):
            continue
        tags.append({'subjectId': SUBJECT, 'level': 'common', 'lang': lang, 'year': year, 'fileid': f'{fileid}.pdf',
                     'paperKey': 'single', 'q': [dict(item) for item in qs]})
    tags.sort(key=lambda t: (t['year'], t['lang']))
    return tags


def update_filings(year, cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': f'curriculum.ts {SUBJECT} outline (Junior Cycle Wood Technology: strands of the specification)',
               'groups': [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': topics()}],
               'asks': {}}
    for group in fil['groups']:
        group['topics'] = topics()
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
    fil['asks'] = {k: v for k, v in fil['asks'].items() if f'-{year}-cl-' not in k}
    for c in cards:
        if c['id'] in built:
            fil['asks'][c['id']] = [[c['topicId']], 'r1']
    fil['asks'] = dict(sorted(fil['asks'].items()))
    return fil


def answer_key(year, q, parts):
    return f'{SUBJECT}-{year}-CL-scheme-q{q}-' + '-'.join(parts)


def paper_key(year, q, parts):
    return f'{SUBJECT}-{year}-CL-paper-q{q}-' + '-'.join(parts)


def save(rel, pix):
    os.makedirs(os.path.join(ROOT, 'public', os.path.dirname(rel)), exist_ok=True)
    pix.save(os.path.join(ROOT, 'public', rel))
    return hashlib.md5(open(os.path.join(ROOT, 'public', rel), 'rb').read()).hexdigest()


def answer_pictures(year, sit):
    """Cut each answer picture from the scheme page, and each lettered question picture from the paper, and record
    them in the subject's figure manifest."""
    manifest = json.load(open(FIGURES)) if os.path.exists(FIGURES) else {}
    manifest = {k: v for k, v in manifest.items() if v.get('year') != year}
    with fitz.open(P.paper_path(year)) as doc:
        for spec in sit['cards']:
            labels = spec.get('labels')
            if not labels:
                continue
            key = paper_key(year, spec['q'], spec['parts'])
            src = sit['questions'][str(spec['q'])]['sources'][labels['source']]
            rel = f'exam-figures/{SUBJECT}/markbank/{key}.png'
            pix = doc[src['p'] - 1].get_pixmap(dpi=DPI, clip=fitz.Rect(*src['box']))
            for hx0, hy0, hx1, hy1 in src.get('h', []):
                # The source's holes, painted white here as the card paints them (2024 Q1(c): the ask beside tool C).
                k = DPI / 72
                pix.set_rect(fitz.IRect(int(hx0 * k), int(hy0 * k), int(hx1 * k) + 1, int(hy1 * k) + 1) & pix.irect,
                             (255, 255, 255))
            md5 = save(rel, pix)
            manifest[key] = {'src': '/' + rel, 'md5': md5, 'alt': labels['alt'],
                             'lettersVisible': [k['letter'] for k in labels['labelKey']], 'labelMeanings': [],
                             'questionRef': card_ref(year, spec['q'], spec['parts']), 'year': year, 'level': 'common',
                             'attribution': f'SEC Junior Cycle Wood Technology {year} Common Level examination paper — © State Examinations Commission'}
    with fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf')) as doc:
        for spec in sit['cards']:
            pic = spec.get('answerPicture')
            if not pic:
                continue
            key = answer_key(year, spec['q'], spec['parts'])
            rel = f'exam-figures/{SUBJECT}/markbank/{key}.png'
            pix = doc[pic['p'] - 1].get_pixmap(dpi=pic.get('dpi', DPI), clip=fitz.Rect(*pic['box']))
            k = pic.get('dpi', DPI) / 72
            for hx0, hy0, hx1, hy1 in pic.get('h', []):
                # Print of another part inside the box: painted white, as a source hole is (page pixels: pix.irect).
                hole = fitz.IRect(int(hx0 * k), int(hy0 * k), int(hx1 * k) + 1, int(hy1 * k) + 1) & pix.irect
                pix.set_rect(hole, (255, 255, 255))
            md5 = save(rel, pix)
            manifest[key] = {'src': '/' + rel, 'md5': md5, 'alt': pic['alt'], 'solution': True, 'lettersVisible': [],
                             'labelMeanings': [], 'questionRef': card_ref(year, spec['q'], spec['parts']), 'year': year,
                             'level': 'common', 'schemePage': pic['p'],
                             'attribution': f'SEC Junior Cycle Wood Technology {year} Common Level marking scheme — © State Examinations Commission'}
    return dict(sorted(manifest.items()))


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def main():
    year = int(sys.argv[1])
    sit, cards, refusals = build(year)
    for r in refusals:
        print('REFUSED', r)
    print(f'{year}: {len(cards)} cards, {sum(c["totalMarks"] for c in cards)} marks, {len(refusals)} refusals')
    if refusals or '--check' in sys.argv:
        sys.exit(1 if refusals else 0)
    old = json.load(open(DECK)) if os.path.exists(DECK) else []
    deck = sorted([c for c in old if c['year'] != year] + cards, key=lambda c: (-c['year'], c['id']))
    writes = [(DECK, deck), (FILINGS, update_filings(year, cards)), (TAGS, update_tags(year, cards)),
              (FIGURES, answer_pictures(year, sit))]
    for path, obj in writes:
        with open(path, 'w') as f:
            f.write(dump(obj) if path != TAGS else dump(obj).rstrip('\n'))
    print('wrote', *(os.path.relpath(p, ROOT) for p, _ in writes))


if __name__ == '__main__':
    main()
