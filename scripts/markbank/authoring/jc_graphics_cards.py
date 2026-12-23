#!/usr/bin/env python3
"""Junior Cycle Graphics: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_graphics_cards.py 2026 [--check]

The sitting file (jc-graphics-sittings/<year>.json) says how each printed part is carded: which parts share a card
and why, which printed drawings go with it (cut whole from the paper, with any print that belongs elsewhere blanked),
the scheme's marking steps for it, the scheme's finished drawing that answers it and where it is filed in the Topic
Atlas. Nothing in it is trusted: every line of a card's question is looked for in the paper's own text, every step in
the scheme's, a true-or-false answer is read off the scheme's own ticks, and the marks must add up per question to
the scheme's totals and to the paper's printed total. A card that fails any of these is refused and nothing is
written.

Marks are the scheme's steps as printed: a step printed as one value ("Triangle outline (3 marks)") is the examiner's
to award up to that value; "(4 x 1 mark)" moves in ones, and so does a count equal to its marks ("8 lines (8 marks)");
a printed list ("(2, 1, 1)") gives the sums of its own items; one sum of 3 or more for a drawing judged as a whole
("Sketch (6 marks)") gives every whole mark up to it; a single right answer stays one tick. Nothing finer is made up.

Writes scripts/markbank/authored/jc-graphics.json (the sitting's cards replaced), the scheme's answer drawings and
their entries in components/MarkBank/figures-jc-graphics.json (held back until the reveal), the Topic Atlas filings
for the cards the deck build kept, and the sitting's entry in the Paper Trail topic tags. Run it again after
build-deck.mjs so the filings follow the built deck.
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fitz  # noqa: E402
import jc_graphics_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = P.SUBJECT
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-graphics.json')
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-graphics.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-graphics.json')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-graphics/common.ts')
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-graphics.json')
SITTINGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jc-graphics-sittings')
SEP = ' — '
ATTRIBUTION = 'As printed in the SEC Junior Cycle Graphics {year} Common Level paper — © State Examinations Commission.'
NOTE = 'The drawing as the examination printed it, with every given line, letter and measurement.'
DPI = 200          # an answer drawing's resolution: the scheme draws in fine lines
GREEN = 60         # a tick pixel: green above red and blue by this much
DARK = 100         # a black tick pixel (tickGrids "ink": "dark"): every channel below this
INSET = 1.5        # points a black tick's box is drawn in by, to leave its outline out of the count
COUNT = re.compile(r'(?<![\w.=])(\d+) (?!marks?\b)[a-z]+', re.I)   # a printed count of things: "8 lines"


def norm(text):
    """schemeText.mjs normalise(), with the subscripts the cards show (AB₁) read as the paper's text layer has them."""
    text = text.replace('', '✓').replace('₁', '1').replace('₂', '2').lower()
    text = text.replace('°', '0')
    text = re.sub(r'[‐-―]', '-', text)
    return re.sub(r'[^a-z0-9Ā-ſЀ-ӿ]+', '', text)


def topics():
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    ids = set(re.findall(r'"id": "(jc-graphics-\d+-\d+)"', src))
    return sorted(ids, key=lambda t: [int(x) for x in t.split('-')[2:]])


def paper_forms(year):
    """The paper's text in reading order, and each page's two halves apart (a drawing's letters sit among the lines
    of the words beside it)."""
    lines = P.lines(year)
    forms = [''.join(norm(t) for (_, _, _, _, t) in lines)]
    for half in (lambda x: x < P.COLUMN, lambda x: x >= P.COLUMN):
        forms.append(''.join(norm(t) for (_, x, _, _, t) in lines if half(x)))
    # Without a drawing's own letters ("D", "a, b"), which the text layer sets between two lines of a sentence.
    forms.append(''.join(norm(t) for (_, _, _, _, t) in lines if len(norm(t)) > 3))
    return forms


def scheme_forms(year):
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    md = re.sub(r'^## Page \d+\s*$', '', md, flags=re.M)
    no_lone = '\n'.join(line for line in md.split('\n') if not re.fullmatch(r'\s*\d{1,3}\s*', line))
    # The marks column printed before a step ("3 Divide circle (1 mark)").
    no_column = re.sub(r'^\s*\d{1,3}[ \t]+(?=\D)', '', no_lone, flags=re.M)
    return [norm(md), norm(no_lone), norm(no_column)]


