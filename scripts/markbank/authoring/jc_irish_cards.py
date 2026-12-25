#!/usr/bin/env python3
"""
Junior Cycle Irish (T2): build the Mark Bank cards for a sitting from the paper and its scheme.

    python3 scripts/markbank/authoring/jc_irish_cards.py 2026            # write
    python3 scripts/markbank/authoring/jc_irish_cards.py 2026 --check    # rebuild in memory, compare
    python3 scripts/markbank/authoring/jc_irish_cards.py 2026 --crops <dir>   # also cut every source picture

Inputs: jc_irish_paper.py (the census: one leaf per printed ask), jc_irish_sittings.json (each card's lifted
words, rows, criteria and sources), the scheme PDF's grid tables (read here, never typed) and the scheme text
(examiner-reports/jc-irish/schemes/<year>-<hl|ol>.md, which build-deck traces against).
Outputs:
  scripts/markbank/authored/jc-irish.json            every card of the sittings built so far (other years kept)
  scripts/atlas-model/filings/jc-irish.json          card id -> [topic ids, how decided]
  scripts/paper-trail/topic-tags/tags/jc-irish.json  the sitting's per-question topic tags (this year replaced)

Gates (the build refuses, never repairs): every question word, choice, title and acknowledgement is the paper's
text layer; every row, option, guidance line, band descriptor and note is the scheme's; each question's cards
add up to the marks the paper prints for it; every census leaf is on exactly one card, but for Roinn A (listening)
in a sitting whose spec names no recording, where its parts are counted as waiting.

Listening (Roinn A, Ceisteanna 1-3: LISTENING.md in the lanes folder): a sitting whose spec has
"listening": {"recording": <SEC file>, "title": [pieces]} cards every listening part like any other and gives each
card audioMaterial naming that one recording (Higher and Ordinary share it) by its SEC address; nothing is fetched.
The label is the paper's "Ceist N" and, in a Ceist heard in míreanna, its "Mír N", so the card says which part to
play. The printed play-count paragraph is left off (no part needs it to be answered). A picture the scheme only
ticks, unnumbered on the paper, is named by its place ("Fourth picture from the left"): the only words on a card
that are neither the paper's nor the scheme's, fixed by OWN_PLACE and gated.
"""
import hashlib
import io
import json
import os
import re
import sys
import unicodedata

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jc_irish_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = 'jc-irish'
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-irish.json')  # build-deck.mjs input
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-irish.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-irish.json')
SITTINGS = os.path.join(HERE, 'jc_irish_sittings.json')
LEVEL_WORD = {'higher': 'Higher', 'ordinary': 'Ordinary'}
REVIEWED_AT = '2026-12-15'
MANGLED = re.compile('[\u0180-\u024f\ufb00-\ufb06\uf000-\uf0ff\ufffd]')
LISTENING = {1, 2, 3}  # Roinn A, Cluastuiscint: carded where the sitting's spec names its recording
RECORDING = re.compile(r'JC001ZLP\d{3}IV\.mp3')  # the one Irish recording a sitting has (jc/recordings/targets.json)
AUDIO_NOTE = ('Official Higher and Ordinary Level recording (one recording for the whole listening test). '
              'Play the part named on the card.')
OWN_PLACE = re.compile(r'(First|Second|Third|Fourth) picture from the left')  # 2026 OL Q1(a): the paper numbers no picture
PRESENT = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The pictures this question asks about, as the examination printed them.',
}
# A listening part's own printed pictures (2026 OL Ceist 1(a)) are cut as the card's question figure, drawn above its
# typed question: beside a recording the card screen draws no source-illustration (pilot photographs, 23 Dec 2026).
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-irish.json')
FIGURE_DIR = os.path.join(ROOT, 'public/exam-figures/jc-irish/markbank')
STOP = {'agus', 'an', 'na', 'ar', 'do', 'de', 'le', 'leis', 'seo', 'sin', 'atá', 'tá', 'is', 'go', 'nó', 'faoi',
        'faoin', 'ag', 'cé', 'acu', 'cad', 'cén', 'conas', 'cá', 'háit', 'mar', 'sa', 'san', 'sna', 'thíos', 'thuas',
        'amháin', 'féin', 'leat', 'tú', 'ann', 'aon', 'bith', 'eile', 'ceart'}


def flat(text):
    return re.sub(r'\s+', ' ', text).strip()


