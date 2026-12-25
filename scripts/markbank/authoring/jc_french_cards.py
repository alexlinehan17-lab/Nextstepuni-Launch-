#!/usr/bin/env python3
"""
Junior Cycle French: build the Mark Bank cards for a sitting from the paper and its scheme.

    python3 scripts/markbank/authoring/jc_french_cards.py 2026            # write
    python3 scripts/markbank/authoring/jc_french_cards.py 2026 --check    # rebuild in memory, compare
    python3 scripts/markbank/authoring/jc_french_cards.py 2026 --crops <dir>   # also cut every source picture

Inputs: jc_french_paper.py (the census: one leaf per printed ask), jc-french-sittings/<year>.json (each card's
lifted words, rows, criteria and sources) and the scheme text (examiner-reports/jc-french/schemes/<year>-cl.md,
made with extract-scheme.py --columns, which build-deck traces against).
Outputs:
  scripts/markbank/authored/jc-french.json            every card of the sittings built so far (other years kept)
  scripts/atlas-model/filings/jc-french.json          card id -> [topic ids, how decided]
  scripts/paper-trail/topic-tags/tags/jc-french.json  the sitting's per-question topic tags (this year replaced)

Gates (the build refuses, never repairs): every question word, choice, title, matching statement, row note and
acknowledgement is the paper's text layer; every answer, option, guidance line, band descriptor, band range and
note is the scheme's; a matching card's answers are the scheme's printed key in order; Reading and Writing add up
and, once a sitting names its recording, Listening add up to the marks the paper prints for each section; every census
leaf is on exactly one card (Section A's wait only in a sitting that names no recording).

Listening (Section A: LISTENING.md in the lanes folder): a sitting whose spec has "listening": {"recording": <SEC file>,
"title": [pieces]} gives each Section A card audioMaterial naming that one recording by its SEC address; nothing is
fetched. The pictures, tick tables and letter boxes a listening part prints are its question figure (figures-jc-french.json
and a PNG), because beside a recording the card screen draws no source-illustration. The listening script the scheme
prints is never on a card. One answer is only a tick on a drawing (2023 Q4(c)): it is named by its place, "Third box from
the top", the only answer words on a card that are ours (jcFrenchScheme.mjs traces it).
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
import jc_french_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = 'jc-french'
LEVEL = 'common'
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-french.json')  # build-deck.mjs input
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-french.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-french.json')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-french/common.ts')
SITTINGS = os.path.join(HERE, 'jc-french-sittings')
REVIEWED_AT = '2026-12-16'
LISTENING_REVIEWED_AT = '2026-12-25'
SEP = ' — '
# Where a sentence prints its options stacked in the gap, not a blank (2023 Q16: "Il a grandi à / en / au Paris."):
# the deck's own blank, as 2024's and 2025's Q15 print it, marks where the options stand. Only a part line of a
# card with partChoices may carry it.
GAP = '_____________'
LISTENING = 'A'   # Section A, Listening: carded where the sitting's spec names its recording
RECORDING = re.compile(r'JC010CLP017[BE]V\.mp3')  # the one French recording a sitting has (jc/recordings/targets.json)
AUDIO_NOTE = ('Official Common Level recording (one recording for the whole listening test). '
              'Play the part named on the card.')
OWN_PLACE = re.compile(r'(First|Second|Third) box from the top')  # 2023 Q4(c): the paper labels no box
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-french.json')
FIGURE_DIR = os.path.join(ROOT, 'public/exam-figures/jc-french/markbank')
MANGLED = re.compile('[ƀ-ɏﬀ-ﬆ-�]')
ATTRIBUTION = 'As printed in the SEC Junior Cycle French {year} Common Level paper — © State Examinations Commission.'
PRESENT = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The pictures this question asks about, as the examination printed them.',
}
STOP = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'by', 'for', 'what', 'why', 'is', 'are', 'was', 'were', 'did',
        'does', 'do', 'how', 'which', 'this', 'you', 'your', 'from', 'on', 'that', 'with', 'according', 'following',
        'read', 'answer', 'questions', 'english', 'french', 'two', 'reasons', 'le', 'la', 'les', 'de', 'des', 'du',
        'est', 'que', 'qu', 'ce', 'en', 'et', 'un', 'une', 'quel', 'quelle', 'tu', 'ton', 'ta', 'tes', 'quels'}


def flat(text):
    return re.sub(r'\s+', ' ', text).strip()


def squash(text):
    """For the lift gates: case, spacing and bullets do not count; every letter, accent and figure does."""
    return re.sub(r'[\s•·]+', '', unicodedata.normalize('NFC', text)).lower()


def doc_text(path):
    doc = P.open_pdf(path)
    return flat(' '.join(l.text for i in range(doc.page_count) for l in P.page_lines(doc, i + 1)))


def concept(text, address):
    plain = unicodedata.normalize('NFKD', text.lower()).encode('ascii', 'ignore').decode()
    words = [w for w in re.findall(r'[a-z]+', plain) if w not in STOP and len(w) > 2]
    slug = '-'.join(words[:6])
    return f'{SUBJECT}-{slug}' if slug else f'{SUBJECT}-{address}'


def region(box, w, h, pad=0):
    x0, y0, x1, y1 = box
    return [round(max(0, x0 - pad) / w, 3), round(max(0, y0 - pad) / h, 3),
            round(min(w, x1 + pad) / w, 3), round(min(h, y1 + pad) / h, 3)]


def printed_range(text):
    """A band's marks as the scheme prints them: "3 - 4", "11 to 14 marks", "0"."""
    m = re.fullmatch(r'\s*(\d+)\s*(?:-|–|to)\s*(\d+)(?:\s*marks?)?\s*', text)
    if m:
        lo, hi = int(m.group(1)), int(m.group(2))
        return list(range(min(lo, hi), max(lo, hi) + 1))
    m = re.fullmatch(r'\s*(\d+)(?:\s*marks?)?\s*', text)
    return [int(m.group(1))] if m else None


