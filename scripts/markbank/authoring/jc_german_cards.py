#!/usr/bin/env python3
"""
Junior Cycle German: build the Mark Bank cards for a sitting from the paper and its scheme.

    python3 scripts/markbank/authoring/jc_german_cards.py 2026            # write
    python3 scripts/markbank/authoring/jc_german_cards.py 2026 --check    # rebuild in memory, compare
    python3 scripts/markbank/authoring/jc_german_cards.py 2026 --crops <dir>   # also cut every source picture

Inputs: jc_german_paper.py (the census: one leaf per printed ask), jc-german-sittings/<year>.json (each card's
lifted words, rows, criteria and sources) and the scheme text (examiner-reports/jc-german/schemes/<year>-cl.md,
made with extract-scheme.py --columns, which build-deck traces against).
Outputs:
  scripts/markbank/authored/jc-german.json            every card of the sittings built so far (other years kept)
  scripts/atlas-model/filings/jc-german.json          card id -> [topic ids, how decided]
  scripts/paper-trail/topic-tags/tags/jc-german.json  the sitting's per-question topic tags (this year replaced)

Gates (the build refuses, never repairs): every question word, choice, title, matching statement, row note and
acknowledgement is the paper's text layer; every answer, option, guidance line, band descriptor, band range and
note is the scheme's; a matching card's answers are the scheme's printed key in order; Reading and Writing and, once
a sitting names its recording, Listening add up to the marks the paper prints for each section; every census leaf is
on exactly one card, or on one card a person where a card is named (Section A's wait only in a sitting that names no
recording).

Listening (Section A), as French's and Spanish's: a sitting whose spec has "listening": {"recording": <SEC file>,
"title": [pieces]} gives each Section A card audioMaterial naming that one recording by its SEC address; nothing is
fetched. The pictures, grids and gapped names and numbers a listening part prints are its question figure
(figures-jc-german.json and a PNG), because beside a recording the card screen draws no source-illustration; a figure
may be several cuts set one under the other (a grid's column heads, then one person's row). An answer the scheme pays
only on its own ("Allow Instruments (2 marks), if only answer", 2026 Q7(c)) is a route of its own (`route`, `alone`).
The listening script the scheme prints is never on a card.

German rows the French build did not need: a 'step' row is one answer the scheme marks on printed steps, a
criterion row on 0, the partial mark and the full mark ("Incorrect capitals: 1 mark" under a 2-mark word, 2026
Q18 and Q19; "Allow grill 1 mark", Q16(b); "Allow he is afraid/scared/anxious (1)", Q17(f)), the scheme's words
for the partial mark shown under it. A matching row whose picture the paper does not number (2026 Q12's four
picture sequences) names it by its place on the page ("Second picture sequence from the top"), the only words on a card that are
neither the paper's nor the scheme's.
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
import jc_german_paper as P  # noqa: E402

ROOT = P.ROOT
SUBJECT = 'jc-german'
LEVEL = 'common'
DECK = os.path.join(ROOT, 'scripts/markbank/authored/jc-german.json')  # build-deck.mjs input
FILINGS = os.path.join(ROOT, 'scripts/atlas-model/filings/jc-german.json')
TAGS = os.path.join(ROOT, 'scripts/paper-trail/topic-tags/tags/jc-german.json')
BUILT = os.path.join(ROOT, 'components/MarkBank/cards/jc-german/common.ts')
SITTINGS = os.path.join(HERE, 'jc-german-sittings')
REVIEWED_AT = '2026-12-16'
SEP = ' — '
LISTENING = 'A'   # Section A, Listening: carded where the sitting's spec names its recording
LISTENING_REVIEWED_AT = '2026-12-25'
RECORDING = re.compile(r'JC011[CZ]LP0[01][07]BV\.mp3')  # the one German recording a sitting has (jc/recordings/targets.json)
AUDIO_NOTE = ('Official Common Level recording (one recording for the whole listening test). '
              'Play the part named on the card.')
FIGURES = os.path.join(ROOT, 'components/MarkBank/figures-jc-german.json')
FIGURE_DIR = os.path.join(ROOT, 'public/exam-figures/jc-german/markbank')
MANGLED = re.compile('[ƀ-ɏﬀ-ﬆ-�]')
ATTRIBUTION = 'As printed in the SEC Junior Cycle German {year} Common Level paper — © State Examinations Commission.'
PRESENT = {
    'source-text': 'The printed material this question is about, exactly as the examination set it, cut where the questions begin.',
    'source-illustration': 'The pictures this question asks about, as the examination printed them.',
}
STOP = {'the', 'a', 'an', 'of', 'to', 'in', 'and', 'or', 'by', 'for', 'what', 'why', 'is', 'are', 'was', 'were', 'did',
        'does', 'do', 'how', 'which', 'this', 'you', 'your', 'from', 'on', 'that', 'with', 'according', 'following',
        'read', 'answer', 'questions', 'english', 'german', 'two', 'reasons', 'give', 'details', 'paragraph',
        'der', 'die', 'das', 'den', 'dem', 'des', 'und', 'ist', 'ein', 'eine', 'einen', 'du', 'ich', 'er', 'sie', 'es',
        'im', 'mit', 'zu', 'zum', 'auf', 'wie', 'wer', 'bei', 'dir', 'deine', 'deinem', 'deiner', 'gern', 'gerne'}
OWN_PLACE = re.compile(r'(First|Second|Third|Fourth|Fifth|Sixth) picture sequence from the top')   # 2026 Q12: the paper numbers no sequence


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

    def lifted(text, where, label):
        pieces = text if isinstance(text, list) else [text]
        for t in pieces:
            if MANGLED.search(t):
                refusals.append(f'{label}: mangled glyph in {t!r}')
            if squash(t) not in texts[where]:
                refusals.append(f'{label}: not found on the {where}: {t[:90]!r}')
        return ' '.join(flat(t) for t in pieces)

    def head(r, cid):
        """A row's heading in front of its answer, "Why — garden table too big" (the desk, 16 Dec 2026: the scheme's
        headings go in front of the answer, not in the note under it). The heading is the paper's word for it
        ("Why:", "(caretaker)"), lifted from the paper unless headFrom says the scheme; a closing colon is dropped
        because the dash stands in its place. Build-deck traces the part after the dash. On a card that joins (i)
        and (ii), the part the answer belongs to goes first, "(ii) — (up to) 8", "(i) Length — 12 metres/m" (the
        desk, 16 Dec 2026)."""
        own = lifted(r['part'], 'paper', f'{cid} row part') if r.get('part') else ''
        if not r.get('head'):
            return own + SEP if own else ''
        heading = lifted(r['head'], r.get('headFrom', 'paper'), f'{cid} row heading').rstrip(':').rstrip()
        return ' '.join(x for x in (own, heading) if x) + SEP

    def context(r, cid):
        """A row's note: the paper's words it answers ("Tokyo:", "Why:"), then the scheme's own notes under it."""
        notes = [lifted(r['note'], 'paper', f'{cid} row note')] if r.get('note') else []
        notes += [lifted(x, 'scheme', f'{cid} scheme note') for x in r.get('schemeNote', [])]
        return '; '.join(notes).replace('.; ', '. ')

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
        # behind a button (french.md, which German follows: "Reading parts need their text on the card").
        return {'kind': out['kind'], 'displayInline': True, **{k: v for k, v in out.items() if k != 'kind'}}

    listen = spec.get('listening')
    audio_title = None
    if listen:
        if not RECORDING.fullmatch(listen['recording']):
            refusals.append(f"{year}: {listen['recording']!r} is not a German listening recording")
        audio_title = ' · '.join(lifted(t, 'paper', f'{year} recording title') for t in listen['title'])
    covered, marks_by_section, concepts = {}, {}, {}
    for c in spec['cards']:
        n, parts = c['q'], c['parts']
        address = f'q{n}' + (f"-{''.join(parts)}" if parts else '')
        # A printed question the scheme marks as separate pieces that share nothing (2023 Q12: Viktoria 14 and
        # Joshua 14, two texts and two tables; the desk, 16 Dec 2026) is one card per piece, each named by the
        # paper's own name: "2023 CL Q12 (Viktoria)", id ...-q12-viktoria. The reconcile reads the name as Q12 whole.
        if c.get('name'):
            address += '-' + re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', c['name'].lower()).encode('ascii', 'ignore').decode()).strip('-')
        cid = f'{SUBJECT}-{year}-cl-{address}'
        label_ref = '' if not parts else (f'({parts[0]})' if len(parts) == 1 else f'({parts[0]})–({parts[-1]})')
        if len(parts) > 2 and parts[-1] in ('i', 'v', 'x'):
            # A run of letters that ends on (i), (v) or (x) (2022 Q20's blog, (a) to (i)): the reconcile reads a lone
            # "(i)" after a letter as that letter's roman, so "(a)–(i)" would cover (a) alone. The last letter is cited
            # on its own with the question repeated, as other subjects cite "Q1(a), Q1(b) and Q1(c)".
            label_ref = f'({parts[0]})–({parts[-2]}) and Q{n}({parts[-1]})'
        if c.get('name'):
            label_ref += f" ({lifted(c['name'], 'paper', f'{cid} name')})"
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
        lines = [lifted(x, 'paper', cid) for x in c['question']]
        choices = [lifted(x, 'paper', f'{cid} choice') for x in c.get('choices', [])]
        question_text = '\n'.join(lines)
        stem = lifted(c['stem'], 'paper', f'{cid} stem') if c.get('stem') else None
        cpt = concept(question_text, address)
        part_choices = None
        if c.get('table'):
            # A true-or-false table (the desk, 16 Dec 2026, release 5): every statement gets the paper's column
            # heads as its buttons, rows named "1", "2", ... (partChoices, as Business Studies). The statements are
            # the match rows' own; the question's other lines (the instruction, "(paragraph 1)") go to the stem,
            # under any stem the card has. The concept stays the printed question's.
            heads = [lifted(x, 'paper', f'{cid} column head') for x in c['table']]
            statements = [flat(r['s']) for r in c['rows']]
            if [x for x in lines if x in statements] != statements:
                refusals.append(f'{cid}: the table\'s statements are not the question\'s lines, in order')
            stem = '\n'.join(([stem] if stem else []) + [x for x in lines if x not in statements])
            question_text = '\n'.join('\n'.join([s] + heads) for s in statements)
            part_choices = [{'part': str(i), 'options': heads} for i in range(1, len(statements) + 1)]
        elif c.get('partChoices'):
            # Lettered parts that keep their own buttons (2024 Q17(a): (i) True or False, (ii) written): each part
            # names its options, lifted from the paper; a written part has none.
            part_choices = [{'part': x['part'], 'options': [lifted(o, 'paper', f'{cid} part option') for o in x['options']]}
                            for x in c['partChoices']]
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
                if r['t'] in ('point', 'match'):
                    if r.get('either'):
                        # A true/false row the scheme ticks in both columns ("✓ or ✓", 2025 Q17(a)): either tick
                        # earns the marks. The scheme's own line, statement and both ticks, is lifted.
                        lifted(f"{r.get('schemeS') or r['s']} ✓ or ✓", 'scheme', f'{cid} either tick')
                        v = 'True or False'
                    else:
                        v = lifted(r['v'], 'scheme', f'{cid} row')
                    verbatim = head(r, cid) + v
                    if r['t'] == 'match':
                        # A matching row: the statement (or the picture's number) is the paper's, the answer the
                        # scheme's; build-deck traces the part after the dash.
                        if r.get('own'):
                            if not OWN_PLACE.fullmatch(r['s']):
                                refusals.append(f'{cid}: {r["s"]!r} is not the fixed wording for an unnumbered picture')
                            verbatim = r['s'] + SEP + v
                        else:
                            verbatim = lifted(r['s'], 'paper', f'{cid} statement') + SEP + v
                        if c.get('ticks'):
                            # A true/false table (2024 Q9(c)): the scheme prints each statement again with its tick
                            # under "Vrai" or "Faux", which only the page shows. The statement is lifted from the
                            # scheme too; the column, read from the scheme page, is the scheme's own heading.
                            # Where the scheme words the statement its own way (2025 Q17(a) "The app focuses on
                            # trips in East Germany exclusively." for the paper's "...only on trips in East
                            # Germany."), the scheme's words are given as schemeS and lifted from the scheme.
                            lifted(r.get('schemeS') or r['s'], 'scheme', f'{cid} ticked statement')
                        elif r.get('key'):
                            # A scheme that keys the paper's letters, not its words ("A. 4" for the paper's "A. Ich
                            # möchte diese Bücher kaufen.", 2024 Q13 and Q18): the row shows the paper's sentence;
                            # the letter the paper prints before it and the scheme's number are lifted together.
                            lifted(r['key'], 'paper', f'{cid} letter')
                            lifted(f"{r['key']} {r['v']}", 'scheme', f'{cid} keyed pair')
                        elif c.get('pairs'):
                            # A scheme that prints each pair on its own line (2025 Q9 "Laver la voiture 5"), not
                            # one key line: the phrase and its answer are lifted together, as printed. A phrase
                            # that wraps carries its number at the end of its first line (2024 Q11 "... sont
                            # restés 3" over "sauvages."), so the number may sit anywhere in the phrase.
                            phrase, number = squash(r['s']), squash(r['v'])
                            if not any(phrase[:i] + number + phrase[i:] in texts['scheme']
                                       for i in range(len(phrase), -1, -1)):
                                lifted(f"{r['s']} {r['v']}", 'scheme', f'{cid} pair')
                        else:
                            answers.append(v)
                    row = {'id': rid, 'kind': 'point', 'verbatim': verbatim, 'marks': r['m']}
                    if context(r, cid):
                        row['contextNote'] = context(r, cid)
                    rows.append(row)
                elif r['t'] == 'step':
                    # One answer the scheme marks on printed steps: 0, the partial mark its note names, the full mark.
                    steps = r['steps']
                    if steps[0] != 0 or steps[-1] != r['m'] or steps != sorted(set(steps)) or len(steps) < 3:
                        refusals.append(f'{cid}: steps {steps} are not 0 .. {r["m"]}')
                    if not r.get('schemeNote'):
                        refusals.append(f'{cid}: a step row needs the scheme\'s words for its partial mark')
                    rows.append({'id': rid, 'kind': 'criterion', 'verbatim': head(r, cid) + lifted(r['v'], 'scheme', f'{cid} row'),
                                 'marks': r['m'], 'permittedMarks': steps, 'contextNote': context(r, cid)})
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
                        # The group's name: the scheme's opening words ("Any two"), or the heading the answers stand
                        # under, as the paper prints it ("Ida:", "Table:"; the desk, 16 Dec 2026).
                        name = lifted(r['label'], r.get('labelFrom', 'scheme'), f'{cid} group label')
                    else:
                        name = 'The answers the scheme accepts in full'
                    if r.get('part'):
                        # On a card that joins (i) and (ii), the group is named by its part first: "(ii) Any one"
                        # (the desk, 16 Dec 2026).
                        name = f"{lifted(r['part'], 'paper', f'{cid} group part')} {name}"
                    row = {'id': rid, 'kind': 'anyN', 'verbatim': name, 'marks': None, 'group': group}
                    if context(r, cid):
                        row['contextNote'] = context(r, cid)
                    rows.append(row)
                elif r['t'] == 'parts':
                    # More marked lines than a card's six fixed rows (2026 Q15's seven blanks, 2 marks each): one
                    # criterion row under the scheme's own heading, each line a part on 0 or its marks, in the
                    # order the paper prints the blanks. The row's steps are every sum the parts can make.
                    # (Named title, not head: a local head would hide the head() helper from every later row.)
                    title = lifted(r['v'], 'scheme', f'{cid} criterion')
                    lines = [{'id': f'p{j}', 'verbatim': lifted(p['v'], 'scheme', f'{cid} part'), 'marks': p['m'],
                              'permittedMarks': [0, p['m']]} for j, p in enumerate(r['parts'], 1)]
                    sums = {0}
                    for p in lines:
                        sums |= {s + p['marks'] for s in sums}
                    row = {'id': rid, 'kind': 'criterion', 'verbatim': title, 'marks': sum(p['marks'] for p in lines),
                           'permittedMarks': sorted(sums), 'parts': lines}
                    if context(r, cid):
                        # The scheme's allowance under the lines (2023 Q12 "(Allow: at weekends = 4)").
                        row['contextNote'] = context(r, cid)
                    rows.append(row)
                else:
                    refusals.append(f'{cid}: unknown row kind {r["t"]}')
                    continue
                if r.get('route'):
                    rows[-1]['route'] = r['route']
                    if r.get('alone'):
                        rows[-1]['alone'] = True
            if answers or c.get('matching'):
                # The scheme prints a matching key as one line ("C A E B D" under "1 2 3 4 5"): the rows' answers,
                # in order, must be that line.
                key = c.get('matching') or ''
                lifted(key, 'scheme', f'{cid} matching key')
                if key.split() != answers:
                    refusals.append(f'{cid}: answers {answers} are not the scheme\'s key {key!r}')
            total = sum((sum(r['group'].get('perOptionSteps') or [r['group']['perOption']] * r['group']['claimMax'])
                         if r['kind'] == 'anyN' else r['marks']) for r in rows if r.get('route') in (None, 'a'))
            gates = ['paper-text-lift', 'scheme-text-lift', 'printed-tariff']
            if choices or part_choices or c.get('ticks'):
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
                        schemePages=sorted({c['schemePage'], c.get('expressionPage', c['schemePage'])}))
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
        named = [x for x in spec['cards'] if x['q'] == leaf['q'] and x.get('name') and (x['parts'] or [None]) == [leaf['label']]]
        if named and len(got) == len(named) > 1:
            continue
        if len(got) != 1:
            refusals.append(f"Q{leaf['q']}({leaf['label']}): on {len(got)} cards")
    for k, v in covered.items():
        refusals.append(f'{v}: carded ask {k} is not a census leaf')
    return cards, refusals, qtags, joins, waiting