def squash(text):
    """For the lift gates: case, spacing and bullets do not count; every letter, fada and figure does."""
    return re.sub(r'[\s•·]+', '', unicodedata.normalize('NFC', text)).lower()


def doc_text(path):
    doc = P.open_pdf(path)
    return flat(' '.join(l.text for i in range(doc.page_count) for l in P.page_lines(doc, i + 1)))


def concept(text, address):
    plain = unicodedata.normalize('NFKD', text.lower()).encode('ascii', 'ignore').decode()
    stop = {unicodedata.normalize('NFKD', w).encode('ascii', 'ignore').decode() for w in STOP}
    words = [w for w in re.findall(r'[a-z]+', plain) if w not in stop and len(w) > 2]
    slug = '-'.join(words[:6])
    return f'{SUBJECT}-{slug}' if slug else f'{SUBJECT}-{address}'


def region(box, w, h, pad=2):
    x0, y0, x1, y1 = box
    return [round(max(0, x0 - pad) / w, 4), round(max(0, y0 - pad) / h, 4),
            round(min(w, x1 + pad) / w, 4), round(min(h, y1 + pad) / h, 4)]


def printed_range(cell):
    """'10 - 8' -> {8..10}; '19 - 20' -> {19, 20}; '18' -> {18}; several sub-ranges in one cell -> their union."""
    marks = set()
    for piece in re.split(r'[\n|]', cell):
        nums = [int(n) for n in re.findall(r'\d+', piece)]
        if len(nums) == 1:
            marks.add(nums[0])
        elif len(nums) == 2:
            marks |= set(range(min(nums), max(nums) + 1))
        elif nums:
            return None
    return marks


def descriptor_lines(cell):
    """A grid cell's bullets, each wrapped line joined back: a word the scheme breaks at a hyphen joins whole."""
    out = []
    for chunk in (cell or '').split('•'):
        text = ''
        for line in chunk.split('\n'):
            line = line.strip()
            if not line:
                continue
            text = line if not text else (text + line if text.endswith('-') and not text.endswith(' -') else text + ' ' + line)
        if text:
            out.append(text)
    return out


def band_rows(rows, page, part=None):
    """The Ard / Meán / Íseal rows of one extracted table. With part, a range cell that prints one range per
    named piece ("Mothúchán (1) | 8 - 7 | Mothúchán (2) | 8 - 7", 2025 HL Q10(a)) gives only the range under
    that name, or the range on the one line that ends with that name ("8 - 7 (1) | 8 - 7 (2)", 2023 HL Q10(a))."""
    bands = []
    for r in rows:
        vals = [c for c in r if c and c.strip()]
        if not vals or vals[0].strip() not in ('Ard', 'Meán', 'Íseal'):
            continue
        if len(vals) != 3:
            return None, f'p{page}: band row {vals[0].strip()} has {len(vals)} cells'
        cell = vals[2]
        if part:
            lines = [x.strip() for x in cell.split('\n') if x.strip()]
            ending = [x for x in lines if x.endswith(' ' + part)]
            if part in lines and lines.index(part) + 1 < len(lines):
                cell = lines[lines.index(part) + 1]
            elif len(ending) == 1:
                cell = ending[0][:-len(part)].strip()
            else:
                return None, f'p{page}: no range under {part!r} in band {vals[0].strip()}'
        marks = printed_range(cell)
        if not marks:
            return None, f'p{page}: band range {cell!r} not read'
        printed = [flat(x) for x in re.split(r'[\n|]', cell) if x.strip()]
        bands.append({'label': vals[0].strip(), 'marks': sorted(marks), 'printed': ([part] if part else []) + printed,
                      'guidance': descriptor_lines(vals[1])})
    return bands, None


