#!/usr/bin/env python3
"""
Junior Cycle Music: build the Mark Bank cards for a sitting from the paper and its scheme.

    python3 scripts/markbank/authoring/jc_music_cards.py 2026            # write
    python3 scripts/markbank/authoring/jc_music_cards.py 2026 --check    # rebuild in memory, compare
    python3 scripts/markbank/authoring/jc_music_cards.py 2026 --crops <dir>   # also cut every source picture

Inputs: jc_music_paper.py (the census: one leaf per printed ask, keyed question, letter, roman),
jc-music-sittings/<year>.json (each card's lifted words, rows, criteria, sources and answer pictures, and
every part that waits) and the scheme text (examiner-reports/jc-music/schemes/<year>-cl.md, made with
extract-scheme.py --columns, which build-deck traces against).
Outputs:
  scripts/markbank/authored/jc-music.json            every card of the sittings built so far (other years kept)
  scripts/atlas-model/filings/jc-music.json          card id -> [topic ids, how decided]
  scripts/paper-trail/topic-tags/tags/jc-music.json  the sitting's per-question topic tags (this year replaced)
  components/MarkBank/figures-jc-music.json          the scheme's answer pictures, shown after the reveal, and
                                                     the pictures printed with the listening questions

A listening card (jc-music-sittings/<year>.json `excerpt`) carries the sitting's own recording: the examination's
music is on two sound files, Questions 1 to 3 on the first and Questions 4 to 6 on the second.

Gates (the build refuses, never repairs): every question word, stem, label and title is the paper's text layer;
every answer, option, guidance line, band descriptor, band range and note is the scheme's; every census leaf is
on exactly one card (or one card an excerpt, where a part asks the same of three) or named once as waiting; cards and waiting parts add to the
total the paper's cover prints.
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
import jc_music_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = 'jc-music'
LEVEL = 'common'
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-music.json')  # build-deck.mjs input
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-music.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-music.json')
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-music.json')
FIGURE_DIR = os.path.join(ROOT, 'public/exam-figures/jc-music/markbank')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-music/common.ts')
SITTINGS = os.path.join(HERE, 'jc-music-sittings')
REVIEWED_AT = '2026-12-22'
LISTENING_REVIEWED_AT = '2026-12-25'
# The two sound files of every sitting, 2022 to 2026 (jc/recordings/targets.json). JC046ZLP024EV and ZLP025EV are
# the practical examination's Aural Memory Tests, not this paper's.
RECORDINGS = {1: 'JC046CLP045EV.mp3', 2: 'JC046CLP046EV.mp3'}


def sound_file(n):
    return 1 if n <= 3 else 2


SEP = ' — '
ASK_NOTE = 'The scheme prints its answer as a picture: its print is shown on this card.'
MANGLED = re.compile('[\u0180-\u024f\ufb00-\ufb06\ufffd]')  # Latin Extended-B, ligatures, U+FFFD (a hyphen is not mangled)
ATTRIBUTION = 'As printed in the SEC Junior Cycle Music {year} Common Level paper — © State Examinations Commission.'
PRESENT = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The score this question is about, as the examination printed it.',
}
STOP = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'by', 'for', 'what', 'why', 'is', 'are', 'was', 'were', 'did',
        'does', 'do', 'how', 'which', 'this', 'you', 'your', 'from', 'on', 'that', 'with', 'one', 'own', 'task'}


def flat(text):
    return re.sub(r'\s+', ' ', text).strip()


def squash(text):
    """For the lift gates: case, spacing and bullets do not count; every letter, accent and figure does."""
    return re.sub(r'[\s•·]+', '', unicodedata.normalize('NFC', text)).lower()


def scheme_squash(text):
    # The scheme sets a chord's flat in the music font, whose text layer reads "-" (2026 p9 "B-", a Rousseau
    # glyph after a Calibri "B"); the card writes the sign itself. Folded for the scheme gate only.
    return squash(text.replace('♭', '-'))


def paper_rows(lines):
    """The paper read a printed row at a time: lines of one page within 3 points of each other, left to right.
    A label can sit a point below its text (2026 p14: "(ii)" at y 520, "A tempo marking." at y 519), which
    the plain reading order puts after its text; read by rows, "(ii) A tempo marking." is the print."""
    rows, last = [], None
    for page, x, y, _bold, t in sorted(lines, key=lambda l: (l[0], l[2])):
        if last and last[0] == page and y - last[1] <= 3:
            rows[-1].append((x, t))
        else:
            rows.append([(x, t)])
            last = (page, y)
    return squash(' '.join(t for row in rows for _, t in sorted(row, key=lambda r: r[0])))


def concept(text, address):
    plain = unicodedata.normalize('NFKD', text.lower()).encode('ascii', 'ignore').decode()
    words = [w for w in re.findall(r'[a-z]+', plain) if w not in STOP and len(w) > 2]
    slug = '-'.join(words[:6])
    return f'{SUBJECT}-{slug}' if slug else f'{SUBJECT}-{address}'


def region(box, w, h):
    x0, y0, x1, y1 = box
    return [round(max(0, x0) / w, 3), round(max(0, y0) / h, 3), round(min(w, x1) / w, 3), round(min(h, y1) / h, 3)]


def printed_range(text):
    """A band's marks as the scheme prints them: "25—28", "3 - 4", "0"."""
    m = re.fullmatch(r'\s*(\d+)\s*(?:-|–|—|to)\s*(\d+)(?:\s*marks?)?\s*', text)
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
        return list(range(min(lo, hi), max(lo, hi) + 1))
    m = re.fullmatch(r'\s*(\d+)(?:\s*marks?)?\s*', text)
    return [int(m.group(1))] if m else None


