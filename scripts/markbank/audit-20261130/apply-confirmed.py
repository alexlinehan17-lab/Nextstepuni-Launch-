#!/usr/bin/env python3
"""Apply the source-verified 30 November repairs to authored data, preserving IDs.

The dated review package supplies already-inspected PDF regions, never invented
question prose. Run from the repository root, then use build-deck.mjs normally.
"""
import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
assets = json.loads((Path(__file__).parent / 'source-regions.json').read_text())
# Every reviewed source must still match before any authored data is changed.
for case in json.loads((Path(__file__).parent / 'source-evidence.json').read_text()):
    for source in case['sources']:
        if hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() != source['sha256']:
            raise ValueError(f"{case['cardId']}: source changed; repeat its review")

decks = {}
changes = []

def deck(subject):
    if subject not in decks:
        path = ROOT / f'scripts/markbank/authored/{subject}.json'
        decks[subject] = (path, json.loads(path.read_text()))
    return decks[subject][1]

def card(subject, cid):
    return next(c for c in deck(subject) if c['id'] == cid)

# Re-running against a later branch must not overwrite a newer source review.
for cid, check in json.loads((Path(__file__).parent / 'authored-input-hashes.json').read_text()).items():
    current = card(check['subject'], cid)
    digest = hashlib.sha256(json.dumps(current, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    if digest not in (check['before'], check['after']):
        raise ValueError(f'{cid}: authored content changed; reconcile it before applying this dated audit')

for case in assets:
    if case['subject'] in ['accounting', 'maths']:
        continue  # Accounting importer repaired separately; Maths uses existing reviewed pages.
    c = card(case['subject'], case['id'])
    regions = []
    source = ROOT / case['question'][0]['source']
    for asset in case['question']:
        assert ROOT / asset['source'] == source
        assert hashlib.sha256(Path(source).read_bytes()).hexdigest() == asset['source_sha256']
        with fitz.open(source) as pdf:
            page = pdf[asset['pdf_page'] - 1]
            x0, y0, x1, y1 = asset['rect']
            regions.append({'p': asset['pdf_page'], 'r': [x0/page.rect.width, y0/page.rect.height, x1/page.rect.width, y1/page.rect.height]})
    c['sourceMaterial'] = {
        'kind': 'source-question', 'displayInline': True,
        'label': c['questionRef'], 'title': 'Question and required context',
        'pages': list(dict.fromkeys(r['p'] for r in regions)), 'regions': regions,
        'sourceFileid': Path(source).name,
        'attribution': '© State Examinations Commission',
        'presentationNote': 'Original examination wording and required context. Enlarge to inspect the print.',
    }
    if case['id'] == 'chem-2023-hl-q2-b-iii':
        c['practiceFocus'] = 'Q2(b)(iii) only — 6 marks. Parts (i) and (ii) provide the context.'
    changes.append({'cardId': c['id'], 'change': 'original question and complete required context inline', 'sources': case['question']})

c = card('agricultural-science', 'agsci-2026-hl-q16av')
for variant in c['answerVariants']:
    if len(variant['rows']) == 2:
        continue
    old = variant['rows'][0]
    position, *reasons = old['group']['options']
    variant['rows'] = [
        {'id': 'r-1', 'kind': 'point', 'verbatim': position, 'marks': 3},
        {'id': 'reason', 'kind': 'anyN', 'verbatim': ' / '.join(reasons), 'marks': 3,
         'contextNote': old['contextNote'], 'group': {'claimMax': 1, 'perOption': 3, 'options': reasons}},
    ]
c['rows'] = c['answerVariants'][0]['rows']

c = card('agricultural-science', 'agsci-2021-hl-q8b')
for row in c['rows']:
    row['route'] = 'working'
c['rows'] = [row for row in c['rows'] if row['id'] != 'final-answer']
c['rows'].append({'id': 'final-answer', 'kind': 'point', 'verbatim': '€1523.05', 'marks': 4,
                  'route': 'final-answer', 'contextNote': '(If candidate just gives €1523.05 then award full marks (4m))'})

c = card('dcg', 'dcg-2018-ol-a4a')
c['totalMarks'] = 15
c['tariffModel'] = {'kind': 'fixed', 'notation': '(15)'}
c['rows'] = [row for row in c['rows'] if row['verbatim'] != 'Presentation']
c['rows'][0]['contextNote'] = 'The 2 presentation marks belong to the complete Q4, not to this standalone 15-mark part (a).'

for c in deck('biology'):
    pool = next((value for prefix, value in {
        'bio-2017-hl-q12-b-': ('Q12(b)(i) and (ii)', 27, '3(4) + 3(3) + 3(2)'),
        'bio-2020-ol-q5-': ('Q5', 20, '7+7+2+4(1)'),
        'bio-2021-hl-q3-': ('Q3', 20, '6(3) + 2'),
    }.items() if c['id'].startswith(prefix)), None)
    if not pool:
        continue
    label, total, notation = pool
    c['unpricedSection'] = {'label': label, 'totalMarks': total, 'allocationSource': 'scheme'}
    c['totalMarks'] = 0
    c['tariffModel'] = {'kind': 'questionTotal'}
    c['practiceFocus'] = c['questionRef'].split(' ', 2)[-1] + ' only. The published allocation is shared across ' + label + '.'
    for row in c['rows']:
        row['kind'] = 'point'
        row['marks'] = None
    pool_note = f'Published allocation for {label}: {notation}.'
    if pool_note not in c['rows'][0].get('contextNote', ''):
        c['rows'][0]['contextNote'] = (c['rows'][0].get('contextNote', '') + ' ' + pool_note).strip()
    changes.append({'cardId': c['id'], 'change': 'remove invented standalone share of published pool', 'pool': c['unpricedSection'], 'notation': notation})

c = card('lithuanian', 'lt-2024-hl-a-1-c')
options = ['Pilotas', 'Gestų kalbos mokytojas', 'Jogos mokytoja', 'Mechanikas']
c['tariffModel'] = {'kind': 'questionTotal'}
c['rows'] = [{'id': 'r-1', 'kind': 'point', 'marks': None, 'verbatim': 'Any two of: ' + ' / '.join(options),
              'contextNote': '4 marks for the complete response. Answers given in the wrong language e.g. answers in Irish/English when Lithuanian is required or answers in Lithuanian when Irish/English is required – award 50% of the marks. Excess material -1 mark.'}]

changes.extend([
    {'cardId': 'agsci-2021-hl-q8b', 'change': 'published final-answer-only route earns four marks; routes do not add'},
    {'cardId': 'agsci-2026-hl-q16av', 'change': 'position and one matching reason earn three marks each; two reasons alone cannot earn six'},
    {'cardId': 'dcg-2018-ol-a4a', 'change': 'standalone part is fifteen marks; whole-question presentation allocation stays outside'},
    {'cardId': 'lt-2024-hl-a-1-c', 'change': 'retain whole four-mark total and source deductions; remove invented two marks per profession'},
])

for subject, (path, cards) in decks.items():
    path.write_text(json.dumps(cards, ensure_ascii=False, indent=1) + '\n')
(ROOT / 'scripts/markbank/audit-20261130/confirmed-changes.json').write_text(json.dumps(changes, ensure_ascii=False, indent=2) + '\n')
print('Updated authored decks:', ', '.join(decks))