def scheme_grid(year, level, page, table=None, cont=None, part=None):
    """The Ard / Meán / Íseal grid the scheme prints on a page: header label, each band's marks and bullets.
    table picks one of the page's tables by its index (a page carrying two grids); cont names the page a grid runs
    on to, whose first table carries its remaining bands with no header (2025 HL Q5(c): Ard on p12, Meán and
    Íseal on p13); part picks one named range in each band's range cell."""
    doc = P.open_pdf(P.paper_path(year, level, 'markingschemes'))
    tables = doc[page - 1].find_tables().tables
    for t in ([tables[table]] if table is not None and table < len(tables) else [] if table is not None else tables):
        rows = [[c for c in r] for r in t.extract()]
        cells = [c for r in rows for c in r if c]
        if not any(c.strip() == 'Ard' for c in cells):
            continue
        header = next(r for r in rows if any(c and c.strip() not in ('',) for c in r))
        label = flat(next(c for c in header if c and c.strip()))
        bands, err = band_rows(rows, page, part)
        if err:
            return None, err
        if cont:
            more = doc[cont - 1].find_tables().tables
            rows2 = [[c for c in r] for r in more[0].extract()] if more else []
            first = next((c.strip() for r in rows2[:1] for c in r if c and c.strip()), '')
            if first not in ('Meán', 'Íseal'):
                return None, f'p{cont}: the first table does not carry on the grid from p{page} ({first!r})'
            extra, err = band_rows(rows2, cont, part)
            if err:
                return None, err
            bands += extra
        if [b['label'] for b in bands] != ['Ard', 'Meán', 'Íseal']:
            return None, f'p{page}: bands read {[b["label"] for b in bands]}, not Ard, Meán, Íseal'
        return {'label': label, 'bands': bands}, None
    return None, f'p{page}: no Ard / Meán / Íseal grid found' + (f' in table {table}' if table is not None else '')