def build(year):
    spec = json.load(open(os.path.join(SITTINGS, f'{year}.json')))
    cards, refusals, qtags, joins = [], [], {}, []
    md = open(os.path.join(ROOT, f'examiner-reports/{SUBJECT}/schemes/{year}-cl.md')).read()
    texts = {'paper': squash(doc_text(P.paper_path(year))), 'scheme': squash(md)}
    census = P.summary(year)
    page = P.open_pdf(P.paper_path(year))[0]
    pw, ph = page.rect.width, page.rect.height

    def lifted(text, where, label, gap=False):
        pieces = text if isinstance(text, list) else [text]
        for t in pieces:
            if gap and t == GAP:
                continue
            if MANGLED.search(t):
                refusals.append(f'{label}: mangled glyph in {t!r}')
            if squash(t) not in texts[where]:
                refusals.append(f'{label}: not found on the {where}: {t[:90]!r}')
        return ' '.join(flat(t) for t in pieces)

    def source_material(key, label):
        s = spec['sources'][key]
        if not s.get('ownTitle'):
            lifted(s['title'], 'paper', f'{label} source title')
        for a in s.get('ack', []):
            lifted(a, 'paper', f'{label} acknowledgement')
        # A source may add cuts after its own (2024 Q10(a): the text conversation, then the four pictures the part
        # offers; 2024 Q12(a): the recipe on page 14, then the tick table on page 15), drawn in the order given.
        cuts = [{'p': s['p'], 'box': s['box']}] + s.get('more', [])
        out = {'kind': s['kind'], 'label': s['label'], 'title': s['title'],
               'pages': list(dict.fromkeys(cut['p'] for cut in cuts)),
               'regions': [{'p': cut['p'], 'r': region(cut['box'], pw, ph)} for cut in cuts],
               'attribution': ''.join(f'{a}. ' for a in s.get('ack', [])) + ATTRIBUTION.format(year=year),
               'presentationNote': PRESENT[s['kind']]}
        # Drawn on the card under the question: the reading text and pictures a part sends the student to, never
        # behind a button (french.md: "Reading parts need their text on the card").
        return {'kind': out['kind'], 'displayInline': True, **{k: v for k, v in out.items() if k != 'kind'}}

    listen = spec.get('listening')
    audio_title = None
    if listen:
        if not RECORDING.fullmatch(listen['recording']):
            refusals.append(f"{year}: {listen['recording']!r} is not a French listening recording")
        audio_title = ' · '.join(lifted(t, 'paper', f'{year} recording title') for t in listen['title'])
    covered, marks_by_section, concepts = {}, {}, {}
    for c in spec['cards']:
        n, parts = c['q'], c['parts']
        address = f'q{n}' + (f"-{''.join(parts)}" if parts else '')
        cid = f'{SUBJECT}-{year}-cl-{address}'
        label_ref = '' if not parts else (f'({parts[0]})' if len(parts) == 1 else f'({parts[0]})–({parts[-1]})')
        q = next((x for x in census['questions'] if x['n'] == n), None)
        if not q:
            refusals.append(f'{cid}: no question {n} in the census')
            continue
        heard = q['section'] == LISTENING
        if heard and not listen:
            refusals.append(f'{cid}: a listening card in a sitting that names no recording')
            continue
        for p in parts or [None]:
            covered.setdefault((n, p), []).append(cid)
        lines = [lifted(x, 'paper', cid, gap=bool(c.get('partChoices'))) for x in c['question']]
        choices = [lifted(x, 'paper', f'{cid} choice') for x in c.get('choices', [])]
        # A question whose parts each offer their own printed options to tick (2023 Q16: seven sentences, three
        # words stacked in each): every option is the paper's, and build-deck checks they are the last lines of
        # their part.
        part_choices = [{'part': pc['part'], 'options': [lifted(o, 'paper', f'{cid} part choice') for o in pc['options']]}
                        for pc in c.get('partChoices', [])]
        question_text = '\n'.join(lines)
        # A stem is one paper line, or several (2024 Q9(c): the text's instruction, then the tick table's own
        # instruction above its Vrai / Faux rows), each lifted, one line each.
        stem = c.get('stem')
        if stem:
            stem = '\n'.join(lifted(x, 'paper', f'{cid} stem') for x in ([stem] if isinstance(stem, str) else stem))
        cpt = concept(question_text, address)
        if cpt in concepts:
            cpt = f'{cpt}-{year}-cl-{address}'
        concepts[cpt] = cid
        card = {'id': cid, 'subjectId': SUBJECT, 'year': year, 'level': LEVEL, 'section': q['section'],
                'questionRef': f'{year} CL Q{n}{label_ref}', 'topicId': f"{SUBJECT}-{c['topic']}"}
        if c.get('extra'):
            card['additionalTopicIds'] = [f'{SUBJECT}-{t}' for t in c['extra']]
        card['conceptId'] = cpt
        card['questionText'] = question_text
        if stem:
            card['stem'] = stem
        if heard and c.get('source'):
            card['questionFigureKey'] = f"{SUBJECT}-{year}-cl-{address}"
            card['questionFigureIncludesPrompt'] = False
        elif c.get('source'):
            card['sourceMaterial'] = source_material(c['source'], cid)
        if heard:
            url = f"https://www.examinations.ie/archive/exampapers/{year}/{listen['recording']}"
            card['audioMaterial'] = {'kind': 'source-audio', 'label': lifted(f'Question {n}', 'paper', f'{cid} recording label'),
                                     'title': audio_title, 'playbackUrl': url, 'secFileid': listen['recording'],
                                     'canonicalUrl': url, 'attribution': '© State Examinations Commission.',
                                     'presentationNote': AUDIO_NOTE}
        if c['kind'] == 'question':
            rows, answers = [], []
            for i, r in enumerate(c['rows'], 1):
                rid = f'{address}-{i}'
                if r['t'] == 'point' and r.get('place'):
                    # The scheme ticks one of three unlabelled boxes on a drawing and prints no word (2023 Q4(c)):
                    # the box is named by its place, in the fixed wording, and the tick is read from the page.
                    if not OWN_PLACE.fullmatch(r['place']) or not c.get('ticks') or not c.get('source'):
                        refusals.append(f"{cid}: {r['place']!r} is not the fixed wording for a ticked box on a cut drawing")
                    rows.append({'id': rid, 'kind': 'point', 'verbatim': r['place'], 'marks': r['m']})
                elif r['t'] in ('point', 'match'):
                    v = lifted(r['v'], 'scheme', f'{cid} row')
                    verbatim = v
                    if r['t'] == 'match':
                        # A matching row: the statement (or the picture's number) is the paper's, the answer the
                        # scheme's; build-deck traces the part after the dash.
                        verbatim = lifted(r['s'], 'paper', f'{cid} statement') + SEP + v
                        if c.get('ticks'):
                            # A true/false table (2024 Q9(c)): the scheme prints each statement again with its tick
                            # under "Vrai" or "Faux", which only the page shows. The statement is lifted from the
                            # scheme too; the column, read from the scheme page, is the scheme's own heading.
                            lifted(r['s'], 'scheme', f'{cid} ticked statement')
                        elif c.get('pairs'):
                            # A scheme that prints each pair on its own line (2025 Q9 "Laver la voiture 5"), not
                            # one key line: the phrase and its answer are lifted together, as printed. A phrase
                            # that wraps carries its number at the end of its first line (2024 Q11 "... sont
                            # restés 3" over "sauvages."), so the number may sit anywhere in the phrase.
                            # A scheme row too short for its phrase prints only the start (2023 Q12(c): "... à
                            # jouer au" with "football ?" cut off): schemeShows names that start, which must begin
                            # the paper's phrase, and the pair is checked with it.
                            shown = r.get('schemeShows', r['s'])
                            if not squash(r['s']).startswith(squash(shown)):
                                refusals.append(f'{cid}: {shown!r} does not begin {r["s"]!r}')
                            # The paper sets "As‐tu" with U+2010 and the scheme "As-tu" with a plain hyphen (2023
                            # Q12): the same printed mark, folded for this pairing only; the phrase itself was lifted
                            # from the paper exactly.
                            phrase, number = squash(shown).replace('\u2010', '-'), squash(r['v'])
                            if not any(phrase[:i] + number + phrase[i:] in texts['scheme']
                                       for i in range(len(phrase), -1, -1)):
                                lifted(f"{shown} {r['v']}", 'scheme', f'{cid} pair')
                        else:
                            answers.append(v)
                    row = {'id': rid, 'kind': 'point', 'verbatim': verbatim, 'marks': r['m']}
                    if r.get('note'):
                        lifted(r['note'], 'paper', f'{cid} row note')
                        row['contextNote'] = r['note']
                    if r.get('schemeNote'):
                        # The scheme's own line under an answer (2023 Q11(d) "[Award 1 mark for a full sentence or
                        # part thereof]"), lifted and shown under the row, never a mark to claim.
                        row['contextNote'] = '; '.join(lifted(x, 'scheme', f'{cid} scheme note') for x in r['schemeNote'])
                    rows.append(row)
                elif r['t'] == 'anyN':
                    opts = [lifted(o, 'scheme', f'{cid} option') for o in r['options']]
                    group = {'claimMax': r['claim'], 'perOption': r['per'], 'options': opts}
                    if r.get('steps'):
                        group['perOptionSteps'] = r['steps']
                    if r.get('optionMarks'):
                        # The scheme's partial credit, option by option (2024 Q9(b) "(Le) chien de Marcel
                        # (Ravidat)" 4 and "- chien 1 mark"): optionOf names the answer a partial credits.
                        group['optionMarks'] = r['optionMarks']
                        group['optionOf'] = r.get('optionOf') or [None] * len(opts)
                    if r.get('label'):
                        lifted(r['label'], 'scheme', f'{cid} group label')
                    row = {'id': rid, 'kind': 'anyN', 'verbatim': r.get('label') or 'The answers the scheme accepts in full',
                           'marks': None, 'group': group}
                    if r.get('note'):
                        lifted(r['note'], 'paper', f'{cid} row note')
                        row['contextNote'] = r['note']
                    if r.get('schemeNote'):
                        # The scheme's own steps under a list (2025 Q12(c) "Three items 3 marks", "Two items 2
                        # marks", "One item 1 mark"), each lifted, shown under the row.
                        row['contextNote'] = '; '.join(lifted(x, 'scheme', f'{cid} scheme note') for x in r['schemeNote'])
                    rows.append(row)
                elif r['t'] == 'parts':
                    # More marked lines than a card's six fixed rows (2026 Q15's seven blanks, 2 marks each): one
                    # criterion row under the scheme's own heading, each line a part on 0 or its marks, in the
                    # order the paper prints the blanks. The row's steps are every sum the parts can make.
                    head = lifted(r['v'], 'scheme', f'{cid} criterion')
                    lines = [{'id': f'p{j}', 'verbatim': lifted(p['v'], 'scheme', f'{cid} part'), 'marks': p['m'],
                              'permittedMarks': [0, p['m']]} for j, p in enumerate(r['parts'], 1)]
                    sums = {0}
                    for p in lines:
                        sums |= {s + p['marks'] for s in sums}
                    rows.append({'id': rid, 'kind': 'criterion', 'verbatim': head, 'marks': sum(p['marks'] for p in lines),
                                 'permittedMarks': sorted(sums), 'parts': lines})
                else:
                    refusals.append(f'{cid}: unknown row kind {r["t"]}')
            if answers or c.get('matching'):
                # The scheme prints a matching key as one line ("C A E B D" under "1 2 3 4 5"): the rows' answers,
                # in order, must be that line.
                key = c.get('matching') or ''
                lifted(key, 'scheme', f'{cid} matching key')
                if key.split() != answers:
                    refusals.append(f'{cid}: answers {answers} are not the scheme\'s key {key!r}')
            total = sum((sum(r['group'].get('perOptionSteps') or [r['group']['perOption']] * r['group']['claimMax'])
                         if r['kind'] == 'anyN' else r['marks']) for r in rows)
            gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
            if choices or c.get('ticks'):
                gates.append('tick-read-from-page')
            card['kind'] = 'question'
            if choices:
                card['questionChoices'] = choices
            if part_choices:
                card['partChoices'] = part_choices
            card.update(totalMarks=total, tariffModel={'kind': 'fixed'}, rows=rows,
                        schemePages=[c['schemePage']],
                        qa={'gates': gates, 'humanReviewedBy': 'agent-verified',
                            'humanReviewedAt': LISTENING_REVIEWED_AT if heard else REVIEWED_AT})
        else:
            criteria = []
            for k in c['criteria']:
                guidance = [lifted(g, 'scheme', f'{cid} guidance') for g in k.get('guidance', [])]
                # A criterion's label is the scheme's, or the paper's own question where the scheme's narrow
                # column wraps it around its "Content" heading (2024 Q16 "Décris ta région ou Content" over
                # "ton quartier.").
                lifted(k['label'], k.get('labelFrom', 'scheme'), f'{cid} criterion label')
                crit = {'id': k['id'], 'label': k['label'], 'maxMarks': k['max'],
                        'permittedMarks': list(range(0, k['max'] + 1)), 'guidance': guidance}
                if k.get('bands'):
                    crit['bands'] = bands_of(k['bands'], k['max'], cid, k['id'], lifted, refusals)
                if k.get('lower'):
                    lo = k['lower']
                    lifted([lo['label'], lo['rule']], 'scheme', f'{cid} lower scale')
                    crit['lowerScale'] = {'label': lo['label'], 'maxMarks': lo['max'],
                                          'permittedMarks': list(range(0, lo['max'] + 1)),
                                          'bands': bands_of(lo['bands'], lo['max'], cid, f"{k['id']} lower", lifted, refusals),
                                          'contentCriteria': lo['contentCriteria'], 'contentAtMost': lo['contentAtMost'],
                                          'rule': lo['rule']}
                criteria.append(crit)
            note = '\n'.join(lifted(x, 'scheme', f'{cid} marking note') for x in c.get('notes', []))
            total = sum(k['maxMarks'] for k in criteria)
            card.update(kind='rubric', totalMarks=total,
                        rubric={'system': 'french', 'taskRequirements': [], 'criteria': criteria,
                                'markingGuideNote': note, 'practiceNotes': c['practice']},
                        schemePages=[c['schemePage']])
        if len(parts) > 1:
            joins.append((cid, c['joinReason']))
        if total != c['marks']:
            refusals.append(f'{cid}: rows add to {total}, the spec says {c["marks"]}')
        marks_by_section[q['section']] = marks_by_section.get(q['section'], 0) + total
        cards.append(card)
        qtags.setdefault(n, []).append((card['topicId'], (card.get('additionalTopicIds') or [None])[0]))
    # --- census reconcile: every printed ask on exactly one card (listening once its recording is named); each
    # section's printed marks
    waiting = []
    for letter, sec in census['sections'].items():
        if letter == LISTENING and not listen:
            continue
        if marks_by_section.get(letter) != sec['marks']:
            refusals.append(f"Section {letter}: cards add to {marks_by_section.get(letter)}, the paper prints {sec['marks']}")
    for leaf in census['leaves']:
        if leaf['section'] == LISTENING and not listen:
            waiting.append((leaf['q'], leaf['label']))
            continue
        got = covered.pop((leaf['q'], leaf['label']), [])
        if len(got) != 1:
            refusals.append(f"Q{leaf['q']}({leaf['label']}): on {len(got)} cards")
    for k, v in covered.items():
        refusals.append(f'{v}: carded ask {k} is not a census leaf')
    return cards, refusals, qtags, joins, waiting


