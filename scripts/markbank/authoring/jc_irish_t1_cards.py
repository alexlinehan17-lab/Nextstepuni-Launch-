#!/usr/bin/env python3
"""
Junior Cycle Irish T1 (code 083): build the Mark Bank cards for a sitting from the paper and its scheme.
A copy of jc_irish_cards.py (Irish T2), so the T2 builder and its deck stay as they are.

    python3 scripts/markbank/authoring/jc_irish_t1_cards.py 2026            # write
    python3 scripts/markbank/authoring/jc_irish_t1_cards.py 2026 --check    # rebuild in memory, compare
    python3 scripts/markbank/authoring/jc_irish_t1_cards.py 2026 --crops <dir>   # also cut every source picture

Inputs: jc_irish_t1_paper.py (the census: one leaf per printed ask), jc_irish_t1_sittings.json (each card's lifted
words, rows, criteria and sources), the scheme PDF's grid tables (read here, never typed) and the scheme text
(examiner-reports/jc-irish-t1/schemes/<year>-<hl|ol>.md, which build-deck traces against).
Outputs:
  scripts/markbank/authored/jc-irish-t1.json         every card of the sittings built so far (other years kept)
  scripts/atlas-model/filings/jc-irish-t1.json       card id -> [topic ids, how decided]
  scripts/paper-trail/topic-tags/tags/jc-irish-t1.json  the sitting's per-question topic tags (this year replaced)

Gates (the build refuses, never repairs): every question word, choice, title and acknowledgement is the paper's
text layer; every row, option, guidance line, band descriptor and note is the scheme's; each question's cards
add up to the marks the paper prints for it; every census leaf is on exactly one card.

Listening (Roinn A, Ceisteanna 1-3), as in the T2 builder: a sitting's "listening" names its one recording (Higher and
Ordinary share it), its title and when each Ceist is first played ("starts", measured from our own hosted copy by
jc/jc-irish-t1/listening-tools/starts.py). A sitting without that key leaves its listening parts waiting. A row of
pictures the student picks from is cut as the card's question figure. Where the paper prints a name with each picture
the names are the choices; where it does not, the ticked one is named by its place (OWN_PLACE), the only words on a
card that are neither the paper's nor the scheme's.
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
import jc_irish_t1_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = 'jc-irish-t1'
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-irish-t1.json')  # build-deck.mjs input
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-irish-t1.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-irish-t1.json')
SITTINGS = os.path.join(HERE, 'jc_irish_t1_sittings.json')
LEVEL_WORD = {'higher': 'Higher', 'ordinary': 'Ordinary'}
REVIEWED_AT = '2026-12-23'
MANGLED = re.compile('[\u0180-\u024f\ufb00-\ufb06\uf000-\uf0ff\ufffd]')
LISTENING = {1, 2, 3}  # Roinn A, Cluastuiscint: carded where the sitting's spec names its recording
RECORDING = re.compile(r'JC083ZLP\d{3}IV\.mp3')  # the one Irish T1 recording a sitting has
OWN_PLACE = re.compile(r'(First|Second|Third|Fourth) picture from the left')
# A listening part's own printed pictures are cut as the card's question figure: beside a recording the card screen
# draws no source-illustration.
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-irish-t1.json')
FIGURE_DIR = os.path.join(ROOT, 'public/exam-figures/jc-irish-t1/markbank')
# A question whose scheme prints fewer marks than its heading: (year, level, question) -> what the scheme's own items
# add to. 2023 Higher Q9 is headed 10 marks on the paper and the scheme, but the scheme lists six 1-mark items for (a)
# and 1 + 1 + 1 for (b), so its cards carry the 9 the scheme prints and say why.
SCHEME_SHORT = {('2023', 'higher', 9): 9}
PRESENT = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The pictures this question asks about, as the examination printed them.',
}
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
    """A grid cell's bullets, each wrapped line joined back: a word the scheme breaks at a hyphen joins whole. A
    bullet the scheme sets inside a bracket still open on the bullet before it is that bullet's wrapped line (2024
    HL Q8 Íseal: "(aimsirí na mbriathra, séimhiú," then "• urú, an chlaoninsint, … srl.)"), so it joins on."""
    out = []
    for chunk in (cell or '').split('•'):
        text = ''
        for line in chunk.split('\n'):
            line = line.strip()
            if not line:
                continue
            text = line if not text else (text + line if text.endswith('-') and not text.endswith(' -') else text + ' ' + line)
        if text and out and out[-1].count('(') > out[-1].count(')'):
            out[-1] += ' ' + text
        elif text:
            out.append(text)
    return out


LIST_GAP = 10  # points: words set further apart than this on one printed row are separate items


def printed_lists(path):
    """Every printed row of three or more items set apart by wide gaps ("tús   críoch   suíomh", 2023 HL Q7), keyed
    by the row's words run together. A card line that runs such a row together hides where one item ends
    (2024 HL Q7(c): "úsáid teanga" is one item), so the build refuses it; the items are split at the paper's gaps."""
    rows = {}
    for page in P.open_pdf(path):
        lines = {}
        for w in page.get_text('words'):
            lines.setdefault((w[5], w[6]), []).append(w)
        merged = []
        for ws in sorted(lines.values(), key=lambda ws: (round(ws[0][3]), ws[0][0])):
            y = round(sum(w[3] for w in ws) / len(ws))
            if merged and abs(merged[-1][0] - y) <= 1:
                merged[-1][1].extend(ws)
            else:
                merged.append([y, list(ws)])
        for _, ws in merged:
            ws.sort(key=lambda w: w[0])
            items = [[ws[0][4]]]
            for a, b in zip(ws, ws[1:]):
                if b[0] - a[2] > LIST_GAP:
                    items.append([b[4]])
                else:
                    items[-1].append(b[4])
            if len(items) >= 3:
                rows[squash(' '.join(w for item in items for w in item))] = [' '.join(item) for item in items]
    return rows