def part_key(n, part):
    """A sitting's part name ("f", "c-ii") as the census keys it: (question, letter, roman)."""
    letter, _, roman = part.partition('-')
    return (n, letter, roman or None)


def card_address(n, parts):
    letters = list(dict.fromkeys(p.partition('-')[0] for p in parts))
    if len(letters) == 1:
        romans = [p.partition('-')[2] for p in parts if '-' in p]
        return f'q{n}-{letters[0]}' + (f"-{'-'.join(romans)}" if romans else '')
    return f'q{n}-' + ''.join(letters)


def card_ref(year, n, parts):
    def one(p):
        letter, _, roman = p.partition('-')
        return f'({letter})' + (f'({roman})' if roman else '')
    label = one(parts[0]) if len(parts) == 1 else f'{one(parts[0])}–{one(parts[-1])[3:] if parts[0][0] == parts[-1][0] else one(parts[-1])}'
    return f'{year} CL Q{n}{label}'


def answer_key(year, n, parts):
    return f"{SUBJECT}-{year}-CL-scheme-q{n}-{'-'.join(parts)}"


def build(year):
    spec = json.load(open(os.path.join(SITTINGS, f'{year}.json')))
    cards, refusals, qtags, joins = [], [], {}, []
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    texts = {'paper': squash(' '.join(t for *_, t in P.lines(year))), 'scheme': scheme_squash(md),
             'paper rows': paper_rows(P.lines(year))}
    census = P.summary(year)
    with fitz.open(P.paper_path(year)) as doc:
        pw, ph = doc[0].rect.width, doc[0].rect.height

    def lifted(text, where, label):
        pieces = text if isinstance(text, list) else [text]
        for t in pieces:
            if MANGLED.search(t):
                refusals.append(f'{label}: mangled glyph in {t!r}')
            if where == 'paper' and squash(t) in texts['paper rows']:
                continue
            if (scheme_squash(t) if where == 'scheme' else squash(t)) not in texts[where]:
                refusals.append(f'{label}: not found on the {where}: {t[:90]!r}')
        return ' '.join(flat(t) for t in pieces)

    def notes(lines, label):
        # The scheme's own lines under an answer, each lifted, one a line as printed: never a mark to claim.
        return '\n'.join(lifted(x, 'scheme', label) for x in lines)

    def source_material(key, label):
        s = spec['sources'][key]
        if not s.get('ownTitle'):
            lifted(s['title'], 'paper', f'{label} source title')
        # A source may add cuts after its own (2026 Q2(c): the score on page 10, then the chord bank grid on
        # page 11), drawn in the order given.
        cuts = [{'p': s['p'], 'box': s['box']}] + s.get('more', [])
        return {'kind': s['kind'], 'displayInline': True, 'label': s['label'], 'title': s['title'],
                'pages': list(dict.fromkeys(cut['p'] for cut in cuts)),
                'regions': [{'p': cut['p'], 'r': region(cut['box'], pw, ph)} for cut in cuts],
                'attribution': ATTRIBUTION.format(year=year), 'presentationNote': PRESENT[s['kind']]}

    def recording(n, excerpts, label):
        # "Question 4 · Excerpt 7 and Excerpt 8": the paper's own words, read by Listening Studio.
        said = ' and '.join(lifted(f'Excerpt {x}', 'paper', f'{label} recording label') for x in excerpts)
        half = sound_file(n)
        url = f'https://www.examinations.ie/archive/exampapers/{year}/{RECORDINGS[half]}'
        # When the excerpt is first played, measured from the file itself (jc/jc-music/listening-tools/starts.json).
        start = spec['listening'].get('starts', {}).get(f'{n}-{excerpts[0]}')
        at = f' Excerpt {excerpts[0]} starts at about {start}.' if start else ''
        first, last = (1, 3) if half == 1 else (4, 6)
        return {'kind': 'source-audio',
                'label': f"{lifted(f'Question {n}', 'paper', f'{label} recording label')} · {said}",
                # The 2022 cover is set in a font with no text layer, so its title is read from the page.
                'title': ' · '.join(t if spec['listening'].get('titleFromPage') else lifted(t, 'paper', f'{year} recording title')
                                    for t in spec['listening']['title']),
                'playbackUrl': url, 'secFileid': RECORDINGS[half], 'canonicalUrl': url,
                'attribution': '© State Examinations Commission.',
                'presentationNote': f'Official recording, sound file {half} of 2: Questions {first} to {last}.{at} '
                                    'Play the excerpt named on the card.'}

    covered, concepts, carded, named = {}, {}, 0, set()
    for c in spec['cards']:
        n, parts = c['q'], c['parts']
        address = card_address(n, parts)
        heard = c.get('excerpt')
        if c.get('name'):
            # A part that asks the same of three excerpts (2022 Q4(a), 2023 Q1(a)): one card an excerpt.
            address += '-' + c['name'].lower().replace(' ', '-')
        cid = f'{SUBJECT}-{year}-cl-{address}'
        if c.get('name'):
            named.add(cid)
        for p in parts:
            covered.setdefault(part_key(n, p), []).append(cid)
        lines = [lifted(x, 'paper', cid) for x in c['question']]
        question_text = '\n'.join(lines)
        stem = c.get('stem')
        if stem:
            stem = '\n'.join(lifted(x, 'paper', f'{cid} stem') for x in ([stem] if isinstance(stem, str) else stem))
        cpt = concept(question_text, address)
        if cpt in concepts:
            cpt = f'{cpt}-{year}-cl-{address}'
        concepts[cpt] = cid
        card = {'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': LEVEL, 'section': f'Q{n}',
                'questionRef': card_ref(year, n, parts) + (f" ({lifted(c['name'], 'paper', f'{cid} name')})" if c.get('name') else ''),
                'topicId': f"{SUBJECT}-{c['topic']}",
                'conceptId': cpt, 'questionText': question_text}
        if stem:
            card['stem'] = stem
        if heard and c.get('source'):
            card['questionFigureKey'] = cid
            card['questionFigureIncludesPrompt'] = False
        elif c.get('source'):
            card['sourceMaterial'] = source_material(c['source'], cid)
        if heard:
            card['audioMaterial'] = recording(n, heard, cid)
        choices = [lifted(x, 'paper', f'{cid} choice') for x in c.get('choices', [])]
        part_choices = [{'part': pc['part'], 'options': [lifted(o, 'paper', f'{cid} part choice') for o in pc['options']]}
                        for pc in c.get('partChoices', [])]
        if choices:
            card['questionChoices'] = choices
            if c.get('pick'):
                card['questionChoicesPick'] = c['pick']
        if part_choices:
            card['partChoices'] = part_choices
        if c['kind'] == 'question':
            rows = []
            for i, r in enumerate(c['rows'], 1):
                rid = f'{address}-{i}'
                if r['t'] == 'point':
                    # A box the scheme numbers (2026 Q2(c) "Box 1 — C"): the name is the scheme picture's
                    # numbering, the answer the scheme's; build-deck traces the part after the dash.
                    v = lifted(r['v'], 'scheme', f'{cid} row')
                    # `head`: the paper's own label or statement, the answer the scheme's (a listening card's ticks).
                    front = r.get('box') or (lifted(r['head'], 'paper', f'{cid} answer label') if r.get('head') else None)
                    row = {'id': rid, 'kind': 'point', 'verbatim': f'{front}{SEP}{v}' if front else v,
                           'marks': r['m']}
                elif r['t'] == 'criterion':
                    # A describe part the scheme marks out of its total by how full the answer is (2026 Q1(f)
                    # "Fully correct = 4 marks ... Some merit = 1 mark"): the answer line's label is the paper's,
                    # the answers the scheme lists are the scheme's, and the student places themself 0 to the top.
                    # A dictated note or a chord box (`box`) is numbered left to right, as the scheme says to mark
                    # it; a rhythm marked a mark a note has no label, only the scheme's own marking line.
                    head = r.get('box') or (lifted(r['head'], 'paper', f'{cid} answer label') if r.get('head') else '')
                    # The marks a student may claim, rising from 0 to the top: every mark between, or only the
                    # marks the scheme prints (2025 Q2(a)(i) "If written as ¾ = 4 marks", "If only number 3
                    # written = 2 marks": 0, 2 or 4). build-deck's tariff check reads them the same way.
                    s = r['steps']
                    if not s or s[0] != 0 or s[-1] != r['m'] or any(a >= b for a, b in zip(s, s[1:])):
                        refusals.append(f'{cid}: steps {s} do not rise from 0 to {r["m"]}')
                    if isinstance(r['v'], list):
                        # A list the scheme prints one answer a line (2026 Q1(f), desk 22 Dec): the label on its own
                        # line, then each answer on its own line; build-deck traces what follows the dash.
                        v = '\n'.join(lifted(x, 'scheme', f'{cid} criterion') for x in r['v'])
                        verbatim = f'{head}{SEP.rstrip()}\n{v}'
                    else:
                        verbatim = (head + SEP if head else '') + lifted(r['v'], 'scheme', f'{cid} criterion')
                    row = {'id': rid, 'kind': 'criterion', 'verbatim': verbatim, 'marks': r['m'],
                           'permittedMarks': r['steps']}
                elif r['t'] == 'ask':
                    # A part the scheme answers only in its picture (2026 Q3(g): the symbols it draws; Q3(b)(iii):
                    # the triad it ticks): the row is the paper's own ask, the answer the scheme's print, shown as
                    # the card's solution picture. build-deck checks the ask is the card's question text.
                    if not c.get('answerPicture'):
                        refusals.append(f'{cid}: an ask row needs the scheme picture that answers it')
                    row = {'id': rid, 'kind': 'point', 'verbatim': lifted(r['v'], 'paper', f'{cid} ask'),
                           'marks': r['m'], 'ask': True, 'contextNote': ASK_NOTE}
                elif r['t'] == 'anyN':
                    opts = [lifted(o, 'scheme', f'{cid} option') for o in r['options']]
                    group = {'claimMax': r['claim'], 'perOption': r['per'], 'options': opts}
                    if r.get('optionMarks'):
                        # The scheme's lower credit, chord by chord (2026 Q2(c) box 2 "F or Dm", "Am=2m").
                        group['optionMarks'] = r['optionMarks']
                        group['optionOf'] = r.get('optionOf') or [None] * len(opts)
                        if max(r['optionMarks']) != r['per']:
                            refusals.append(f'{cid}: {r["label"]} tops at {max(r["optionMarks"])}, per {r["per"]}')
                    row = {'id': rid, 'kind': 'anyN', 'verbatim': r['label'], 'marks': None, 'group': group}
                else:
                    refusals.append(f'{cid}: unknown row kind {r["t"]}')
                    continue
                if r.get('picture') and not c.get('answerPicture'):
                    refusals.append(f'{cid}: a row answered in the scheme picture needs it')
                if r.get('schemeNote') or r.get('picture'):
                    row['contextNote'] = '\n'.join(([ASK_NOTE] if r.get('picture') else [])
                                                   + ([notes(r['schemeNote'], f'{cid} scheme note')] if r.get('schemeNote') else []))
                rows.append(row)
            total = sum(r['group']['perOption'] * r['group']['claimMax'] if r['kind'] == 'anyN' else r['marks']
                        for r in rows)
            card.update(kind='question', totalMarks=total, tariffModel={'kind': 'fixed'}, rows=rows,
                        schemePages=[c['schemePage']])
            if c.get('practice'):
                card['practiceNotes'] = c['practice']
            if c.get('answerPicture'):
                card['figureKey'] = answer_key(year, n, parts)
            gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
            if c.get('ticks'):
                gates.append('tick-read-from-page')
            card['qa'] = {'gates': gates, 'humanReviewedBy': 'agent-verified',
                          'humanReviewedAt': LISTENING_REVIEWED_AT if heard else REVIEWED_AT}
        else:
            criteria = []
            for k in c['criteria']:
                guidance = [lifted(g, 'scheme', f'{cid} guidance') for g in k.get('guidance', [])]
                # A criterion's label is the scheme's heading, or the paper's own question where the scheme
                # prints only the answer (2026 Q5(c)(ii)).
                lifted(k['label'], k.get('labelFrom', 'scheme'), f'{cid} criterion label')
                crit = {'id': k['id'], 'label': k['label'], 'maxMarks': k['max'],
                        'permittedMarks': list(range(0, k['max'] + 1)), 'guidance': guidance}
                if k.get('bands'):
                    crit['bands'] = bands_of(k['bands'], k['max'], cid, k['id'], lifted, refusals, texts['scheme'])
                criteria.append(crit)
            total = sum(k['maxMarks'] for k in criteria)
            card.update(kind='rubric', totalMarks=total,
                        rubric={'system': 'french', 'taskRequirements': [], 'criteria': criteria,
                                'markingGuideNote': notes(c.get('notes', []), f'{cid} marking note'),
                                'practiceNotes': c['practice']},
                        schemePages=[c['schemePage']] + c.get('morePages', []))
        if len(parts) > 1:
            joins.append((cid, c['joinReason']))
        if total != c['marks']:
            refusals.append(f'{cid}: rows add to {total}, the spec says {c["marks"]}')
        carded += total
        cards.append(card)
        qtags.setdefault(n, []).append((card['topicId'], c['marks']))
    # --- census reconcile: every printed ask on exactly one card or named once as waiting; marks add to the cover
    leaves = {P.key(leaf): leaf for leaf in census['leaves']}
    by_ref = {P.ref(leaf): P.key(leaf) for leaf in census['leaves']}
    waiting, waiting_marks = [], 0
    for w in spec['waiting']:
        # A waiting part is filed under the learning outcome it examines, as a card is, so Paper Trail tags
        # every printed question from what it asks (jc/jc-music/learning-outcomes.md; 22 Dec 2026).
        if not w.get('topic'):
            refusals.append(f"waiting {w['parts'][0]}: no topic")
        else:
            for n in dict.fromkeys(int(re.match(r'Q(\d+)', r).group(1)) for r in w['parts']):
                qtags.setdefault(n, []).append((f"{SUBJECT}-{w['topic']}", w['marks']))
        for r in w['parts']:
            if r not in by_ref:
                refusals.append(f'waiting {r}: not a census leaf')
                continue
            covered.setdefault(by_ref[r], []).append(f"waiting ({w['why']})")
            waiting.append((r, w['why']))
        waiting_marks += w['marks']
    for k in leaves:
        got = covered.pop(k, [])
        if len(got) != 1 and not (len(got) > 1 and set(got) <= named):
            refusals.append(f'{P.ref(leaves[k])}: on {got or "nothing"}')
    for k, v in covered.items():
        refusals.append(f'{v}: part {k} is not a census leaf')
    if carded + waiting_marks != census['total']:
        refusals.append(f'cards {carded} + waiting {waiting_marks} != the cover total {census["total"]}')
    return spec, cards, refusals, qtags, joins, waiting


