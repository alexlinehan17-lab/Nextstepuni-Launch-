#!/usr/bin/env python3
"""Junior Cycle Applied Technology: cards for one sitting, from the paper, the scheme and a sitting file.

    python3 scripts/markbank/authoring/jc_applied_technology_cards.py 2026 [--check]

Built on the Engineering lane's script (jc_engineering_cards.py), unchanged in what it checks: the SEC sets and
marks the two subjects' papers the same way (a ticked or ringed answer read off the scheme's own marks, a table the
scheme fills in, printed parts that share one mark on one card with their own buttons, and pictures set in the
right-hand half of the page).

The sitting file (jc-applied-technology-sittings/<year>.json) says how each printed part is carded: which printed
pictures go with it (cut whole from the paper, labels and all), the scheme's marking points for it, the scheme's own
sketch or ticked table that answers it (held back until the reveal) and where it is filed in the Topic Atlas: one of
the specification's 32 learning outcomes, as printed. Nothing in it is trusted: every line of a card's question is
looked for in the paper's own text, every answer in the scheme's, a ticked answer is read off the scheme's own ticks,
and the marks must add up per question to the scheme's totals and to the paper's printed total. A card that fails
any of these is refused and nothing is written.

Marks are the scheme's as printed: "1 each" moves in ones; a sketch the scheme marks as one sum of three or more
marks takes every whole mark up to it (the desk's one-sum drawing rule). Nothing finer is made up.

Writes scripts/markbank/authored/jc-applied-technology.json (the sitting's cards replaced), the scheme's answer
pictures and their entries in components/MarkBank/figures-jc-applied-technology.json, the Topic Atlas filings for the
cards the deck build kept, and the sitting's entries in the Paper Trail topic tags. Run it again after build-deck.mjs
so the filings follow the built deck.
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fitz  # noqa: E402
import jc_applied_technology_paper as P  # noqa: E402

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
ATTRIBUTION = 'As printed in the SEC Junior Cycle Applied Technology {year} Common Level paper — © State Examinations Commission.'
NOTE = 'The picture as the examination printed it, with its labels.'
DPI = 200          # an answer picture's resolution: the scheme sketches in fine lines
DARK = 120         # a tick pixel: any channel below this (the scheme's ticks are black, or 2023's blue 0,102,255)
ASKS = re.compile(r'(Name|State|Give|List|Describe|Draw|Complete|Indicate|Use|Using|With)\b')
COLUMN_X = P.COLUMN_X   # page points: the right-hand column of a two-column page starts here
PART_LABELS = re.compile(r'^(\((?:[a-h]|i|ii|iii|iv|v|vi)\) ?)+')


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


def paper_forms(year, column_x=None):
    """The paper's text in reading order, without a picture's own letters (which sit among the lines), and without
    an answer space's printed label, which can sit level with an ask's broken lines (2024 Q5(a)(iii) "Defect name:")."""
    lines = P.lines(year)
    label = re.compile(r'[A-Z][a-z]*( [a-z0-9]+)?:')
    # The paper sets an ask beside a picture's caption, or two asks side by side: page by page, the
    # left-hand column top to bottom, then the right-hand one. A page whose pictures start further left names where
    # in the sitting file ("columnX", page: points), its captions level with the ask's lines (2025 pages 6 and 13).
    at = column_x or {}
    columns = sorted(lines, key=lambda r: (r[0], r[1] >= at.get(r[0], COLUMN_X), r[2], r[1]))
    return [''.join(norm(t) for (_, _, _, _, t) in lines),
            ''.join(norm(t) for (_, _, _, _, t) in lines if len(norm(t)) > 3),
            ''.join(norm(t) for (_, _, _, _, t) in lines if len(norm(t)) > 3 and not label.fullmatch(t.strip())),
            ''.join(norm(t) for (_, _, _, _, t) in columns if len(norm(t)) > 3)]


def scheme_forms(year):
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    md = re.sub(r'^## Page \d+\s*$', '', md, flags=re.M)
    # The scheme's font sets fi, fl and ff on letters of their own and its ohm sign on a Cyrillic letter (2026:
    # "identiĮed", "2200 ё"); the .md is folded the same way in place, for the deck build's check.
    for glyph, said in {**P.LIGATURES, 'ё': 'Ω'}.items():
        md = md.replace(glyph, said)
    no_lone = '\n'.join(line for line in md.split('\n') if not re.fullmatch(r'\s*\d{1,3}\s*', line))
    # The marks column printed on an answer's line ("• Brushing 2 marks").
    no_column = re.sub(r'[ \t]+\d{1,3} marks?[ \t]*$', '', no_lone, flags=re.M)
    # The .md carries the scheme read down its two columns too (jc_applied_technology_paper.py --scheme-columns), the same
    # text the deck build checks against: a caption printed beside an answer's lines splits it in the row reading.
    return [norm(md), norm(no_lone), norm(no_column)]


def found(text, forms):
    n = norm(text)
    return bool(n) and any(n in f for f in forms)


def printed(line):
    """A card line as the paper prints its words: without a bullet or the part labels a joined card puts in front
    ("(b) (i) "), which the paper prints apart from the words."""
    return PART_LABELS.sub('', line.lstrip('• '))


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


# A sentence of a question's introduction that points at a picture ("A solar-powered car is shown.", "The image
# opposite shows ..."). The sitting names that picture in stemPictures; a card that does not carry it leaves the
# sentence out and keeps the introduction's other printed sentences (the desk's rule: an introduction never points at
# something the card does not show).
POINTS = re.compile(r'\b(?:is|are) shown\b|\bshows?\b|\bopposite\b|\bbelow\b|\babove\b', re.I)


def intro_lines(sit, spec, key):
    lines, pic = sit['stems'][key], sit.get('stemPictures', {}).get(key)
    if pic and pic not in spec['sources']:
        return [line for line in lines if not POINTS.search(line)]
    return lines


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


def scheme_marks(year, page, grid):
    """What the scheme marks, top to bottom: for each row of the sitting file's grid (page points), the column whose
    cell the scheme marks, or None. A grid says how the scheme marks it ("mark"):

    tick    a tick printed in black inside a picture, counted as dark pixels (Wood Technology's form);
    circle  a ring the scheme draws round its answer (2026 Q1(b)(i), Q1(e)(i), Q4(b)(iii)), read from the page's
            drawings: a closed curve whose centre is in the cell;
    words   the term the scheme writes in a table's cell (2026 Q3(a)), read from the page's words in the one column
            and matched to the grid's options.
    """
    doc = fitz.open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.pdf'))
    pg = doc[page - 1]
    mark = grid.get('mark', 'tick')
    if mark == 'circle':
        rings = []
        for d in pg.get_drawings():
            if any(item[0] == 'c' for item in d['items']):
                r = d['rect']
                rings.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
        said = []
        for y0, y1 in grid['rows']:
            hit = [name for name, (x0, x1) in grid['cols'].items()
                   if any(x0 <= cx <= x1 and y0 <= cy <= y1 for cx, cy in rings)]
            said.append(hit[0] if len(hit) == 1 else None)
        return said
    if mark == 'words':
        (x0, x1), = grid['cols'].values()
        words = pg.get_text('words')
        said = []
        for y0, y1 in grid['rows']:
            cell = ' '.join(w[4] for w in sorted(words, key=lambda w: (w[1], w[0]))
                            if x0 <= (w[0] + w[2]) / 2 <= x1 and y0 <= (w[1] + w[3]) / 2 <= y1)
            hit = [o for o in grid['options'] if norm(o) == norm(cell)]
            said.append(hit[0] if hit else None)
        return said

    def ink(x0, y0, x1, y1):
        pix = pg.get_pixmap(dpi=300, clip=fitz.Rect(x0, y0, x1, y1))
        s, n = pix.samples, pix.n
        return sum(1 for i in range(0, len(s), n) if min(s[i:i + 3]) < DARK)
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
    pforms = paper_forms(year, {int(k): v for k, v in sit.get('columnX', {}).items()})
    sforms = scheme_forms(year)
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
        # The question's introduction first, then the part's own lead-in, one printed sentence a line (Applied Technology
        # is in stemText.ts's stemKeepsPrintedBreaks).
        stem = [line for key in spec.get('stem', []) for line in sit['stems'][key]]
        for key in spec.get('stem', []):
            if any(POINTS.search(line) for line in sit['stems'][key]) and key not in sit.get('stemPictures', {}):
                refusals.append(f'{cid}: the introduction {key} points at a picture; name it in stemPictures')
        for line in spec['text'] + stem:
            if not found(printed(line), pforms):
                refusals.append(f'{cid}: not in the paper: {line[:90]}')
        ids, rows = set(), []
        for r in spec['rows']:
            row = make_row(r, ids)
            if r.get('table'):
                # One row of a pick-an-answer table: the printed line, a dash, and the answer the scheme rings, ticks
                # or writes against it (Business Studies' form, desk 17 Dec 2026). The answer is checked against the
                # scheme's own marks below; here the line is the question's and the answer the scheme's words.
                line, sep, said_word = r['verbatim'].partition(SEP)
                if not sep or line not in spec['text'] or not spec.get('tick'):
                    refusals.append(f'{cid}: a table row is a printed line of the question, a dash and the scheme\'s answer')
                elif not found(said_word, sforms):
                    refusals.append(f'{cid}: not in the scheme: {said_word}')
            elif r.get('blank'):
                # One blank of a printed fill-in table (desk, 22 Dec 2026): the paper's own column heading, a dash and
                # the scheme's answer for that blank ("Band 3 — RED"), the shape the Music cards use ("Note 1 — F"),
                # so the answer is never told apart from a whole table row by its capital letters alone.
                head, sep, answer = r['verbatim'].partition(SEP)
                if not sep or not found(printed(head), pforms):
                    refusals.append(f'{cid}: a blank row is the paper\'s column heading, a dash and the scheme\'s answer')
                for c in [answer] + r.get('contextNote', []):
                    if not found(c, sforms):
                        refusals.append(f'{cid}: not in the scheme: {c[:90]}')
            elif r.get('ask'):
                # The part's own words, answered by the scheme's own picture (a ticked table, a sketch).
                if norm(r['verbatim']) not in norm(qtext) or not spec.get('answerPicture'):
                    refusals.append(f'{cid}: an ask row must be the card\'s own words, answered by the scheme\'s picture')
            else:
                claims = list(r['group']['options']) if r['kind'] == 'anyN' else [r['verbatim']]
                claims += r.get('contextNote', [])
                if r['kind'] == 'anyN' and norm(r['verbatim']) not in norm(qtext) and not found(r['verbatim'], sforms):
                    # An answer list's heading is the part's own words (Wood Technology's form) or the scheme's.
                    refusals.append(f'{cid}: an answer list\'s heading is neither the part\'s words nor the scheme\'s: {r["verbatim"]}')
                for c in claims:
                    if not found(c, sforms):
                        refusals.append(f'{cid}: not in the scheme: {c[:90]}')
            rows.append(row)
        if spec.get('partChoices'):
            # Two printed parts that share one mark, each with its own buttons (2026 Q1(b)): the deck builder checks
            # the parts' lines; here the answer is one of the part's printed options.
            if spec.get('choices'):
                refusals.append(f'{cid}: a card has choices or partChoices, never both')
            given = [pc['options'] for pc in spec['partChoices'] if pc['options']]
            if len(given) != 1 or any(o not in spec['text'] for o in given[0]):
                refusals.append(f'{cid}: one part of the card has printed options, each a line of the question')
        if spec.get('choices') or spec.get('partChoices'):
            opts = spec.get('choices') or next(pc['options'] for pc in spec['partChoices'] if pc['options'])
            if spec.get('choices') and spec['text'][-len(opts):] != opts:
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
                ticks[grid] = scheme_marks(year, t['p'], sit['tickGrids'][grid])
            said = ticks[grid]
            g = sit['tickGrids'][grid]
            if said != t['says']:
                refusals.append(f'{cid}: the scheme marks {said}, the card says {t["says"]}')
            elif len(g['rows']) == 1 and len(g['cols']) > 1:
                # The options printed in one row, the scheme's ring round one of them (2026 Q1(b)(i), Q1(e)(i)): the
                # grid's columns are the options as printed, and the ringed one is the card's answer.
                if not (spec.get('choices') or spec.get('partChoices')) or said[0] not in opts \
                        or said[0] != rows[0]['verbatim']:
                    refusals.append(f'{cid}: the scheme rings {said[0]}, the card answers {rows[0]["verbatim"]}')
            elif spec.get('choices') or spec.get('partChoices'):
                # A tick against one of the printed options: the ticked line is the card's answer. The options may be
                # one part's of a card that joins parts (2025 Q2(e)(i) and (ii)): partChoices, read the same way.
                marked = [i for i, s in enumerate(said) if s]
                alt = (spec.get('answerPicture') or {}).get('alt', '')
                if rows[0].get('ask'):
                    # The scheme ticks its answer inside its picture and prints no words for it (2025 Q2(a)): the
                    # ask row is answered by that picture, whose description names the ticked line.
                    ok = len(marked) == 1 and f'ticks {opts[marked[0]]}.' in alt
                    if ok and len((spec.get('labels') or {}).get('labelKey', [])) == 1:
                        read[spec['labels']['labelKey'][0]['letter']] = opts[marked[0]]
                else:
                    ok = len(marked) == 1 and opts[marked[0]] == rows[0]['verbatim']
                if not ok:
                    refusals.append(f'{cid}: the scheme ticks line {marked}, the card answers {rows[0]["verbatim"]}')
            else:
                # One table row a printed line, named with the answer the scheme marks against it, top to bottom; the
                # picture's description gives the same.
                asks = [r['verbatim'].partition(SEP)[0] for r in spec['rows'] if r.get('table')]
                answers = [r['verbatim'].partition(SEP)[2] for r in spec['rows'] if r.get('table')]
                alt = (spec.get('answerPicture') or {}).get('alt', '')
                if answers != said:
                    refusals.append(f'{cid}: the scheme marks {said}, the table rows answer {answers}')
                if len(asks) != len(said) or any(f'{a.rstrip(".")}: {s}.' not in alt for a, s in zip(asks, said)):
                    refusals.append(f'{cid}: the answer picture\'s description does not give the scheme\'s ticks')
                # Each row takes the table's column heads as buttons (partChoices, rows "1", "2", ...: Business
                # Studies' form, release 5). The heads are the scheme grid's columns, each found in the paper; the
                # rows are the question's last lines, one ask row each; the lead-in and instruction above the table
                # join the stem.
                # A table the scheme fills in with words (2026 Q3(a)) offers the printed list of terms instead.
                table, lead = list(g.get('options') or g['cols']), len(spec['text']) - len(asks)
                if lead < 1 or spec['text'][lead:] != asks:
                    refusals.append(f'{cid}: a tick table\'s rows must be the question\'s last lines, one row each')
                for col in table:
                    if not found(col, pforms):
                        refusals.append(f'{cid}: column head not in the paper: {col}')
        total = sum(r['marks'] for r in rows if not r.get('route') or r.get('route') == 'a')
        per_q[q] = per_q.get(q, 0) + total
        if spec['topic'] not in known:
            refusals.append(f'{cid}: unknown topic {spec["topic"]}')
        elif spec['topic'] == f'{SUBJECT}-0-0':
            # The catalogue's placeholder stays in curriculum.ts for the other screens; no card is filed under it.
            refusals.append(f'{cid}: filed under the placeholder topic, not a printed learning outcome')
        card = {'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': 'common', 'section': f'Q{q}', 'questionRef': ref,
                'topicId': spec['topic'], 'conceptId': f'{SUBJECT}-{spec["concept"]}', 'questionText': qtext}
        if spec.get('choices'):
            card['questionChoices'] = spec['choices']
        if spec.get('partChoices'):
            card['partChoices'] = spec['partChoices']
        if spec.get('stem'):
            stem_text = '\n\n'.join(x for x in ('\n'.join(intro_lines(sit, spec, key)) for key in spec['stem']) if x)
            if stem_text:
                card['stem'] = stem_text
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
                in_print = (k['meaning'] in spec['text'] and read.get(k['letter']) == k['meaning']
                           and f'{k["letter"]}: {k["meaning"]}.' in alt)
                # A letter the scheme never names (2022 Q1(c)(ii): "the function of part labelled A on the saw") is
                # keyed by where it points, and only on the part that asks about it, which never shows its own key.
                unnamed = k['letter'] in labels.get('unnamed', []) and k['askedInThisQuestion']
                if not in_print and not unnamed and not found(k['meaning'], sforms):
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
        card['qa'] = {'gates': gates, 'humanReviewedBy': 'agent-verified', 'humanReviewedAt': '2026-12-22'}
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
    cover = P.cover_total(year)
    if sum(per_q.values()) != cover:
        refusals.append(f'cards total {sum(per_q.values())}, paper prints {cover}')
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
               'headingSource': f'curriculum.ts {SUBJECT} outline (the Junior Cycle Applied Technology specification: its three strands and 32 learning outcomes, as printed)',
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
                             'attribution': f'SEC Junior Cycle Applied Technology {year} Common Level examination paper — © State Examinations Commission'}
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
                             'attribution': f'SEC Junior Cycle Applied Technology {year} Common Level marking scheme — © State Examinations Commission'}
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