BAND_NAMES = ('Ard', 'Meán', 'Íseal')


def table_rules(page, bbox):
    """The printed rules of one scheme table: the heights of the rules that run (in pieces or whole) across at least
    nine tenths of its width, and the x of each vertical rule. The T1 schemes draw a rule between every band, but
    PyMuPDF's table finder splits some grids at every text line (2026 HL Q5: 27 rows, a band's first bullet above
    its name), so the bands are read between these rules, never from the finder's rows."""
    x0, y0, x1, y1 = bbox
    hs, vs = [], []
    for d in page.get_drawings():
        for it in d['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]
                sx0, sy0, sx1, sy1 = min(a.x, b.x), min(a.y, b.y), max(a.x, b.x), max(a.y, b.y)
            elif it[0] == 're':
                sx0, sy0, sx1, sy1 = it[1].x0, it[1].y0, it[1].x1, it[1].y1
            else:
                continue
            if sy1 - sy0 < 2 and sx1 - sx0 > 2 and y0 - 3 <= sy0 <= y1 + 3 and sx0 < x1 and sx1 > x0:
                hs.append((round(sy0), sx0, sx1))
            if sx1 - sx0 < 2 and sy1 - sy0 > 5 and x0 - 3 <= sx0 <= x1 + 3 and sy0 < y1 and sy1 > y0:
                vs.append(sx0)
    widths = {}
    for y, a, b in hs:
        widths[y] = widths.get(y, 0) + (b - a)
    rows = sorted(y for y, w in widths.items() if w >= 0.9 * (x1 - x0))
    cols = []
    for x in sorted(vs):
        if not cols or x - cols[-1] > 3:
            cols.append(x)
    return rows, cols


def grid_blocks(page, bbox):
    """Each stretch between two row rules, as the text of each column: words placed by their centre, put back
    into the lines PyMuPDF read them in, top to bottom."""
    rows, cols = table_rules(page, bbox)
    words = page.get_text('words')
    blocks = []
    for top, bot in zip(rows, rows[1:]):
        cells = [{} for _ in cols[:-1]]
        for w in words:
            cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
            if not (top < cy < bot and cols[0] <= cx <= cols[-1]):
                continue
            ci = max(i for i in range(len(cols) - 1) if cx >= cols[i])
            cells[ci].setdefault((w[5], w[6]), []).append(w)
        texts = []
        for lines in cells:
            ordered = sorted(lines.values(), key=lambda ws: (min(x[1] for x in ws), min(x[0] for x in ws)))
            # lines whose tops are under a point apart are one printed row, read left to right: a bullet set
            # 0.3 below its words still leads them (2024 OL Q7 Íseal, "• Eolas bearnach…")
            rows = []
            for ws in ordered:
                top = min(x[1] for x in ws)
                if rows and top - rows[-1][0] < 1:
                    rows[-1][1].append(ws)
                else:
                    rows.append([top, [ws]])
            ordered = [ws for _, row in rows for ws in sorted(row, key=lambda ws: min(x[0] for x in ws))]
            texts.append('\n'.join(' '.join(x[4] for x in sorted(l, key=lambda x: x[0])) for l in ordered))
        blocks.append(texts)
    return blocks


def range_cell(cell, part, page, band):
    """With part, the range printed under that name ("Mothúchán (1) | 8 - 7 | ..."), or on the one line that ends
    with it ("8 - 7 (1) | 8 - 7 (2)")."""
    if not part:
        return cell, None
    lines = [x.strip() for x in cell.split('\n') if x.strip()]
    ending = [x for x in lines if x.endswith(' ' + part)]
    if part in lines and lines.index(part) + 1 < len(lines):
        return lines[lines.index(part) + 1], None
    if len(ending) == 1:
        return ending[0][:-len(part)].strip(), None
    return None, f'p{page}: no range under {part!r} in band {band}'


def scheme_grid(year, level, page, table=None, cont=None, part=None):
    """The Ard / Meán / Íseal grid the scheme prints on a page: header label, each band's marks and bullets.
    table picks one of the page's tables by its index (a page carrying two grids, or a grid inside a page-sized
    frame); cont names the page a grid runs on to, whose first table carries the rest: a stretch with no band name
    finishes the last band's bullets (2026 HL Q7(b), p14 to p15), and the bands after it follow; part picks one
    named range in each band's range cell. Each band keeps the pieces it was read in (lift), so a bullet that runs
    over a page is checked against the scheme one page at a time and shown whole."""
    doc = P.open_pdf(P.paper_path(year, level, 'markingschemes'))
    tables = doc[page - 1].find_tables().tables
    pool = [tables[table]] if table is not None and table < len(tables) else [] if table is not None else tables
    for t in pool:
        blocks = grid_blocks(doc[page - 1], t.bbox)
        if not any(len(b) == 3 and b[0].strip() in BAND_NAMES for b in blocks):
            continue
        if blocks[0][0].strip() in BAND_NAMES:
            return None, f'p{page}: the grid has no header stretch'
        label = flat(blocks[0][0])
        bands = []

        def add(blocks, pg):
            for b in blocks:
                if len(b) != 3:
                    return f'p{pg}: a stretch has {len(b)} columns, not 3'
                name = b[0].strip()
                if name not in BAND_NAMES:
                    if not bands:
                        return f'p{pg}: text {flat(b[1])[:40]!r} before the first band'
                    bands[-1]['raw'].append(b[1])
                    continue
                cell, err = range_cell(b[2], part, pg, name)
                if err:
                    return err
                marks = printed_range(cell or '')
                if not marks:
                    return f'p{pg}: band range {cell!r} not read'
                bands.append({'label': name, 'marks': sorted(marks), 'raw': [b[1]],
                              'printed': ([part] if part else []) + [flat(x) for x in re.split(r'[\n|]', cell) if x.strip()]})
            return None

        err = add(blocks[1:], page)
        if err:
            return None, err
        if cont:
            more = doc[cont - 1].find_tables().tables
            if not more:
                return None, f'p{cont}: no table to carry on the grid from p{page}'
            err = add(grid_blocks(doc[cont - 1], more[0].bbox), cont)
            if err:
                return None, err
        if [b['label'] for b in bands] != list(BAND_NAMES):
            return None, f'p{page}: bands read {[b["label"] for b in bands]}, not Ard, Meán, Íseal'
        for b in bands:
            b['guidance'] = descriptor_lines('\n'.join(b['raw']))
            b['lift'] = [line for piece in b.pop('raw') for line in descriptor_lines(piece)]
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
                        'census': P.summary(year, level), 'lists': printed_lists(P.paper_path(year, level))}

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
        # an acknowledgement the paper splits over two lines ("Na híomhánna ar leathanach 6:" over its sites, 2026 OL)
        # is a list of its printed pieces, each lifted, then joined
        acks = [lifted(a, level, 'paper', f'{label} acknowledgement') for a in s['ack']]
        page = P.open_pdf(P.paper_path(year, level))[s['page'] - 1]
        lw = LEVEL_WORD[level]
        if s['kind'] == 'question-figure':
            return None
        return {
            'kind': s['kind'], 'label': s['label'], 'title': s['title'], 'pages': [s['page']],
            'regions': [{'p': s['page'], 'r': region(s['box'], page.rect.width, page.rect.height)}],
            'attribution': f"{'. '.join(acks)}. As printed in the SEC Junior Cycle Irish T1 {year} {lw} Level paper — © State Examinations Commission.",
            'presentationNote': PRESENT[s['kind']],
        }

    listen = spec.get('listening')
    waits = set() if listen else LISTENING
    audio_title = None
    if listen:
        if not RECORDING.fullmatch(listen['recording']):
            refusals.append(f"{year}: {listen['recording']!r} is not an Irish T1 listening recording")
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
        for line in lines:
            if squash(line) in texts[level]['lists']:
                refusals.append(f"{cid}: a printed list run together on one line; one line each: {texts[level]['lists'][squash(line)]}")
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
                url = f"https://www.examinations.ie/archive/exampapers/{year}/{listen['recording']}"
                card['audioMaterial'] = {
                    'kind': 'source-audio', 'label': lifted(f'Ceist {n}', level, 'paper', f'{cid} recording label'),
                    'title': audio_title, 'playbackUrl': url, 'secFileid': listen['recording'], 'canonicalUrl': url,
                    'attribution': '© State Examinations Commission.',
                    'presentationNote': 'Official Higher and Ordinary Level recording (one recording for the whole listening '
                                        f"test). Ceist {n} starts at about {listen['starts'][str(n)]}. Play the part named on the card."}
        if c['kind'] == 'question':
            rows = []
            for i, r in enumerate(c['rows'], 1):
                rid = f'{address}-{i}'
                if r['t'] == 'point' and r.get('place'):
                    # The scheme ticks one of a row of pictures the paper prints no typed name for: the picture is
                    # named by its place, in the fixed wording, and the tick is read from the page.
                    if not OWN_PLACE.fullmatch(r['place']) or not c.get('tick') or not c.get('source'):
                        refusals.append(f"{cid}: {r['place']!r} is not the fixed wording for a ticked, cut picture")
                    rows.append({'id': rid, 'kind': 'point', 'verbatim': r['place'], 'marks': r['m'],
                                 **({'contextNote': r['note']} if r.get('note') else {})})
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
                        # a list when the scheme prints the note in pieces (2026 HL Q9(a)'s two corrected sentences)
                        note_text = r['note'] if isinstance(r['note'], str) else ' '.join(flat(t) for t in r['note'])
                        if not r.get('own'):
                            lifted(r['note'], level, 'scheme', f'{cid} row note')
                        row['contextNote'] = note_text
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
            if c.get('practice'):
                # NextStepUni's own note on a points card (2023 HL Q9(a)'s 9 of 10): build-deck carries it as the
                # card's practiceNotes, shown under the app's label, never as a scheme row.
                card['practiceNotes'] = c['practice']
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
                    # 0 to the maximum, and no band is made up below (build-deck gridBands.mjs, jc-irish and jc-irish-t1 only).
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
                            for line in b['lift'] + b['printed']:
                                lifted(line, level, 'scheme', f'{cid} band')
                            bands.append({'label': b['label'], 'marks': b['marks'], 'guidance': b['guidance']})
                        crit['bands'] = bands
                    else:
                        if max(marks) != k['max']:
                            refusals.append(f'{cid}: grid on p{grid["page"]} tops at {max(marks)}, not {k["max"]}')
                        for b in g['bands']:
                            for line in b['lift'] + b['printed']:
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
            want = SCHEME_SHORT.get((str(year), level, q['n']), q['marks'])
            if marks_by_q.get((level, q['n'])) != want:
                refusals.append(f"{level} Q{q['n']}: cards add to {marks_by_q.get((level, q['n']))}, the paper prints {q['marks']}"
                                + (f' and the scheme {want}' if want != q['marks'] else ''))
        for leaf in census['leaves']:
            if leaf['q'] in waits:
                continue
            got = covered.pop((level, leaf['q'], leaf['label']), [])
            if len(got) != 1:
                refusals.append(f"{level} Q{leaf['q']}({leaf['label']}): on {len(got)} cards")
    for k, v in covered.items():
        refusals.append(f'{v}: carded ask {k} is not a census leaf')
    return cards, refusals, qtags, joins, waiting


def ack_text(ack):
    return ' '.join(flat(t) for t in ack) if isinstance(ack, list) else ack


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
            'attribution': f"{'. '.join(ack_text(a) for a in s['ack'])}. As printed in the SEC Junior Cycle Irish T1 {year} "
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
        topics = sorted(set(re.findall(r'"id": "(jc-irish-t1-\d+-\d+)"', src)), key=lambda t: [int(x) for x in t.split('-')[3:]])
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': 'curriculum.ts jc-irish-t1 outline (the specification\'s printed learning outcomes, under their strands)',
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
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(re.search(r'-(\d{4})-', k).group(1)) not in years}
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