def found(text, forms):
    n = norm(text)
    return bool(n) and any(n in f for f in forms)


def page_size(doc, p):
    r = doc[p - 1].rect
    return r.width, r.height


def fractions(box, w, h):
    x0, y0, x1, y1 = box
    return [round(x0 / w, 4), round(y0 / h, 4), round(x1 / w, 4), round(y1 / h, 4)]


def source_material(year, src, doc):
    w, h = page_size(doc, src['p'])
    region = {'p': src['p'], 'r': fractions(src['box'], w, h)}
    if src.get('h'):
        region['h'] = [fractions(hole, w, h) for hole in src['h']]
    out = {'kind': 'source-illustration', 'label': 'Drawing', 'title': src['title'], 'pages': [src['p']],
           'regions': [region], 'attribution': ATTRIBUTION.format(year=year), 'presentationNote': NOTE}
    if src.get('measure'):
        # Measured with drawing instruments: the reader's ruler works on the printed scale.
        out['measurementRequired'] = True
    return out


def slug(text, words=4):
    kept = re.findall(r'[a-z0-9]+', text.lower())
    return '-'.join(kept[:words])


def sums(items):
    out = {0}
    for m in items:
        out = {s + v for s in out for v in (0, m)}
    return sorted(out)


def make_row(spec, ids):
    claim = spec.get('claim')
    verbatim = spec['verbatim']
    if claim:
        # A step under one of the scheme's sub-heads ("(i) Elevation", "(iii) Parabola"): named by its sub-head.
        verbatim = verbatim[:-len(claim)].rstrip(': ') + SEP + claim
    base = slug(claim or verbatim) or spec['kind']
    rid, n = base, 2
    while rid in ids:
        rid, n = f'{base}-{n}', n + 1
    ids.add(rid)
    row = {'id': rid, 'kind': spec['kind'], 'verbatim': verbatim, 'marks': spec['marks']}
    if spec.get('each'):
        # "(4 x 1 mark)": the step moves in its printed unit.
        assert spec['marks'] % spec['each'] == 0, verbatim
        row['permittedMarks'] = list(range(0, spec['marks'] + 1, spec['each']))
    elif spec.get('list'):
        # "(2, 1, 1)": the sums of the printed items.
        assert sum(spec['list']) == spec['marks'], verbatim
        row['permittedMarks'] = sums(spec['list'])
    elif (m := COUNT.search(verbatim)) and int(m.group(1)) == spec['marks'] > 1:
        # "8 lines (8 marks)": a printed count equal to its marks is a mark a line, as "(8 x 1 mark)" is (desk, 16 Dec).
        row['permittedMarks'] = list(range(0, spec['marks'] + 1))
    elif spec['marks'] >= 3 and not spec.get('single'):
        # One sum for a drawing judged as a whole ("Sketch (6 marks)", "Presentation (3 marks)"): every whole mark up
        # to it, so a half-right drawing is not nothing or everything (desk rule, 16 Dec). A single right answer (a
        # name, a number, a letter, a tick) is marked single in the sitting file and stays one tick, as do 1 and 2.
        # An ask row is judged the same way: 2022 Q5(a) prints only "(6 marks)" for a sketch, so its step is the
        # part's own instruction, and a sketch is still a drawing judged as a whole.
        row['permittedMarks'] = list(range(0, spec['marks'] + 1))
    if spec.get('ask'):
        row['ask'] = True
    return row


def part_key(lf):
    return '-'.join(x for x in (lf['label'], lf['roman']) if x)


# A sentence of a question's introduction that points at a picture ("Shown below is a 3D model of an action camera.",
# "The image across shows a toy helicopter packaged for display."). The sitting's stemPictures names, for each such
# sentence of an introduction in order, the picture it is about (null: it points at no picture, as "complete the
# sentences below"). A card that does not carry that picture leaves the sentence out and keeps the introduction's other
# printed sentences (the desk's rule, 22 Dec 2026: an introduction never points at something the card does not show).
POINTS = re.compile(r'\bshown\b|\bshows?\b|\bopposite\b|\bbelow\b|\babove\b|\bacross\b', re.I)


def carries(qs, spec, pic):
    """The card shows the named picture: it carries it, or the same printed picture (same page and box) under
    another name (2023 Q1(b)(ii)'s clock to measure is the clock Q1(b)(i) shows)."""
    named = qs['sources'][pic]
    return any(s == pic or (qs['sources'][s]['p'], qs['sources'][s]['box']) == (named['p'], named['box'])
               for s in spec['sources'])