def bands_of(spec_bands, top, cid, which, lifted, refusals):
    """Each band's descriptor, guidance and printed range lifted; together they cover 0 to the top once."""
    bands = []
    for b in spec_bands:
        # A guidance line the scheme's table breaks round a range ("... frequent minor" | "(13 - 16)" | "grammar
        # errors: ...", 2026 Q20) is given as its pieces, each lifted, joined with a space.
        pieces = [g for x in b.get('guidance', []) for g in (x if isinstance(x, list) else [x])]
        lifted([b['label'], b['range']] + pieces, 'scheme', f'{cid} {which} band')
        marks = printed_range(b['range'])
        if not marks:
            refusals.append(f'{cid}: {which} band range {b["range"]!r} not read')
            continue
        bands.append({'label': b['label'], 'marks': marks,
                      'guidance': [flat(' '.join(g) if isinstance(g, list) else g) for g in b.get('guidance', [])]})
    spans = sorted(m for b in bands for m in b['marks'])
    if spans != list(range(0, top + 1)):
        refusals.append(f'{cid}: {which} bands cover {spans}, not 0 to {top} once')
    return sorted(bands, key=lambda b: -b['marks'][0])


def question_figures(year, cards):
    """{key: (path, png, record)} for each listening card's picture: the paper cut at the sitting's boxes, one under the other."""
    spec, made, by_id = json.load(open(os.path.join(SITTINGS, f'{year}.json'))), {}, {}
    if not any(card.get('questionFigureKey') for card in cards):
        return made
    from PIL import Image
    by_id = {card['id']: c for card, c in zip(cards, spec['cards'])}
    for card in cards:
        key = card.get('questionFigureKey')
        if not key:
            continue
        s = spec['sources'][by_id[card['id']]['source']]
        shots = []
        for cut in [{'p': s['p'], 'box': s['box']}] + s.get('more', []):
            shot = P.open_pdf(P.paper_path(year))[cut['p'] - 1].get_pixmap(clip=fitz.Rect(*cut['box']), dpi=150)
            shots.append(Image.open(io.BytesIO(shot.tobytes('png'))).convert('RGB'))
        sheet = Image.new('RGB', (max(i.width for i in shots), sum(i.height for i in shots) + (12 if s.get('more') else 0)), 'white')
        top = 0
        for i in shots:
            sheet.paste(i, (0, top))
            top += i.height
        out = io.BytesIO()
        sheet.quantize(256, method=Image.Quantize.MEDIANCUT).save(out, 'png', optimize=True)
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
    # earlier year. The Irish-version (IV) entries and the file's order are kept, so the diff is this paper only.
    same = [i for i, t in enumerate(tags) if (t['year'], t['fileid']) == (year, entry['fileid'])]
    if same:
        tags[same[0]] = entry
    else:
        later = [i for i, t in enumerate(tags) if t['lang'] == 'ev' and t['year'] < year]
        tags.insert(later[0] if later else len(tags), entry)
    return tags


def update_filings(cards):
    if os.path.exists(FILINGS):
        fil = json.load(open(FILINGS))
    else:
        src = open(os.path.join(ROOT, 'curriculum.ts')).read()
        topics = sorted(set(re.findall(r'"id": "(jc-german-\d+-\d+)"', src)), key=lambda t: [int(x) for x in t.split('-')[2:]])
        fil = {'v': 1, 'subject': SUBJECT,
               'headingSource': 'curriculum.ts jc-german outline (Junior Cycle German: strands of the specification)',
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
    def place(c):
        # A listening grid's cards, one a person, stay in the order the paper prints the people (2026 Q4: Anna, Martin,
        # Julia), which Listening Studio follows; every other card sorts by its id.
        own = re.sub(r'(-q\d+)-.*$', r'\1', c['id']) if c.get('audioMaterial') and not re.search(r'Q\d+\([a-k]\)', c['questionRef']) else c['id']
        return -c['year'], [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', own)]
    deck = sorted(keep + cards, key=place)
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
