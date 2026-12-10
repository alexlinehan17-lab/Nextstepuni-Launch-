#!/usr/bin/env python3
"""Prepare source-bound proposals only; no authored import or shared code edit."""
from pathlib import Path
import datetime
import hashlib
import json
import re

root = Path(__file__).resolve().parent
peer = root.parent.parent / 'serving-review'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
load = lambda name: json.loads((root / name).read_text())
norm = lambda value: re.sub(r'\s+', ' ', value).strip()
files = [
    'ordinary-history-source-contracts.json',
    'ordinary-art-philosophy-source-contracts-guardians-v2.json',
    'ordinary-history-source-regions-corrected.json',
    'ordinary-art-philosophy-source-regions-guardians-v2.json',
    'ordinary-history-filings-and25-source-categories.json',
    'ordinary-art-philosophy-filings-and25-source-categories.json',
    'ordinary-general-guidance.json',
]
data = [load(name) for name in files]
history_acceptance = peer / 'classical2012-ordinary-history31-independent-20261210/independent-source-review.json'
art_acceptance = peer / 'classical2012-ordinary-art-philosophy34-independent-20261210/independent-guardians-successor-acceptance.json'
assert sha(history_acceptance) == 'bfd5dfb88ea441de86533fb79f70e98294ff1010c465d157f4c1968531c97022'
assert sha(art_acceptance) == 'f6c51a6ced23b0690f2e8f5dcd4530d43b2144607cfc9acf551d25fe9b6450cb'
h, a = json.loads(history_acceptance.read_text()), json.loads(art_acceptance.read_text())
assert h['ownerContractsSha256'] == sha(root / files[0])
assert h['ownerRegionsSha256'] == sha(root / files[2])
assert h['ownerFilingsAndCategoriesSha256'] == sha(root / files[4])
assert h['ownerGeneralGuidanceSha256'] == sha(root / files[6])
assert a['contractsSha256'] == sha(root / files[1]) and a['regionsSha256'] == sha(root / files[3])

contracts = {c['sourceKey']: c for dataset in data[:2] for c in dataset['contracts']}
regions = {r['sourceKey']: r for dataset in data[2:4] for r in dataset['tasks']}
filing = {f['sourceKey']: f for dataset in data[4:6] for f in dataset['filings']}
selected = [c for c in contracts.values() if c['assessmentKind'] == 'published-whole-total']
assert len(selected) == 31
identifications = {'t8ia', 't8iia', 't8iiib', 't8iiic', 't8iva', 't10ia', 't10iia', 't10iib'}
assert len(identifications) == 8
context = {
    't2iic': 'Context: the Hydaspes river.',
    't3ivb': 'Context: Catullus’ love affair with Lesbia in the poems on your course.',
    't4ib': 'Context: Julia, Augustus’ only daughter.',
    't9iib': 'Context: Socrates’ rules for his Guardians about food, housing and private property.',
    't9iiib': 'Context: Plato’s Simile of the Cave.',
    't10ib': 'Context: the aqueduct shown in Photograph E on Paper X.',
    't10ic': 'Context: the aqueduct shown in Photograph E on Paper X.',
    't10iib': 'Context: the monument shown in Photograph F on Paper X.',
}
general = data[6]['generalScheme']['text']
note = general[general.index('Where a specified number of points are required,'):]
assert 'cumulative scale' in note
topics = {1: 'greek-history', 2: 'alexander', 3: 'roman-history', 4: 'roman-historians',
          8: 'greek-art', 9: 'philosophy', 10: 'roman-art'}

def material(entries, kind):
    source = {'kind': 'source-illustration' if kind == 'picture' else 'source-question',
              'label': {'picture': 'PAPER X', 'paper': 'PRINTED QUESTION', 'scheme': 'ORIGINAL MARKING GUIDANCE'}[kind],
              'title': {'picture': 'The required original photograph', 'paper': 'The printed question and necessary context', 'scheme': 'The original marking guidance for this question'}[kind],
              'pages': list(dict.fromkeys(e['region']['p'] for e in entries)),
              'regions': [{'p': e['region']['p'], 'r': [e['region'][k] for k in ['x0', 'y0', 'x1', 'y1']]} for e in entries],
              'sourceFileid': 'LC008GLP004EV' if kind == 'picture' else 'LC008GLP000EV',
              'attribution': 'SEC Leaving Certificate Classical Studies 2012 Ordinary Level — © State Examinations Commission.',
              'presentationNote': 'The original marking guidance and general instruction for this question.' if kind == 'scheme' else 'The original printed material required for this question.'}
    if kind == 'scheme':
        source['documentKind'] = 'scheme'
    if kind == 'picture':
        source['displayInline'] = True
        credits = list(dict.fromkeys(e.get('publishedCredit', '') for e in entries))
        if any(credits):
            source['attribution'] += ' ' + ' '.join(x for x in credits if x)
    return source