def intro_lines(sit, qs, spec, key):
    lines, pics = sit['stems'][key], sit.get('stemPictures', {}).get(key, [])
    pointing = [line for line in lines if POINTS.search(line)]
    if len(pics) != len(pointing):
        return lines
    keep = {line for line, pic in zip(pointing, pics) if pic is not None and not carries(qs, spec, pic)}
    return [line for line in lines if line not in keep]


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


def scheme_ticks(year, page, grid=None):
    """The scheme's true-or-false answers, top to bottom: each row's drawn boxes under the True and False headers,
    and which of them holds the green tick (the ticks are pictures, so they are counted by their colour). When the
    scheme prints the whole block as a picture (2025), there are no words or boxes to find: the sitting file's
    tickGrids gives the True and False columns and the rows, in the page's points, and the same count is made there.
    A grid with "ink": "dark" (2022, whose ticks are printed in black) counts dark pixels instead, inside each box
    drawn in by INSET points so its own outline is not counted."""
    doc = fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf'))
    pg = doc[page - 1]
    boxes = []
    if grid:
        for y0, y1 in grid['rows']:
            for name, (x0, x1) in grid['cols'].items():
                boxes.append((round(y0), name, fitz.Rect(x0, y0, x1, y1)))
    heads = {}
    for x0, y0, x1, y1, word, *_ in ([] if grid else pg.get_text('words')):
        if word in ('True', 'False'):
            heads[word] = ((x0 + x1) / 2, y1)
    for d in ([] if grid else pg.get_drawings()):
        r = d['rect']
        if 10 <= r.width <= 20 and 8 <= r.height <= 16:
            for name, (cx, hy) in heads.items():
                if abs((r.x0 + r.x1) / 2 - cx) < 12 and r.y0 > hy:
                    boxes.append((round(r.y0), name, r))
    pix = pg.get_pixmap(dpi=300)
    k = 300 / 72

    dark = bool(grid) and grid.get('ink') == 'dark'

    def green(r):
        if dark:
            r = fitz.Rect(r.x0 + INSET, r.y0 + INSET, r.x1 - INSET, r.y1 - INSET)
        n = 0
        for y in range(int(r.y0 * k), int(r.y1 * k)):
            for x in range(int(r.x0 * k), int(r.x1 * k)):
                cr, cg, cb = pix.pixel(x, y)[:3]
                n += (max(cr, cg, cb) < DARK) if dark else (cg > cr + GREEN and cg > cb + GREEN)
        return n
    rows = {}
    for y, name, r in boxes:
        key = next((k2 for k2 in rows if abs(k2 - y) <= 4), y)
        rows.setdefault(key, {})[name] = max(rows.get(key, {}).get(name, 0), green(r))
    said = []
    for y in sorted(rows):
        t, f = rows[y].get('True', 0), rows[y].get('False', 0)
        said.append('True' if t > 20 and t > 4 * f else 'False' if f > 20 and f > 4 * t else None)
    return said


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
        # The paper's general instructions first, each on its own line, then a gap and the question's own lead-in,
        # one printed line to a line (stemText.ts keeps Graphics' breaks).
        groups = sorted(spec.get('stem', []), key=lambda k: k != 'given')
        for key in groups:
            pointing = [line for line in sit['stems'][key] if POINTS.search(line)]
            pics = sit.get('stemPictures', {}).get(key, [])
            if len(pics) != len(pointing):
                refusals.append(f'{cid}: the introduction {key} has {len(pointing)} sentence(s) pointing at a picture; '
                                f'name each in stemPictures ({len(pics)} named)')
            for pic in pics:
                if pic is not None and pic not in qs['sources']:
                    refusals.append(f'{cid}: stemPictures names {pic}, not a picture of Q{q}')
        intro = {key: intro_lines(sit, qs, spec, key) for key in groups}
        groups = [key for key in groups if intro[key]]
        stem = [line for key in groups for line in intro[key]]
        for line in spec['text'] + stem:
            if not found(re.sub(r'^\([a-z]+\) ', '', line).lstrip('• '), pforms):
                refusals.append(f'{cid}: not in the paper: {line[:90]}')
        ids, rows = set(), []
        for r in spec['rows']:
            row = make_row(r, ids)
            if r.get('labelFrom') == 'paper':
                # A table the scheme prints as a picture with only its answers as text (2025 Q1(a)): the label is the
                # paper's own term, looked for in the paper; the answers are checked together below (claimsFollow).
                if not r.get('claim') or not spec.get('claimsFollow'):
                    refusals.append(f'{cid}: a paper-labelled row needs its claim and the card\'s claimsFollow')
                elif not found(r['verbatim'][:-len(r['claim'])].rstrip(': '), pforms):
                    refusals.append(f'{cid}: label not in the paper: {r["verbatim"][:90]}')
            elif not r.get('ask'):
                # A true-or-false answer is read off the scheme's own tick below; 2025 prints that block as a picture,
                # with no words to find.
                if not spec.get('tick') and not found(r.get('claim') or r['verbatim'], sforms):
                    refusals.append(f'{cid}: not in the scheme: {r["verbatim"][:90]}')
                if r.get('claim') and not found(r['verbatim'][:-len(r['claim'])].rstrip(': '), sforms):
                    refusals.append(f'{cid}: sub-head not in the scheme: {r["verbatim"][:90]}')
            elif norm(r['verbatim']) not in norm(qtext) or not spec.get('answerPicture'):
                refusals.append(f'{cid}: an ask row must be the card\'s own words, answered by the scheme\'s drawing')
            rows.append(row)
        if spec.get('claimsFollow'):
            # The answers in the scheme's own order straight after its heading for the part, and the labels in the
            # paper's own order: so each answer sits against the term the scheme's table puts it against.
            labelled = [r for r in spec['rows'] if r.get('labelFrom') == 'paper']
            if not labelled or not found(spec['claimsFollow'] + ' ' + ' '.join(r['claim'] for r in labelled), sforms):
                refusals.append(f'{cid}: the answers do not follow "{spec["claimsFollow"]}" in the scheme in this order')
            if not found(' '.join(r['verbatim'][:-len(r['claim'])].rstrip(': ') for r in labelled), pforms):
                refusals.append(f'{cid}: the labels are not in the paper in this order')
        if spec.get('choices'):
            opts = spec['choices']
            if spec['text'][-len(opts):] != opts:
                refusals.append(f'{cid}: the options are not the last lines of the question')
            # A tick printed only in a picture (2025 Q1(b)) is the card's ask row; its answer is the tick read below.
            answer = (spec.get('tick') or {}).get('says') or rows[0]['verbatim']
            if len(rows) != 1 or answer not in opts:
                refusals.append(f'{cid}: the answer {answer} is not one of the options')
        if spec.get('tick'):
            t = spec['tick']
            if t['p'] not in ticks:
                ticks[t['p']] = scheme_ticks(year, t['p'], sit.get('tickGrids', {}).get(str(t['p'])))
            said = ticks[t['p']][t['row']] if t['row'] < len(ticks[t['p']]) else None
            # The deck traces a point row in the scheme's text, and a tick printed in a picture is not text (2025
            # Q1(b)): there the part's own statement is an ask row, the answer is the scheme's ticked row shown after
            # the reveal, and the tick read here must be the one the picture's description gives.
            says = t.get('says') or rows[0]['verbatim']
            alt = (spec.get('answerPicture') or {}).get('alt', '')
            if said != says or (t.get('says') and not alt.endswith(f': {says}.')):
                refusals.append(f'{cid}: the scheme ticks {said}, the card says {says}')
        total = sum(r['marks'] for r in rows)
        per_q[q] = per_q.get(q, 0) + total
        if spec['topic'] not in known:
            refusals.append(f'{cid}: unknown topic {spec["topic"]}')
        card = {'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': 'common', 'section': f'Q{q}', 'questionRef': ref,
                'topicId': spec['topic'], 'conceptId': f'{SUBJECT}-{spec["concept"]}', 'questionText': qtext}
        if spec.get('choices'):
            card['questionChoices'] = spec['choices']
        if stem:
            card['stem'] = '\n\n'.join('\n'.join(intro[key]) for key in groups)
        srcs = [source_material(year, qs['sources'][s], paper) for s in spec['sources']]
        if srcs:
            # A part with no printed figure (2025 Q1(b), statements about a right cone) has no picture.
            card['sourceMaterial'] = srcs[0]
        if len(srcs) > 1:
            card['additionalSourceMaterials'] = srcs[1:]
        card.update({'kind': 'question', 'totalMarks': total, 'tariffModel': {'kind': 'fixed'}, 'rows': rows,
                     'schemePages': spec['schemePages']})
        if spec.get('answerPicture'):
            # The scheme's finished drawing: its own print, shown after the reveal.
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
    tags = json.load(open(TAGS)) if os.path.exists(TAGS) else []
    tags = [t for t in tags if not (t['year'] == year and t['lang'] == 'ev')]
    entry = {'subjectId': SUBJECT, 'level': 'common', 'lang': 'ev', 'year': year,
             'fileid': f'{P.fileid(year)}.pdf', 'paperKey': 'single', 'q': []}
    for q in sorted({int(c['section'][1:]) for c in cards}):
        counts = {}
        for c in cards:
            if c['section'] == f'Q{q}':
                counts[c['topicId']] = counts.get(c['topicId'], 0) + c['totalMarks']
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
               'headingSource': 'curriculum.ts jc-graphics outline (Junior Cycle Graphics: strands of the specification)',
               'groups': [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': topics()}],
               'asks': {}}
    for group in fil['groups']:
        group['topics'] = topics()
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k.split('-')[2]) != year}
    for c in cards:
        if c['id'] in built:
            fil['asks'][c['id']] = [[c['topicId']], 'r1']
    fil['asks'] = dict(sorted(fil['asks'].items()))
    return fil