def bands_of(spec_bands, top, cid, which, lifted, refusals):
    """Each band's descriptor, guidance and printed range lifted; together they cover 0 to the top once."""
    bands = []
    for b in spec_bands:
        lifted([b['label'], b['range']] + b.get('guidance', []), 'scheme', f'{cid} {which} band')
        marks = printed_range(b['range'])
        if not marks:
            refusals.append(f'{cid}: {which} band range {b["range"]!r} not read')
            continue
        bands.append({'label': b['label'], 'marks': marks, 'guidance': [flat(g) for g in b.get('guidance', [])]})
    spans = sorted(m for b in bands for m in b['marks'])
    if spans != list(range(0, top + 1)):
        refusals.append(f'{cid}: {which} bands cover {spans}, not 0 to {top} once')
    return sorted(bands, key=lambda b: -b['marks'][0])


def question_figures(year, cards):
    """{key: (path, png, record)} for each listening card's pictures, cut from the paper at the sitting's box."""
    spec, made = json.load(open(os.path.join(SITTINGS, f'{year}.json'))), {}
    boxes = {f"{SUBJECT}-{year}-cl-q{c['q']}" + (f"-{''.join(c['parts'])}" if c['parts'] else ''): c.get('source') for c in spec['cards']}
    for card in cards:
        key = card.get('questionFigureKey')
        if not key:
            continue
        from PIL import Image
        s = spec['sources'][boxes[key]]
        shot = P.open_pdf(P.paper_path(year))[s['p'] - 1].get_pixmap(clip=fitz.Rect(*s['box']), dpi=150)
        out = io.BytesIO()
        Image.open(io.BytesIO(shot.tobytes('png'))).quantize(256, method=Image.Quantize.MEDIANCUT).save(out, 'png', optimize=True)
        png = out.getvalue()
        made[key] = (os.path.join(FIGURE_DIR, f'{key}.png'), png, {
            'src': f'/exam-figures/{SUBJECT}/markbank/{key}.png', 'md5': hashlib.md5(png).hexdigest(),
            'alt': s['alt'], 'lettersVisible': [], 'labelMeanings': [], 'questionRef': card['questionRef'],
            'year': year, 'level': LEVEL, 'attribution': ATTRIBUTION.format(year=year)})
    return made