def bands_of(spec_bands, top, cid, which, lifted, refusals, scheme_text):
    """Each band's descriptor, guidance and printed range lifted; together they cover 0 to the top once."""
    bands = []
    for b in spec_bands:
        label = b['label']
        if isinstance(label, list):
            # A descriptor the band number splits in the print (2023 p15: "... sense of direction in", "1",
            # "melody."): two pieces, and between them on the scheme only that band's number.
            first, rest = (scheme_squash(x) for x in label)
            if len(label) != 2 or not re.search(re.escape(first) + r'\d' + re.escape(rest), scheme_text):
                refusals.append(f'{cid}: {which} band {label!r} is not two pieces split by a band number')
            label = ' '.join(flat(x) for x in label)
        else:
            lifted(label, 'scheme', f'{cid} {which} band')
        lifted([b['range']] + b.get('guidance', []), 'scheme', f'{cid} {which} band')
        marks = printed_range(b['range'])
        if not marks:
            refusals.append(f'{cid}: {which} band range {b["range"]!r} not read')
            continue
        bands.append({'label': label, 'marks': marks, 'guidance': [flat(g) for g in b.get('guidance', [])]})
    spans = sorted(m for b in bands for m in b['marks'])
    if spans != list(range(0, top + 1)):
        refusals.append(f'{cid}: {which} bands cover {spans}, not 0 to {top} once')
    return sorted(bands, key=lambda b: -b['marks'][0])