def answer_key(year, q, parts):
    return f'{SUBJECT}-{year}-CL-scheme-q{q}-' + '-'.join(parts)


def kept_bands(page, clip, bands, dpi):
    """The box's horizontal bands (page points, top to bottom) stacked with nothing between them: a scheme table's
    headings and one of its rows, without the rows of the other parts in between (2025 Q1(b))."""
    parts = [page.get_pixmap(dpi=dpi, clip=fitz.Rect(clip.x0, y0, clip.x1, y1)) for y0, y1 in bands]
    out = fitz.Pixmap(parts[0].colorspace, fitz.IRect(0, 0, parts[0].width, sum(p.height for p in parts)), False)
    out.set_rect(out.irect, (255, 255, 255))
    y = 0
    for part in parts:
        part.set_origin(0, y)
        out.copy(part, part.irect)
        y += part.height
    return out


def answer_pictures(year, sit):
    """Cut each answer drawing from the scheme page and record it in the subject's figure manifest."""
    manifest = json.load(open(FIGURES)) if os.path.exists(FIGURES) else {}
    manifest = {k: v for k, v in manifest.items() if v.get('year') != year}
    with fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf')) as doc:
        for spec in sit['cards']:
            pic = spec.get('answerPicture')
            if not pic:
                continue
            key = answer_key(year, spec['q'], spec['parts'])
            rel = f'exam-figures/{SUBJECT}/markbank/{key}.png'
            os.makedirs(os.path.join(ROOT, 'public', os.path.dirname(rel)), exist_ok=True)
            clip = fitz.Rect(*pic['box'])
            pix = doc[pic['p'] - 1].get_pixmap(dpi=pic.get('dpi', DPI), clip=clip)
            if pic.get('keep'):
                pix = kept_bands(doc[pic['p'] - 1], clip, pic['keep'], pic.get('dpi', DPI))
            k = pic.get('dpi', DPI) / 72
            for hx0, hy0, hx1, hy1 in pic.get('h', []):
                # Print of the scheme's own (its marks column) inside the drawing's box: painted white, as a source hole is.
                # A clipped pixmap keeps the page's pixel origin (pix.irect), so the hole is placed in page pixels.
                hole = fitz.IRect(int(hx0 * k), int(hy0 * k), int(hx1 * k) + 1, int(hy1 * k) + 1) & pix.irect
                pix.set_rect(hole, (255, 255, 255))
            pix.save(os.path.join(ROOT, 'public', rel))
            md5 = hashlib.md5(open(os.path.join(ROOT, 'public', rel), 'rb').read()).hexdigest()
            manifest[key] = {'src': '/' + rel, 'md5': md5, 'alt': pic['alt'], 'solution': True, 'lettersVisible': [],
                             'labelMeanings': [], 'questionRef': card_ref(year, spec['q'], spec['parts']), 'year': year,
                             'level': 'common', 'schemePage': pic['p'],
                             'attribution': f'SEC Junior Cycle Graphics {year} Common Level marking scheme — © State Examinations Commission'}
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