cards, filings, checks = [], [], []
for c in selected:
    key = c['sourceKey']
    m = re.fullmatch(r't(\d+)(iv|iii|ii|i)([a-d]?)', key)
    topic, roman, letter = int(m[1]), m[2], m[3]
    guide = re.sub(r'^\([a-d]\)\s*', '', c['scheme']['text'])
    fixed = key in identifications
    rows = ([{'id': 'answer', 'kind': 'point', 'verbatim': guide, 'marks': c['totalMarks'], 'contextNote': note}]
            if fixed else [{'id': 'guidance', 'kind': 'point', 'verbatim': guide, 'marks': None},
                           {'id': 'general-guidance', 'kind': 'point', 'verbatim': note, 'marks': None}])
    stems = [norm(c['sharedStem']['text'])] if c['sharedStem'] else []
    if c['additionalContext']:
        assert key in context
        for phrase in c['additionalContext']['required']:
            assert norm(phrase).rstrip('?.') in norm(context[key]), (key, phrase)
        stems.append(context[key])
    card = {'id': 'clas-2012-ol-' + key, 'subjectId': 'classical-studies', 'level': 'ordinary', 'year': 2012,
            'section': f'Topic {topic}({roman})', 'topicId': filing[key]['canonicalTopicId'],
            'conceptId': f'2012-ordinary-{topics[topic]}-{key}',
            'questionRef': f'2012 OL Topic {topic}({roman})' + (f' Q({letter})' if letter else ''),
            'questionText': (f'({letter}) ' if letter else '') + norm(c['question']['text']),
            'totalMarks': c['totalMarks'], 'coversAsks': 1,
            'tariffModel': {'kind': 'fixed' if fixed else 'questionTotal'}, 'rows': rows,
            'sourceMaterial': material(regions[key]['paper'], 'paper'), 'additionalSourceMaterials': []}
    if not fixed:
        card['answerPresentation'] = 'reference'
    if stems:
        card['stem'] = '\n\n'.join(stems)
    if regions[key].get('paperX'):
        card['additionalSourceMaterials'].append(material(regions[key]['paperX'], 'picture'))
    card['additionalSourceMaterials'].append(material(regions[key]['scheme'] + data[2 if topic < 8 else 3]['generalScheme'], 'scheme'))
    cards.append(card)
    filings.append({'id': card['id'], 'headings': filing[key]['headings']})
    checks.append({'id': card['id'], 'sourceKey': key,
                   'assessmentProposal': 'one whole identification with the published total' if fixed else 'whole guidance without invented child prices or descriptive bands',
                   'sourceRequirements': c['requirements'], 'sourceQuestionNormalizedExact': True,
                   'guidanceWordsAndParagraphsExactExceptLocalPartLabel': True,
                   'context': context.get(key), 'neutralContextRequiresIndependentComparison': key in context,
                   'allOriginalRegionInputsRetained': True, 'ordinaryCumulativeCreditRetained': True,
                   'headingReady': bool(filing[key]['headings']), 'modelAccepted': False, 'componentAccepted': False,
                   'actualUIAccepted': False, 'releaseAccepted': False})

assert len({c['id'] for c in cards}) == 31
assert sum(c.get('answerPresentation') == 'reference' for c in cards) == 23
assert [c['sourceKey'] for c in checks if not c['headingReady']] == ['t3iva', 't3ivb']
outputs = {'ordinary-history-art-whole31-cards-proposal.json': cards,
           'ordinary-history-art-whole31-filings-proposal.json': filings}
for name, value in outputs.items():
    p = root / name
    assert not p.exists(), 'Preserve earlier proposal versions'
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
receipt = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
           'status': 'SOURCE_BOUND_WHOLE_RESPONSE_PROPOSALS_PENDING_INDEPENDENT_AND_MODEL_REVIEW',
           'inputBindings': {name: sha(root / name) for name in files},
           'independentSourceReceipts': {str(p): sha(p) for p in [history_acceptance, art_acceptance]},
           'candidateCount': 31, 'wholeReferenceCandidates': 23, 'wholeIdentificationCandidates': 8,
           'filingReady': 29, 'headingHeld': ['clas-2012-ol-t3iva', 'clas-2012-ol-t3ivb'],
           'sourceChecks': checks, 'outputs': {name: sha(root / name) for name in outputs},
           'scriptSha256': sha(Path(__file__)), 'sharedCodeEdits': False, 'productImported': False,
           'limits': ['The eight identifications retain one whole published tariff; no invented child marks or half marks.',
                      'The other 23 retain full unpriced guidance and the paper total; reference callbacks must remain 0/0.',
                      'No generic 2012 allocation, finite-pool, conflict, exclusive-route or conditional-cap task is converted here.',
                      'Source-to-card comparison, named context readability, model/component/current UI and import/release acceptance are still required.']}
p = root / 'ordinary-history-art-whole31-proposal-assembly.json'
assert not p.exists()
p.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'cards': 31, 'filingReady': 29, 'sha256': sha(p), 'outputs': receipt['outputs']}))