def write_crops(year, spec, cards, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    with fitz.open(P.paper_path(year)) as doc:
        done = set()
        for card in cards:
            src = card.get('sourceMaterial')
            if not src or src['title'] in done:
                continue
            done.add(src['title'])
            for i, r in enumerate(src['regions'], 1):
                page = doc[r['p'] - 1]
                w, h = page.rect.width, page.rect.height
                x0, y0, x1, y1 = r['r']
                pix = page.get_pixmap(dpi=110, clip=fitz.Rect(x0 * w, y0 * h, x1 * w, y1 * h))
                pix.save(os.path.join(out_dir, f"source-{year}-{card['id'].split('-cl-')[1]}-{i}-p{r['p']}.png"))


def question_figures(year, spec, cards):
    """Each listening card's printed picture, cut from the paper at the sitting's boxes, one under the other. Beside a
    recording the card screen draws no sourceMaterial picture, so a listening card's print is its question figure."""
    from PIL import Image
    made = {}
    with fitz.open(P.paper_path(year)) as doc:
        for card, c in zip(cards, spec['cards']):
            key = card.get('questionFigureKey')
            if not key:
                continue
            s = spec['sources'][c['source']]
            shots = []
            for cut in [{'p': s['p'], 'box': s['box']}] + s.get('more', []):
                shot = doc[cut['p'] - 1].get_pixmap(clip=fitz.Rect(*cut['box']), dpi=150)
                shots.append(Image.open(io.BytesIO(shot.tobytes('png'))).convert('RGB'))
            sheet = Image.new('RGB', (max(i.width for i in shots), sum(i.height for i in shots) + 12 * (len(shots) - 1)), 'white')
            top = 0
            for i in shots:
                sheet.paste(i, (0, top))
                top += i.height + 12
            out = io.BytesIO()
            sheet.quantize(256, method=Image.Quantize.MEDIANCUT).save(out, 'png', optimize=True)
            os.makedirs(FIGURE_DIR, exist_ok=True)
            with open(os.path.join(FIGURE_DIR, f'{key}.png'), 'wb') as f:
                f.write(out.getvalue())
            made[key] = {'src': f'/exam-figures/{SUBJECT}/markbank/{key}.png', 'md5': hashlib.md5(out.getvalue()).hexdigest(),
                         'alt': s['alt'], 'lettersVisible': [], 'labelMeanings': [], 'questionRef': card['questionRef'],
                         'year': year, 'level': LEVEL, 'attribution': ATTRIBUTION.format(year=year)}
    return made


def answer_pictures(year, spec, cards):
    """Crop each answer picture from the scheme page and record it in the subject's figure manifest."""
    manifest = json.load(open(FIGURES)) if os.path.exists(FIGURES) else {}
    manifest = {k: v for k, v in manifest.items() if v.get('year') != year}
    with fitz.open(P.scheme_path(year)) as doc:
        for c in spec['cards']:
            pic = c.get('answerPicture')
            if not pic:
                continue
            key = answer_key(year, c['q'], c['parts'])
            rel = f'exam-figures/{SUBJECT}/markbank/{key}.png'
            os.makedirs(os.path.join(ROOT, 'public', os.path.dirname(rel)), exist_ok=True)
            doc[pic['p'] - 1].get_pixmap(dpi=144, clip=fitz.Rect(*pic['box'])).save(os.path.join(ROOT, 'public', rel))
            md5 = hashlib.md5(open(os.path.join(ROOT, 'public', rel), 'rb').read()).hexdigest()
            manifest[key] = {'src': '/' + rel, 'md5': md5, 'alt': pic['alt'], 'solution': True, 'lettersVisible': [],
                             'labelMeanings': [], 'questionRef': card_ref(year, c['q'], c['parts']), 'year': year,
                             'level': 'common', 'schemePage': pic['p'],
                             'attribution': f'SEC Junior Cycle Music {year} Common Level marking scheme — © State Examinations Commission'}
    manifest.update(question_figures(year, spec, cards))
    return dict(sorted(manifest.items()))


def update_tags(year, question_tags):
    tags = json.load(open(TAGS)) if os.path.exists(TAGS) else []
    entry = {'subjectId': SUBJECT, 'level': LEVEL, 'lang': 'ev', 'year': year,
             'fileid': f'{P.fileid(year)}.pdf', 'paperKey': 'single', 'q': []}
    # A question's topics rank by the marks the paper puts on each, then by how many cards and waiting parts carry
    # it: ranked by count alone, a tie went to the lowest id, so 2023 Q6's 8-mark form part led over its 15-mark
    # style card and 2025 Q3's 12 marks of form over its 30-mark composing task (JC Music lane, 22 Dec 2026).
    for n in sorted(question_tags):
        marks, counts = {}, {}
        for topic, m in question_tags[n]:
            marks[topic] = marks.get(topic, 0) + m
            counts[topic] = counts.get(topic, 0) + 1
        ranked = sorted(marks, key=lambda t: (-marks[t], -counts[t], t))
        item = {'n': str(n), 'primary': ranked[0]}
        if len(ranked) > 1:
            item['secondary'] = ranked[1]
        entry['q'].append(item)
    same = [i for i, t in enumerate(tags) if (t['year'], t['fileid']) == (year, entry['fileid'])]
    if same:
        tags[same[0]] = entry
    else:
        later = [i for i, t in enumerate(tags) if t['lang'] == 'ev' and t['year'] < year]
        tags.insert(later[0] if later else len(tags), entry)
    return tags


def curriculum_topics():
    src = open(os.path.join(ROOT, 'curriculum.ts')).read()
    return sorted(set(re.findall(r'"id": "(jc-music-\d+-\d+)"', src)), key=lambda t: [int(x) for x in t.split('-')[2:]])


def update_filings(cards):
    fil = json.load(open(FILINGS)) if os.path.exists(FILINGS) else {'v': 1, 'subject': SUBJECT, 'asks': {}}
    # The headings are the specification's 36 learning outcomes in its three strands, read into curriculum.ts on
    # 22 Dec 2026 (jc/jc-music/learning-outcomes.md); the old placeholder heading is gone.
    fil['headingSource'] = ('curriculum.ts jc-music outline (Junior Cycle Music specification: three strands, '
                            '36 learning outcomes, as printed)')
    fil['groups'] = [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': curriculum_topics()}]
    fil = {'v': fil['v'], 'subject': fil['subject'], 'headingSource': fil['headingSource'], 'groups': fil['groups'],
           **{k: v for k, v in fil.items() if k not in ('v', 'subject', 'headingSource', 'groups')}}
    # File exactly the cards the deck build kept: run this script again after build-deck.mjs.
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
    years = {c['year'] for c in cards}
    fil['asks'] = {k: v for k, v in fil['asks'].items() if int(k.split('-')[2]) not in years}
    for c in cards:
        if c['id'] in built:
            fil['asks'][c['id']] = [[c['topicId']], 'r1']
    fil['asks'] = dict(sorted(fil['asks'].items()))
    return fil


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def main():
    year = int(sys.argv[1])
    check = '--check' in sys.argv
    crops = sys.argv[sys.argv.index('--crops') + 1] if '--crops' in sys.argv else None
    spec, cards, refusals, qtags, joins, waiting = build(year)
    # Paper Trail tags every printed question from its cards and waiting parts; a question with neither is refused.
    topics = curriculum_topics()
    for q in P.summary(year)['questions']:
        if q['n'] not in qtags:
            refusals.append(f"Q{q['n']}: no card or waiting part gives it a topic")
    for n, ids in qtags.items():
        for t, _marks in ids:
            if t not in topics:
                refusals.append(f'Q{n}: {t} is not a jc-music learning outcome in curriculum.ts')
    old = json.load(open(DECK)) if os.path.exists(DECK) else []
    keep = [c for c in old if c['year'] != year]
    deck = sorted(keep + cards, key=lambda c: (-c['year'], [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', c['id'])]))
    outputs = {DECK: dump(deck), FILINGS: dump(update_filings(cards)), TAGS: dump(update_tags(year, qtags))}
    if any(c.get('answerPicture') for c in spec['cards']) or os.path.exists(FIGURES):
        outputs[FIGURES] = dump(answer_pictures(year, spec, cards))
    print(f'{year}: {len(cards)} cards, {sum(c["totalMarks"] for c in cards)} marks; joins {len(joins)}; '
          f'parts waiting {len(waiting)} ({sum(1 for _, w in waiting if w == "listening")} listening, '
          f'{sum(1 for _, w in waiting if w != "listening")} doubt); refusals {len(refusals)}')
    for r in refusals:
        print('  REFUSED', r)
    if refusals:
        sys.exit(1)
    if check:
        stale = [p for p, text in outputs.items() if not os.path.exists(p) or open(p).read() != text]
        print('  stale:', [os.path.relpath(p, ROOT) for p in stale] or 'none')
        sys.exit(1 if stale else 0)
    for p, text in outputs.items():
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(text)
    if crops:
        write_crops(year, spec, cards, crops)


if __name__ == '__main__':
    main()