def build(year):
    spec = json.load(open(SITTINGS))[str(year)]
    cards, refusals, qtags, joins = [], [], {}, []
    texts = {}
    for level in ('higher', 'ordinary'):
        tok = P.LEVEL_TOKEN[level]
        md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-{tok}.md')).read()
        texts[level] = {'paper': squash(doc_text(P.paper_path(year, level))), 'scheme': squash(md),
                        'census': P.summary(year, level)}

    def lifted(text, level, where, label):
        pieces = text if isinstance(text, list) else [text]
        for t in pieces:
            if MANGLED.search(t):
                refusals.append(f'{label}: mangled glyph in {t!r}')
            if squash(t) not in texts[level][where]:
                refusals.append(f'{label}: not found on the {where}: {t[:90]!r}')
        return ' '.join(flat(t) for t in pieces)

    def source_material(key, label):
        s = spec['sources'][key]
        level = s['level']
        lifted(s['title'], level, 'paper', f'{label} source title')
        for a in s['ack']:
            lifted(a, level, 'paper', f'{label} acknowledgement')
        page = P.open_pdf(P.paper_path(year, level))[s['page'] - 1]
        lw = LEVEL_WORD[level]
        if s['kind'] == 'question-figure':
            return None
        return {
            'kind': s['kind'], 'label': s['label'], 'title': s['title'], 'pages': [s['page']],
            'regions': [{'p': s['page'], 'r': region(s['box'], page.rect.width, page.rect.height)}],
            'attribution': f"{'. '.join(s['ack'])}. As printed in the SEC Junior Cycle Irish {year} {lw} Level paper — © State Examinations Commission.",
            'presentationNote': PRESENT[s['kind']],
        }

    listen = spec.get('listening')
    waits = set() if listen else LISTENING
    audio_title = None
    if listen:
        if not RECORDING.fullmatch(listen['recording']):
            refusals.append(f"{year}: {listen['recording']!r} is not an Irish listening recording")
        for level in ('higher', 'ordinary'):
            audio_title = ' · '.join(lifted(t, level, 'paper', f'{year} recording title') for t in listen['title'])
    covered = {}
    marks_by_q = {}
    concepts = {}
    for c in spec['cards']:
        level, n, parts = c['level'], c['q'], c['parts']
        tok = P.LEVEL_TOKEN[level]
        address = f'q{n}' + (f"-{''.join(parts)}" if parts else '')
        cid = f'{SUBJECT}-{year}-{tok}-{address}'
        if parts:
            label_ref = f'({parts[0]})' if len(parts) == 1 else f'({parts[0]})–({parts[-1]})'
        else:
            label_ref = ''
        ref = f'{year} {tok.upper()} Q{n}{label_ref}'
        census = texts[level]['census']
        q = next((x for x in census['questions'] if x['n'] == n), None)
        if not q:
            refusals.append(f'{cid}: no question {n} in the census')
            continue
        for p in parts or [None]:
            covered.setdefault((level, n, p), []).append(cid)
        # --- the ask's words, from the paper
        lines = [lifted(x, level, 'paper', cid) for x in c['question']]
        choices = [lifted(x, level, 'paper', f'{cid} choice') for x in c.get('choices', [])]
        if len(parts) > 1:
            question_text = '\n'.join(lines)
        else:
            question_text = '\n'.join(lines + choices)
        stem = lifted(c['stem'], level, 'paper', f'{cid} stem') if c.get('stem') else None
        cpt = concept((stem + ' ' if stem and c['kind'] == 'rubric' else '') + question_text, address)
        if cpt in concepts:
            cpt = f'{cpt}-{year}-{tok}-{address}'
        concepts[cpt] = cid
        card = {'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': level, 'section': q['section'],
                'questionRef': ref, 'topicId': f"{SUBJECT}-{c['topic']}"}
        if c.get('extra'):
            card['additionalTopicIds'] = [f'{SUBJECT}-{t}' for t in c['extra']]
        card['conceptId'] = cpt
        card['questionText'] = question_text
        if stem:
            card['stem'] = stem
        if c.get('source') and spec['sources'][c['source']]['kind'] == 'question-figure':
            source_material(c['source'], cid)                       # lifts its title and acknowledgements
            card['questionFigureKey'] = f"{SUBJECT}-{year}-{c['source']}"
            card['questionFigureIncludesPrompt'] = False
        elif c.get('source'):
            card['sourceMaterial'] = source_material(c['source'], cid)
        if n in LISTENING:
            if not listen:
                refusals.append(f'{cid}: a listening card in a sitting that names no recording')
            else:
                label = [f'Ceist {n}'] + ([c['mir']] if c.get('mir') else [])
                label = ' · '.join(lifted(x, level, 'paper', f'{cid} recording label') for x in label)
                url = f"https://www.examinations.ie/archive/exampapers/{year}/{listen['recording']}"
                card['audioMaterial'] = {'kind': 'source-audio', 'label': label, 'title': audio_title,
                                         'playbackUrl': url, 'secFileid': listen['recording'], 'canonicalUrl': url,
                                         'attribution': '© State Examinations Commission.',
                                         'presentationNote': AUDIO_NOTE}
        elif c.get('mir'):
            refusals.append(f'{cid}: a Mír outside the listening section')
        if c['kind'] == 'question':
            rows = []
            for i, r in enumerate(c['rows'], 1):
                rid = f'{address}-{i}'
                if r['t'] == 'point' and r.get('place'):
                    # The scheme ticks one of a row of pictures the paper numbers nowhere (2026 OL Q1(a)): the
                    # picture is named by its place, in the fixed wording, and the tick is read from the page.
                    if not OWN_PLACE.fullmatch(r['place']) or not c.get('tick') or not c.get('source'):
                        refusals.append(f"{cid}: {r['place']!r} is not the fixed wording for a ticked, cut picture")
                    rows.append({'id': rid, 'kind': 'point', 'verbatim': r['place'], 'marks': r['m']})
                elif r['t'] == 'point':
                    # v is the scheme's answer as printed, or a list of its pieces when the scheme welds a
                    # mark note into the middle of it (2022 Higher Q4(a)); each piece is lifted on its own.
                    v = lifted(r['v'], level, 'scheme', f'{cid} row')
                    row = {'id': rid, 'kind': 'point', 'verbatim': r['v'] if isinstance(r['v'], str) else v,
                           'marks': r['m']}
                    if r.get('note'):
                        if not r.get('own'):
                            lifted(r['note'], level, 'paper', f'{cid} row note')
                        row['contextNote'] = r['note']
                    rows.append(row)
                elif r['t'] == 'anyN':
                    # options: one scheme line split at its slashes, or a list when the scheme prints each
                    # answer on a line of its own (2025 HL Q4(c)); each piece is lifted on its own.
                    lifted(r['options'], level, 'scheme', f'{cid} options line')
                    pieces = r['options'] if isinstance(r['options'], list) else re.split(r'\s*/\s*', r['options'])
                    opts = [flat(o).rstrip('.').strip() for o in pieces]
                    opts = [o for o in opts if o]
                    group = {'claimMax': r['claim'], 'perOption': r['per'], 'options': opts}
                    if r.get('steps'):
                        group['perOptionSteps'] = r['steps']
                    if r.get('optionMarks'):
                        # each answer's own printed mark, the full answer first ("= 10 marc", then the same
                        # answer without its last words "= 5 mharc", 2025 HL Q4(g)); optionOf names the
                        # answer a partial credits, so the two are never paid together.
                        group['optionMarks'] = r['optionMarks']
                        group['optionOf'] = r['optionOf']
                    # label: the scheme's own heading for this group ("Gerry Mór:", 2024 HL Q4(b)). The card shows
                    # a group's verbatim ABOVE its options; a note shows after them, where it reads as the next
                    # group's heading.
                    if r.get('label'):
                        lifted(r['label'], level, 'scheme', f'{cid} group label')
                    row = {'id': rid, 'kind': 'anyN', 'verbatim': r.get('label') or 'The answers the scheme accepts in full',
                           'marks': None, 'group': group}
                    if r.get('note'):
                        if not r.get('own'):
                            lifted(r['note'], level, 'scheme', f'{cid} row note')
                        row['contextNote'] = r['note']
                    rows.append(row)
                else:
                    refusals.append(f'{cid}: unknown row kind {r["t"]}')
            total = sum((sum(r['group'].get('perOptionSteps') or [r['group']['perOption']] * r['group']['claimMax'])
                         if r['kind'] == 'anyN' else r['marks']) for r in rows)
            gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
            if c.get('tick'):
                gates.append('tick-read-from-page')
            card.update(kind='question')
            if choices:
                card['questionChoices'] = choices
                if c.get('pick'):
                    card['questionChoicesPick'] = c['pick']   # "le dhá": how many boxes the paper asks for
            card.update(totalMarks=total, tariffModel={'kind': 'fixed'}, rows=rows,
                        qa={'gates': gates, 'humanReviewedBy': 'agent-verified', 'humanReviewedAt': REVIEWED_AT})
        else:
            criteria = []
            for k in c['criteria']:
                guidance = [lifted(g, level, 'scheme', f'{cid} guidance') for g in k['guidance']]
                crit = {'id': k['id'], 'label': k.get('label'), 'maxMarks': k['max'],
                        'permittedMarks': list(range(0, k['max'] + 1)), 'guidance': guidance}
                grid = k.get('grid')
                if k.get('bands'):
                    # A small grid the scheme prints as lines, not a table (2026 HL Q5(b) Forbairt: "Forbairt mhaith
                    # ar an mothúchán | 6-5 | ..."): each band's descriptor and range lifted as printed. Its bands
                    # cover every mark once from their lowest printed mark to the maximum; the permitted marks stay
                    # 0 to the maximum, and no band is made up below (build-deck gridBands.mjs, jc-irish only).
                    bands = []
                    for b in k['bands']:
                        lifted([b['label'], b['range']], level, 'scheme', f'{cid} band')
                        rng = printed_range(b['range'])
                        if not rng:
                            refusals.append(f'{cid}: band range {b["range"]!r} not read')
                            continue
                        bands.append({'label': b['label'], 'marks': sorted(rng), 'guidance': []})
                    spans = sorted(m for b in bands for m in b['marks'])
                    if not spans or spans != list(range(spans[0], k['max'] + 1)):
                        refusals.append(f'{cid}: {k["id"]} bands cover {spans}, not their lowest mark to {k["max"]} once')
                    crit['bands'] = bands
                if grid:
                    g, err = scheme_grid(year, level, grid['page'], grid.get('table'), grid.get('cont'), grid.get('part'))
                    if err:
                        refusals.append(f'{cid}: {err}')
                        continue
                    lifted(g['label'], level, 'scheme', f'{cid} grid label')
                    crit['label'] = crit['label'] or g['label']
                    marks = sorted(m for b in g['bands'] for m in b['marks'])
                    if grid.get('bands', True):
                        if not marks or marks != list(range(marks[0], k['max'] + 1)):
                            refusals.append(f'{cid}: grid on p{grid["page"]} covers {marks[:1]}..{marks[-1:]}, not its lowest mark to {k["max"]} once')
                        bands = []
                        for b in g['bands']:
                            for line in b['guidance'] + b['printed']:
                                lifted(line, level, 'scheme', f'{cid} band')
                            bands.append({'label': b['label'], 'marks': b['marks'], 'guidance': b['guidance']})
                        crit['bands'] = bands
                    else:
                        if max(marks) != k['max']:
                            refusals.append(f'{cid}: grid on p{grid["page"]} tops at {max(marks)}, not {k["max"]}')
                        for b in g['bands']:
                            for line in b['guidance'] + b['printed']:
                                lifted(line, level, 'scheme', f'{cid} band')
                            crit['guidance'] += [b['label'], ' | '.join(b['printed'])] + b['guidance']
                if not crit['label']:
                    refusals.append(f'{cid}: criterion {k["id"]} has no label')
                criteria.append(crit)
            note = spec['notes'][c['note']] if c.get('note') else ''
            if note:
                # a list when the scheme numbers its sentences ("(2) Má tharlaíonn…", 2025): each lifted, joined
                note = lifted(note, level, 'scheme', f'{cid} marking note')
            total = sum(k['maxMarks'] for k in criteria)
            card.update(kind='rubric', totalMarks=total,
                        rubric={'system': 'french', 'taskRequirements': [], 'criteria': criteria,
                                'markingGuideNote': note, 'practiceNotes': c['practice']},
                        schemePages=c['schemePage'] if isinstance(c['schemePage'], list) else [c['schemePage']])
            if len(parts) > 1:
                joins.append((cid, c['joinReason']))
        if total != c['marks']:
            refusals.append(f'{cid}: rows add to {total}, the spec says {c["marks"]}')
        marks_by_q[(level, n)] = marks_by_q.get((level, n), 0) + total
        cards.append(card)
        tagged = qtags.setdefault((level, n), [])
        tagged.append((card['topicId'], (card.get('additionalTopicIds') or [None])[0]))
    # --- census reconcile: every printed ask on exactly one card (listening too, once its recording is named)
    waiting = []
    for level in ('higher', 'ordinary'):
        census = texts[level]['census']
        for q in census['questions']:
            if q['n'] in waits:
                waiting += [(level, q['n'], p) for p in q['parts'] or [None]]
                continue
            if marks_by_q.get((level, q['n'])) != q['marks']:
                refusals.append(f"{level} Q{q['n']}: cards add to {marks_by_q.get((level, q['n']))}, the paper prints {q['marks']}")
        for leaf in census['leaves']:
            if leaf['q'] in waits:
                continue
            got = covered.pop((level, leaf['q'], leaf['label']), [])
            if len(got) != 1:
                refusals.append(f"{level} Q{leaf['q']}({leaf['label']}): on {len(got)} cards")
    for k, v in covered.items():
        refusals.append(f'{v}: carded ask {k} is not a census leaf')
    return cards, refusals, qtags, joins, waiting


