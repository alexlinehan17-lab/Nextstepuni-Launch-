#!/usr/bin/env python3
"""Append 23 original-source-checked Ordinary tasks; preserve every prior card."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
import fitz
from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = '8aa7b2f8198a142f892bb98acb7ca3fc4d23e501'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-2024-ordinary-guidance-20261202'
SOURCE = REVIEW.parent / 'classical-studies-20261130/2024-ol'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'
FIGURES = 'components/MarkBank/figures-classical-studies.json'
EXCLUSIONS = 'scripts/markbank/authoring/exclusions/classical-studies.json'

def old(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)

def norm(text):
    return ' '.join(text.split())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build(write_assets=False):
    sources = json.loads((SOURCE / 'sources.json').read_text())
    for source in sources:
        assert sha(ROOT / source['path']) == source['sha256']
    full = json.loads((REVIEW / 'full-pages.json').read_text())
    regions = json.loads((REVIEW / 'regions.json').read_text())
    assert len(full) == 24 and len(regions) == 64
    for item in full + regions:
        assert item['visuallyChecked'] is True
        assert sha(ROOT / item['sourcePath']) == item['sourceSha256']
        assert sha(ROOT / item['reviewPath']) == item['imageSha256']
    rs = {r['key']: r for r in regions}
    docs = {s['role']: fitz.open(ROOT / s['path']) for s in sources}

    def raw(key):
        r = rs[key]; page = docs[r['role']][r['pdfPage'] - 1]
        a, b, c, d = r['region']
        return page.get_text(clip=fitz.Rect(a * page.rect.width, b * page.rect.height,
                                           c * page.rect.width, d * page.rect.height)).strip()

    def text(key):
        return norm(raw(key))

    def own(key):
        return re.sub(r'^\([a-ziv]+\)\s*', '', text(key))

    def blocks(value):
        value = re.sub(r'•\s*\n\s*', '• ', value)
        value = re.sub(r'(?m)^\s*(?=•|(?:\d+(?:-\d+)?(?: marks?)?:?))', '\n\n', value)
        value = re.sub(r'(?m)^o\s*\n', '', value)
        return '\n\n'.join(norm(p) for p in re.split(r'\n\s*\n', value) if norm(p))

    assert 'Zero marks awarded' in docs['scheme'][2].get_text()
    # This annotation legend supports recording zero credit; it is not task
    # guidance or a statement of the student's current score.
    figures = json.loads(old(FIGURES))
    asset_keys = ['images-a-b', 'image-c', 'image-d', 'images-e-f', 'image-g',
                  'q1a-question-grid', 'q9d-question-grid'] + [f'q7c-{n}-question' for n in ['i', 'ii', 'iii', 'iv', 'v']]
    alt = {'images-a-b': 'Images A and B: the original Olympian god and goddess.',
           'image-c': 'Image C: the complete Greek temple reconstruction.',
           'image-d': 'Image D: the complete vase painting of a Chorus.',
           'images-e-f': 'Images E and F: the complete Theatre of Dionysus reconstruction and Everyman Theatre photograph.',
           'image-g': 'Image G: all three panels showing Odysseus and Calypso.',
           'q1a-question-grid': 'The original introduction, question and table, with Mercury already supplied and five blank cells.',
           'q9d-question-grid': 'The original question, three text types and all three definitions with blank answer cells.'}
    for key in asset_keys:
        r = rs[key]; src = f'/exam-figures/classical-studies/2024/ordinary/guidance-{key}.png'
        dest = ROOT / ('public' + src)
        if write_assets:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes((ROOT / r['reviewPath']).read_bytes())
        assert sha(dest) == r['imageSha256']
        r.update(src=src, alt=alt.get(key, f'The original {key.split("-question")[0]} task and its three unselected answer boxes.'),
                 attribution='SEC Leaving Certificate Classical Studies 2024 Ordinary Level' + (', Paper X' if r['role'] == 'illustrations' else '') + ' — © State Examinations Commission.')
        figures['classical-studies-2024-ol-' + key] = {k: r[k] for k in ['src', 'alt', 'attribution']}
        figures['classical-studies-2024-ol-' + key]['md5'] = hashlib.md5(dest.read_bytes()).hexdigest()

    def scalar(key, marks, allowed):
        entry = own(key)
        # Entire own published entry remains visible, including the range and its qualification.
        return [{'id': 'response', 'kind': 'criterion', 'verbatim': entry,
                 'marks': marks, 'permittedMarks': allowed}]

    def components(key, parts):
        maximum = sum(p['marks'] for p in parts)
        allowed = {0}
        for p in parts:
            allowed = {a + b for a in allowed for b in p['permittedMarks']}
        row = {'id': 'response', 'kind': 'criterion', 'verbatim': own(key), 'marks': maximum,
               'permittedMarks': sorted(allowed), 'parts': parts}
        if key in ['q1a-scheme', 'q8a-scheme', 'q9d-scheme']:
            row.update(verbatim='The scheme prints no answer for this part.', unprinted=True,
                       contextNote='The scheme reads: “' + own(key) + '”')
        return [row]

    def slot(id, label, maximum, allowed=None):
        return {'id': id, 'verbatim': label, 'marks': maximum,
                'permittedMarks': allowed if allowed is not None else [0, maximum]}

    def essay_rows(development, quality):
        prefix = 'q11b' if development == 20 else 'essay'
        dev = raw(prefix + '-development').split(f'Development of Material ({development} marks)', 1)[1]
        qual = raw(prefix + '-quality').split(f'Overall Quality ({quality} marks)', 1)[1]
        rows = [
            {'id': 'development', 'kind': 'criterion', 'verbatim': 'Development of material required to fully answer the question',
             'marks': development, 'permittedMarks': list(range(development + 1)), 'contextNote': blocks(dev)},
            {'id': 'quality', 'kind': 'criterion', 'verbatim': 'Overall quality of the answer',
             'marks': quality, 'permittedMarks': list(range(quality + 1)), 'contextNote': blocks(qual)}]
        if development == 20:
            assert '10 marks for each unit of development' in norm(dev)
            assert '8-10 marks for a developed point' in norm(dev)
            rows[0]['parts'] = [slot(f'unit-{n}', f'Unit of development {n}', 10, list(range(11))) for n in [1, 2]]
        else:
            assert 'Indicative structure of units: (15 + 15), (10+10+10), (8+8+7+7)' in norm(dev)
        return rows

    # Read each descriptor's right-hand cell so band labels cannot interrupt a sentence.
    p = docs['scheme'][11]; bands = []
    for limits, label, top, bottom in [('41-50', 'Very Good/Full', .148, .237), ('31-40', 'Good/Partial', .237, .324),
                                      ('21-30', 'Basic', .324, .413), ('1-20', 'Very Basic', .413, .518)]:
        descriptor = norm(p.get_text(clip=fitz.Rect(.18 * p.rect.width, top * p.rect.height, .96 * p.rect.width, bottom * p.rect.height)))
        assert descriptor.startswith('Demonstrates ') and descriptor.count('.') == 4, (limits, descriptor)
        bands.append({'marks': limits, 'label': label, 'descriptor': descriptor})
    overall = 'Guidance for the combined total: 50 marks across development and quality.\n\nDescriptors for overall marks awarded to Questions 12-16\n\n'
    overall += '\n\n'.join(f"{b['marks']} marks: {b['label']}\n{b['descriptor']}" for b in bands)

    cards, records = [], []
    filings = json.loads(old(FILINGS))

    def add(key, address, question, marks, topic, headings, rows, readerkeys, stem=None, figure=None, printed=False, note=''):
        bound = [rs[k] for k in readerkeys]
        roles = {r['role'] for r in bound}; assert len(roles) == 1
        illustration = roles == {'illustrations'}
        label = {'images-a-b': 'Images A and B', 'image-c': 'Image C', 'image-d': 'Image D',
                 'images-e-f': 'Images E and F', 'image-g': 'Image G'}.get(readerkeys[0], 'Images Y and Z' if key == 'q11a' else 'PRINTED QUESTION')
        card = {'id': 'clas-2024-ol-' + key, 'subjectId': 'classical-studies', 'level': 'ordinary', 'year': 2024,
                'section': 'B' if int(re.search(r'q(\d+)', key)[1]) >= 11 else 'A',
                'topicId': 'classical-studies-' + topic, 'conceptId': concept_for(question),
                'questionRef': '2024 OL ' + address, 'questionText': question, 'tariffModel': {'kind': 'fixed'},
                'totalMarks': marks, 'coversAsks': 1, 'rows': rows}
        if stem: card['stem'] = stem
        if figure: card.update(questionFigureKey='classical-studies-2024-ol-' + figure, questionFigureIncludesPrompt=printed)
        card['sourceMaterial'] = {'kind': 'source-illustration' if illustration or key == 'q11a' else 'source-question',
            'label': label, 'title': label.title() if label == 'PRINTED QUESTION' else label,
            'pages': sorted({r['pdfPage'] for r in bound}),
            'regions': [{'p': r['pdfPage'], 'r': r['region']} for r in bound],
            'sourceFileid': 'LC008GLP0004BV' if illustration else 'LC008GLP000EV',
            'attribution': 'SEC Leaving Certificate Classical Studies 2024 Ordinary Level' + (', Paper X' if illustration else '') + ' — © State Examinations Commission.',
            'presentationNote': 'The original printed source required for this question.'}
        cards.append(card)
        heading_ids = ['classical-studies-ordinary-' + h for h in headings]
        filings['asks'][card['id']] = [heading_ids, 'x']
        records.append({'id': card['id'], 'questionText': question, 'completeStem': stem, 'headings': heading_ids,
            'assessmentRows': rows, 'readerRegionKeys': readerkeys,
            'section11': 'Own question and required context only. No adjacent task, response instruction or unrelated scheme entry.',
            'selectionAnalysis': note,
            'zeroEvidence': '2024 scheme PDF3: Zero — Zero marks awarded. No rule borrowed from another year.'})

    five = [slot('a-greek', 'Image A — Greek Name', 2), slot('a-symbol', 'Image A — Symbol', 2),
            slot('b-greek', 'Image B — Greek Name', 2), slot('b-roman', 'Image B — Roman Name', 2), slot('b-symbol', 'Image B — Symbol', 2)]
    q1a = text('q1a-question-grid').split('(a)', 1)[1].split(' Image Greek Name', 1)[0].strip()
    assert q1a == 'Complete the table below based on Image A and Image B.'
    add('q1a', 'Q1(a)', q1a, 10, '3-0', ['mythology'], components('q1a-scheme', five), ['images-a-b'], text('q1-intro'), 'q1a-question-grid', True,
        'Five blank cells at2marks each. Mercury is supplied in the original grid and earns no marks. No accepted names invented; complete A/B source retained.')
    add('q1b', 'Q1(b)', own('q1b-question'), 10, '3-0', ['mythology'], scalar('q1b-scheme', 10, list(range(11))), ['images-a-b'], text('q1-intro'), 'images-a-b',
        note='One whole10mark image preference; retain both choices, no split or model preference.')
    feature_parts = [p for n in [1, 2] for p in [slot(f'feature-{n}', f'Name of Feature {n}', 1), slot(f'description-{n}', f'Description {n}', 4, list(range(5)))]]
    add('q2a', 'Q2(a)', own('q2a-question'), 10, '3-1', ['temples'], components('q2a-scheme', feature_parts), ['q2a-reader'], text('q2-intro'), 'image-c',
        note='Any two features; each name1 + description0..4, independently scored. Original optional diagram instruction and full own answer layout retained. Image C enlarges separately; no Image D.')
    add('q3a', 'Q3(a)', own('q3a-question'), 4, '1-0', ['greek-drama'], scalar('q3a-scheme', 4, list(range(5))), ['image-d'], text('q3-intro'), 'image-d', note='One whole4mark observation, full own image; source typo “is vase painting” retained.')
    add('q4a', 'Q4(a)', own('q4a-question'), 6, '1-1', ['greek-drama'], components('q4a-scheme', [slot(f'point-{n}', f'Similarity {n}', 2) for n in [1, 2, 3]]), ['images-e-f'], text('q4-intro'), 'images-e-f', note='Three open similarities,2each; both complete theatre images. No named model answer or combination expansion.')
    add('q5a', 'Q5(a)', own('q5a-question'), 10, '0-3', ['world-of-heroes'], scalar('q5a-scheme', 10, list(range(11))), ['image-g'], text('q5-intro'), 'image-g', note='One whole opinion with reasons; allthree original image panels retained.')
    add('q5b', 'Q5(b)', own('q5b-question'), 5, '0-3', ['world-of-heroes'], scalar('q5b-scheme', 5, [0, 2, 5]), ['q5b-question'], note='Independent textual explanation, published whole0/2/5. No adjacent image-opinion ask imported.')
    options = [('i', 'Where does Dido live?', ['Carthage', 'Rome', 'Troy']), ('ii', 'Who is Dido?', ['the queen’s maid', 'mother of the queen', 'the queen']),
               ('iii', 'Which goddess supports Dido?', ['Diana', 'Juno', 'Venus']), ('iv', 'Who is Dido’s sister?', ['Lavinia', 'Anna', 'Creusa']),
               ('v', 'How does Dido die?', ['childbirth', 'drowning', 'suicide'])]
    assert own('q7c-scheme') == '10 marks, 2 marks each.'
    for n, question, choices in options:
        key = f'q7c-{n}'; assert own(key + '-question') == question + ' ' + ' '.join(choices)
        prompt = question + ' ' + ' '.join('☐ ' + c for c in choices)
        add(key, f'Q7(c)({n})', prompt, 2, '0-4', ['world-of-heroes'], [{'id': 'response', 'kind': 'criterion', 'verbatim': 'The scheme prints no answer for this part.', 'unprinted': True, 'marks': 2, 'permittedMarks': [0, 2], 'contextNote': 'The scheme reads: “10 marks, 2 marks each.”'}], [key + '-question'], figure=key + '-question', printed=True,
            note='One separately priced2mark multiple-choice question, complete own three unselected options. The parent instruction about five questions and four neighbouring asks are omitted. Scheme publishes no answer key; no model option invented.')
    horace = '\n'.join(line.strip() for line in raw('q8-passage').splitlines() if line.strip())
    add('q8a', 'Q8(a)', own('q8a-question'), 6, '3-3', ['philosophy'], components('q8a-scheme', [slot(f'advice-{n}', f'Piece of advice {n}', 2) for n in [1, 2, 3]]), ['q8-passage', 'q8a-question'], horace, note='Three pieces of advice,2each, with allthree original poem lines; no inferred model quotations.')
    plutarch = raw('q9-passage').split('For it is not Histories', 1)
    stem9 = norm(plutarch[0]) + '\n\nFor it is not Histories ' + norm(plutarch[1])
    add('q9a', 'Q9(a)', own('q9a-question'), 8, '2-4', ['power-and-identity'], scalar('q9a-scheme', 8, list(range(9))), ['q9-passage', 'q9a-question'], stem9, note='Whole8mark explanation with complete Plutarch paragraph, no adjacent account task.')
    add('q9b', 'Q9(b)', own('q9b-question'), 15, '2-2', ['power-and-identity'], scalar('q9b-scheme', 15, list(range(16))), ['q9b-question'], note='One non-military event account, either leader, whole15marks; no prior unrelated interpretation task.')
    add('q9c', 'Q9(c)', own('q9c-question'), 4, '2-2', ['power-and-identity'], scalar('q9c-scheme', 4, [0, 4]), ['q9c-question'], 'Event from part (b): a non-military event in the life of Julius Caesar or Alexander the Great.', note='Own4mark learning point, neutral prior-event context only; the separately marked account-writing instruction is not imported.')
    q9d = own('q9d-question-grid')
    add('q9d', 'Q9(d)', q9d, 3, '2-4', ['power-and-identity'], components('q9d-scheme', [slot(f'definition-{n}', f'Definition {n}', 1) for n in [1, 2, 3]]), ['q9d-question-grid'], figure='q9d-question-grid', printed=True, note='Original full matching grid, three independently priced1mark cells. No answer mappings invented; no Plutarch or earlier asks needed.')
    q11a = own('q11a-choice') + '\n\n(i) ' + own('q11a-i-question') + '\n\nOR\n\n(ii) ' + own('q11a-ii-question')
    add('q11a', 'Q11(a)', q11a, 20, '1-3', ['roman-spectacle'], components('q11a-scheme', [slot(f'element-{n}', f'Architectural element {n}', 5) for n in range(1, 5)]), ['q11a-y-reader', 'q11a-z-reader'], note='One choose-one pool, same topic/grid: allY/Z alternatives retained in the two-page source reader, four5mark slots and all indicative terms. No one-card-per-image expansion or additional invented term.')
    q11b = own('q11b-question').replace('questions. (i)', 'questions.\n\n(i)')
    q11b = re.sub(r'\s+OR\s+', '\n\nOR\n\n', q11b)
    add('q11b', 'Q11(b)', q11b, 30, '1-3', ['roman-spectacle'], essay_rows(20, 10), ['q11b-question'], note='One choose-one pool with allthree Roman spectacle prompts, shared20+10grid. Two10mark development units each permit0..10 under2024bands; no2025fixed awards borrowed.')
    specs = {12: ('2-1', ['power-and-identity']), 14: ('1-2', ['greek-drama']), 15: ('3-3', ['philosophy']),
             16: ('3-0', ['funerary-practices', 'greek-drama', 'mythology', 'philosophy', 'power-and-identity', 'roman-spectacle', 'temples', 'world-of-heroes'])}
    for q, (topic, headings) in specs.items():
        rows = essay_rows(30, 20); rows[1]['contextNote'] += '\n\n' + overall
        add(f'q{q}', f'Q{q}', own(f'q{q}-question'), 50, topic, headings, rows, [f'q{q}-question'], note='One own50mark alternative. Open works/events/themes/myths are not combination cards. Flexible30development +20quality with complete four-band whole50guide. Q13 conditions are not imported into unsubdivided tasks.')
    myth = cards[-1]
    assert myth['questionText'].endswith('any Strand(s) on your course.')
    myth['additionalTopicIds'] = ['classical-studies-' + t for t in ['0-2', '1-2', '1-3', '2-0', '3-1', '3-2', '3-3']]
    records[-1]['additionalTopicIds'] = myth['additionalTopicIds']
    records[-1]['selectionAnalysis'] += ' The printed any-Strand scope is retained across existing canonical course headings, without extra cards.'
    assert len(cards) == 23 and sum(c['totalMarks'] for c in cards) == 351
    removed = {c['questionRef'] for c in cards if c['id'] not in ['clas-2024-ol-q11a', 'clas-2024-ol-q11b']}
    removed.update('2024 OL Q11' + part for part in ['(a)(i)', '(a)(ii)', '(b)(i)', '(b)(ii)', '(b)(iii)'])
    excluded = json.loads(old(EXCLUSIONS)); after = [e for e in excluded if e['ref'] not in removed]
    assert len(excluded) - len(after) == 26
    return cards, figures, filings, after, regions, {'base': BASE, 'sources': sources, 'cards': records, 'overallBands': bands,
        'removedExclusions': sorted(removed), 'preservedPendingContracts': ['2024 OL Q10(b)', '2024 OL Q13(a)', '2024 OL Q13(b)'],
        'sourceReadiness': '24 original pages and64 own regions actually inspected; original hashes checked before every build.',
        'scope': 'Only23 new tasks; all602 previous full objects/identities/filings preserved. Existing corrections are separately owned.',
        'q16WordingCheck': 'Original crop re-inspected: on your course, matching PDF text. The earlier uncommitted summary reading of of was incorrect.'}

def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--write', action='store_true'); args = parser.parse_args()
    cards, figures, filings, excluded, regions, record = build(args.write)
    original = old(MANIFEST); before = json.loads(original)
    assert len(before) == 602 and not ({c['id'] for c in before} & {c['id'] for c in cards})
    outputs = [(MANIFEST, before + cards), (FIGURES, figures), (FILINGS, filings), (EXCLUSIONS, excluded)]
    if args.write:
        for path, after in outputs:
            accepted = [json.loads(old(path)), after]
            if path == MANIFEST and (REVIEW / 'cards.json').exists():
                accepted.append(before + json.loads((REVIEW / 'cards.json').read_text()))
            assert json.loads((ROOT / path).read_text()) in accepted, path
        suffix = json.dumps(cards, ensure_ascii=False, indent=2)[1:-1].strip('\n')
        (ROOT / MANIFEST).write_text(original.rstrip()[:-1].rstrip() + ',\n' + suffix + '\n]\n')
        for path, after in outputs[1:]:
            (ROOT / path).write_text(json.dumps(after, ensure_ascii=False, indent=None if path == FILINGS else (1 if path == EXCLUSIONS else 2), separators=(',', ':') if path == FILINGS else None) + '\n')
        for name, value in [('cards.json', cards), ('source-records.json', record), ('regions.json', regions)]:
            (REVIEW / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    for path, after in outputs:
        assert json.loads((ROOT / path).read_text()) == after, path
    print('23 new2024Ordinary tasks/351marks; all602 prior authored objects and filing joins preserved.')

if __name__ == '__main__':
    main()
