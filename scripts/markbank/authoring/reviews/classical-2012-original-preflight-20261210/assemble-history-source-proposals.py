#!/usr/bin/env python3
"""Assemble reviewable source-only proposals; never import into authored data.

In particular, do not rewrite a printed tariff heading to make it match the
shared allocation recognizer. Control eligibility is checked separately.
"""
import datetime
import hashlib
import json
import pathlib
import re

root = pathlib.Path(__file__).resolve().parent
read = lambda name: json.loads((root/name).read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
contract = read('higher-history-source-contracts.json')
regions = read('higher-history-source-regions-prepared.json')
review = read('higher-history-actual-crop-review.json')
supplement = read('higher-history-context-supplement.json')
filing = read('higher-history-filings-and25-source-categories.json')
assert review['all6SheetsActuallyViewed'] and supplement['actuallyViewed']
assert regions['sourceContractSha256'] == sha(root/'higher-history-source-contracts.json')
region_map = {x['sourceKey']: x for x in regions['tasks']}
filing_map = {x['sourceKey']: x for x in filing['filings']}
general = contract['generalScheme']['text']
general_note = general[general.index('In marking a candidate’s work,'):]
normalize = lambda text: re.sub(r'\s+', ' ', text).strip()
topics = {1: 'athens', 2: 'alexander', 3: 'republic', 4: 'historians'}


def coordinates(entry):
    r = entry['region']
    return {'p': r['p'], 'r': [r[k] for k in ['x0', 'y0', 'x1', 'y1']]}


def material(entries, scheme=False):
    output = {'kind': 'source-question',
              'label': 'ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION',
              'title': 'The original marking guidance for this question' if scheme else 'The printed question and necessary context',
              'pages': list(dict.fromkeys(entry['region']['p'] for entry in entries)),
              'regions': [coordinates(entry) for entry in entries], 'sourceFileid': 'LC008ALP000EV',
              'attribution': 'SEC Leaving Certificate Classical Studies 2012 Higher Level — © State Examinations Commission.',
              'presentationNote': 'The original marking guidance and general instruction for this question.' if scheme else 'The original printed material required for this question.'}
    if scheme:
        output['documentKind'] = 'scheme'
    return output


cards, filings = [], []
for source in contract['contracts']:
    key = source['sourceKey']
    match = re.fullmatch(r't(\d+)(iv|iii|ii|i)([a-c]?)', key)
    assert match
    topic, roman, letter = int(match[1]), match[2], match[3]
    total = source['totalMarks']
    question = (f'({letter}) ' if letter else '') + normalize(source['question']['text'])
    guide = source['scheme']['text']
    # Keep every original header and word; only remove its local (a)/(b)/(c)
    # address, already represented by the card reference and printed source.
    guide = re.sub(r'^\([a-c]\)\s*', '', guide)
    assert normalize(guide) in normalize(source['scheme']['text'])
    parts = source['publishedAllocations']
    if parts:
        row = {'id': 'response', 'kind': 'criterion', 'verbatim': guide, 'marks': total,
               'permittedMarks': list(range(total+1)), 'publishedAllocations': True,
               'parts': [{'id': f'allocation-{i+1}', 'verbatim': str(mark), 'marks': mark,
                          'permittedMarks': list(range(mark+1))} for i, mark in enumerate(parts)],
               'contextNote': normalize(general_note)}
        rows = [row]
    else:
        rows = [{'id': 'guidance', 'kind': 'point', 'verbatim': guide, 'marks': None},
                {'id': 'general-guidance', 'kind': 'point', 'verbatim': normalize(general_note), 'marks': None}]
    if source['labelAnomaly']:
        note = f"The scheme labels this answer ({source['schemePrintedQuestionLabel']}); the printed question is ({roman})."
        if parts:
            rows[0]['contextNote'] = note + '\n\n' + rows[0]['contextNote']
        else:
            rows[0]['contextNote'] = note
    own = region_map[key]
    paper = list(own['paper'])
    stems = [normalize(source['sharedStem']['text'])] if source['sharedStem'] else []
    if key in ['t2iiib', 't2iiic']:
        stems.append('the burning of Persepolis by Alexander as described by Plutarch.')
    if key == 't2iiic':
        stems.append('Arrian’s account')
    if key == supplement['sourceKey']:
        stems.append(supplement['context'])
        paper.insert(0, {'region': supplement['region']})
    card = {'id': f'clas-2012-hl-{key}', 'subjectId': 'classical-studies', 'level': 'higher', 'year': 2012,
            'section': f'Topic {topic}({roman})', 'topicId': filing_map[key]['canonicalTopicId'],
            'conceptId': f'2012-higher-{topics[topic]}-{key}',
            'questionRef': f'2012 HL Topic {topic}({roman})' + (f' Q({letter})' if letter else ''),
            'questionText': question, 'totalMarks': total, 'coversAsks': 1,
            'tariffModel': {'kind': 'fixed' if parts else 'questionTotal'}, 'rows': rows,
            'sourceMaterial': material(paper),
            'additionalSourceMaterials': [material(own['scheme']+regions['generalScheme'], scheme=True)]}
    if stems:
        card['stem'] = '\n\n'.join(stems)
    if not parts:
        card['answerPresentation'] = 'reference'
    cards.append(card)
    filings.append({'id': card['id'], 'headings': filing_map[key]['headings']})

assert len(cards) == len({c['id'] for c in cards}) == 29
assert sum(c.get('answerPresentation') == 'reference' for c in cards) == 3
for name, data in [('history-cards-source-proposal.json', cards), ('history-filings-source-proposal.json', filings)]:
    path = root/name
    assert not path.exists(), 'Preserve prior proposals'
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
receipt = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
           'status': 'SOURCE_ONLY_PROPOSALS_NOT_CONTROL_ELIGIBLE_OR_IMPORTED',
           'cards': 29, 'publishedAllocationCandidates': 26, 'referenceCandidates': 3,
           'inputs': {name: sha(root/name) for name in ['higher-history-source-contracts.json',
               'higher-history-source-regions-prepared.json', 'higher-history-actual-crop-review.json',
               'higher-history-context-supplement.json', 'higher-history-filings-and25-source-categories.json']},
           'outputs': {name: sha(root/name) for name in ['history-cards-source-proposal.json', 'history-filings-source-proposal.json']},
           'scriptSha256': sha(pathlib.Path(__file__)), 'productChanges': 0,
           'requiredNext': 'Check exact source headers against current shared control eligibility without rewriting them; independent source/crop/filing review and current UI/runtime acceptance remain open.'}
(root/'history-proposal-assembly.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