def question_figures(year, cards):
    """{key: (path, png, record)} for each card's question figure, cut from the paper at its sittings box."""
    spec, made = json.load(open(SITTINGS))[str(year)], {}
    for card in cards:
        key = card.get('questionFigureKey')
        if not key or key in made:
            continue
        s = spec['sources'][key.removeprefix(f'{SUBJECT}-{year}-')]
        # Photographs: 150 dpi in 256 colours keeps the cut near 165 KB (1.2 MB at 200 dpi in full colour).
        from PIL import Image
        shot = P.open_pdf(P.paper_path(year, s['level']))[s['page'] - 1].get_pixmap(clip=fitz.Rect(*s['box']), dpi=150)
        out = io.BytesIO()
        Image.open(io.BytesIO(shot.tobytes('png'))).quantize(256, method=Image.Quantize.MEDIANCUT).save(out, 'png', optimize=True)
        png = out.getvalue()
        made[key] = (os.path.join(FIGURE_DIR, f'{key}.png'), png, {
            'src': f'/exam-figures/{SUBJECT}/markbank/{key}.png', 'md5': hashlib.md5(png).hexdigest(),
            'alt': s['alt'], 'lettersVisible': [], 'labelMeanings': [], 'questionRef': card['questionRef'],
            'year': year, 'level': s['level'],
            'attribution': f"{'. '.join(s['ack'])}. As printed in the SEC Junior Cycle Irish {year} "
                           f"{LEVEL_WORD[s['level']]} Level paper — © State Examinations Commission.",
        })
    return made