def write_crops(year, cards, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    doc = P.open_pdf(P.paper_path(year))
    done = set()
    for card in cards:
        src = card.get('sourceMaterial')
        cut = src and (src['title'], json.dumps(src['regions']))
        if not src or cut in done:
            continue
        done.add(cut)
        for i, r in enumerate(src['regions'], 1):
            page = doc[r['p'] - 1]
            w, h = page.rect.width, page.rect.height
            x0, y0, x1, y1 = r['r']
            pix = page.get_pixmap(dpi=110, clip=fitz.Rect(x0 * w, y0 * h, x1 * w, y1 * h))
            pix.save(os.path.join(out_dir, f"source-{year}-{'-'.join(card['id'].split('-')[4:])}-{i}-p{r['p']}.png"))


def update_tags(year, question_tags):
    tags = json.load(open(TAGS)) if os.path.exists(TAGS) else []
    entry = {'subjectId': SUBJECT, 'level': LEVEL, 'lang': 'ev', 'year': year,
             'fileid': f'{P.fileid(year)}.pdf', 'paperKey': 'single', 'q': []}
    for n in sorted(question_tags):
        counts = {}
        for primary, extra in question_tags[n]:
            counts[primary] = counts.get(primary, 0) + 2
            if extra:
                counts[extra] = counts.get(extra, 0) + 1
        ranked = sorted(counts, key=lambda t: (-counts[t], t))
        item = {'n': str(n), 'primary': ranked[0]}
        if len(ranked) > 1:
            item['secondary'] = ranked[1]
        entry['q'].append(item)
    # Replace this paper's entry where it stands; a new one goes before the first English-version entry of an
    # earlier year, and the file's order is kept, so the diff is this paper only.
    same = [i for i, t in enumerate(tags) if (t['year'], t['fileid']) == (year, entry['fileid'])]
    if same:
        tags[same[0]] = entry
    else:
        later = [i for i, t in enumerate(tags) if t['lang'] == 'ev' and t['year'] < year]
        tags.insert(later[0] if later else len(tags), entry)
    # The Irish edition prints the same questions under the same numbers and pages (checked against the answer anchors
    # of all five years, 25 Dec 2026), so it is filed as this one: mirror-irish-edition.mjs would refuse it, because
    # its entry was first made without the listening questions.
    for t in tags:
        if (t['year'], t['lang'], t['level'], t['paperKey']) == (year, 'iv', LEVEL, 'single'):
            t['q'] = entry['q']
    return tags


def update_filings(cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        src = open(os.path.join(ROOT, 'curriculum.ts')).read()
        topics = sorted(set(re.findall(r'"id": "(jc-french-\d+-\d+)"', src)), key=lambda t: [int(x) for x in t.split('-')[2:]])
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': 'curriculum.ts jc-french outline (Junior Cycle French: strands of the specification)',
               'groups': [{'id': f'{SUBJECT}-common', 'level': 'common', 'label': 'Common Level', 'topics': topics}],
               'asks': {}}
    # File exactly the cards the deck build kept: run this script again after build-deck.mjs.
    built = set(re.findall(r'\bid: "([^"]+)"', open(BUILT).read())) if os.path.exists(BUILT) else set()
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
    deck = sorted(keep + cards, key=lambda c: (-c['year'], [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', c['id'])]))
    outputs = {DECK: dump(deck), FILINGS: dump(update_filings(cards)), TAGS: dump(update_tags(year, qtags))}
    figures = question_figures(year, cards)
    if figures or os.path.exists(FIGURES):
        records = json.load(open(FIGURES)) if os.path.exists(FIGURES) else {}
        records = {k: v for k, v in records.items() if v['year'] != year}
        records.update({k: rec for k, (_, _, rec) in figures.items()})
        outputs[FIGURES] = dump(dict(sorted(records.items())))
    print(f'{year}: {len(cards)} cards, {sum(c["totalMarks"] for c in cards)} marks; joins {len(joins)}; '
          f'listening parts waiting {len(waiting)}; refusals {len(refusals)}')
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
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(png)
    if crops:
        write_crops(year, cards, crops)


if __name__ == '__main__':
    main()