def write_crops(year, cards, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    done = set()
    for card in cards:
        src = card.get('sourceMaterial')
        if not src or (card['level'], src['title']) in done:
            continue
        done.add((card['level'], src['title']))
        doc = P.open_pdf(P.paper_path(year, card['level']))
        for r in src['regions']:
            page = doc[r['p'] - 1]
            w, h = page.rect.width, page.rect.height
            x0, y0, x1, y1 = r['r']
            pix = page.get_pixmap(dpi=90, clip=fitz.Rect(x0 * w, y0 * h, x1 * w, y1 * h))
            pix.save(os.path.join(out_dir, f"source-{year}-{P.LEVEL_TOKEN[card['level']]}-p{r['p']}.png"))


def update_tags(year, question_tags):
    tags = json.load(open(TAGS)) if os.path.exists(TAGS) else []
    tags = [t for t in tags if t['year'] != year]
    for level in ('higher', 'ordinary'):
        entry = {'subjectId': SUBJECT, 'level': level, 'lang': 'iv', 'year': year,
                 'fileid': f'{P.fileid(year, level)}.pdf', 'paperKey': 'single', 'q': []}
        for n in sorted({n for (lv, n) in question_tags if lv == level}):
            counts = {}
            for primary, extra in question_tags[(level, n)]:
                counts[primary] = counts.get(primary, 0) + 2
                if extra:
                    counts[extra] = counts.get(extra, 0) + 1
            ranked = sorted(counts, key=lambda t: (-counts[t], t))
            item = {'n': str(n), 'primary': ranked[0]}
            if len(ranked) > 1:
                item['secondary'] = ranked[1]
            entry['q'].append(item)
        tags.append(entry)
    tags.sort(key=lambda t: (-t['year'], t['level']))
    return tags


def update_filings(cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        src = open(os.path.join(ROOT, 'curriculum.ts')).read()
        topics = sorted(set(re.findall(r'"id": "(jc-irish-\d+-\d+)"', src)), key=lambda t: [int(x) for x in t.split('-')[2:]])
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': 'curriculum.ts jc-irish outline (Junior Cycle Irish: no exam-topic headings yet)',
               'groups': [{'id': f'{SUBJECT}-{lv}', 'level': lv, 'label': f'{LEVEL_WORD[lv]} Level', 'topics': topics}
                          for lv in ('higher', 'ordinary')],
               'asks': {}}
    # File exactly the cards the deck build kept: run this script again after build-deck.mjs.
    built = set()
    for lv in ('higher', 'ordinary'):
        path = os.path.join(ROOT, f'components/MarkBank/cards/{SUBJECT}/{lv}.ts')
        if os.path.exists(path):
            built |= set(re.findall(r'\bid: "([^"]+)"', open(path).read()))
    years = {c['year'] for c in cards}
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k.split('-')[2]) not in years}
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
    crops = sys.argv[sys.argv.index('--crops') + 1] if '--crops' in sys.argv else None
    cards, refusals, qtags, joins, waiting = build(year)
    old = json.load(open(DECK)) if os.path.exists(DECK) else []
    keep = [c for c in old if c['year'] != year]
    deck = sorted(keep + cards, key=lambda c: (-c['year'], c['level'], [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', c['id'])]))
    outputs = {DECK: dump(deck), FILINGS: dump(update_filings(cards)), TAGS: dump(update_tags(year, qtags))}
    figures = question_figures(year, cards)
    manifest = json.load(open(FIGURES)) if os.path.exists(FIGURES) else {}
    manifest = {k: v for k, v in manifest.items() if v['year'] != year} | {k: rec for k, (_, _, rec) in figures.items()}
    if manifest:
        outputs[FIGURES] = dump(dict(sorted(manifest.items())))
    print(f'{year}: {len(cards)} cards ({sum(c["level"] == "higher" for c in cards)} HL, '
          f'{sum(c["level"] == "ordinary" for c in cards)} OL); joins {len(joins)}; listening parts waiting '
          f'{len(waiting)}; refusals {len(refusals)}')
    for r in refusals:
        print('  REFUSED', r)
    if refusals:
        sys.exit(1)
    if check:
        stale = [p for p, text in outputs.items() if not os.path.exists(p) or open(p).read() != text]
        stale += [p for p, png, _ in figures.values() if not os.path.exists(p) or open(p, 'rb').read() != png]
        print('  stale:', [os.path.relpath(p, ROOT) for p in stale] or 'none')
        sys.exit(1 if stale else 0)
    for p, text in outputs.items():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(text)
    for p, png, _ in figures.values():
        if not os.path.exists(p) or open(p, 'rb').read() != png:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(png)
    if crops:
        write_crops(year, cards, crops)


if __name__ == '__main__':
    main()
