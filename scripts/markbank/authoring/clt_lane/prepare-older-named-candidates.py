"""Prepare six older named allocations for source-owner acceptance; write no authored cards."""
import copy
import json
from pathlib import Path

lane = Path(__file__).parent
preview = lane / 'remaining-reviewed-preview'
specs = {
    'clas-2013-hl-t5i': [('funny', 30), ('serious', 20)],
    'clas-2010-hl-t2ii': [
        ('Preparations by Alexander and Darius for the battle', 15),
        ('The course of the battle', 25),
        ('The consequences of Alexander’s victory for his campaign to conquer the Persian Empire', 10),
    ],
    'clas-2010-hl-t8ivb': [('description', 15), ('why unusual', 10)],
    'clas-2010-ol-t3iv': [('As a lover', 25), ('as a friend', 15), ('as a brother', 10)],
    'clas-2010-ol-t10iid': [('variety', 15), ('depth', 10)],
}
originals = {}
for tag in ['2013-hl', '2012-hl', '2010-hl', '2010-ol']:
    originals.update({c['id']: c for c in json.loads((preview / f'{tag}-cards.json').read_text())})
cards = []
decisions = []
for cid, allocations in specs.items():
    card = copy.deepcopy(originals[cid])
    assert card.get('answerPresentation') == 'reference'
    requirements = [r['verbatim'] for r in card.pop('rows')]
    source = '\n\n'.join(requirements)
    assert all(label.lower() in (source + ' ' + card['questionText']).lower() for label, _ in allocations)
    assert sum(marks for _, marks in allocations) == card['totalMarks']
    card.pop('tariffModel')
    card.pop('answerPresentation')
    card['kind'] = 'rubric'
    card['rubric'] = {
        'system': 'language-writing', 'taskRequirements': requirements,
        'criteria': [
            {'id': f'component-{i}', 'label': label, 'maxMarks': marks,
             'permittedMarks': list(range(marks + 1)), 'guidance': []}
            for i, (label, marks) in enumerate(allocations, 1)
        ],
        'markingGuideNote': 'Assess each named part against the complete original guidance. Indicative examples have no separate prices.',
    }
    notes = []
    if cid == 'clas-2013-hl-t5i':
        assert 'Two points on each' in source
        notes.append('Two points on each retained; no unprinted equal suballocation invented.')
    if cid == 'clas-2010-hl-t8ivb':
        assert 'answers will be marked inclusively' in source
        notes.append('The printed overlap/inclusive instruction remains in full; no exclusive-answer requirement.')
    card['notes'] += ' Prepared named contract; shared source acceptance and actual app review pending.'
    cards.append(card)
    decisions.append({'id': cid, 'allocations': allocations, 'notes': notes})

cid = 'clas-2012-hl-t5ia'
card = copy.deepcopy(originals[cid])
requirements = [r['verbatim'] for r in card.pop('rows')]
source = '\n\n'.join(requirements)
facts = [
    ('danger', 'The whole premise of the play is that Athens is in terrible danger.', 5),
    ('politicians', 'The city’s politicians and leaders have failed to find a solution', 5),
]
assert '5: immediate danger; 5: politicians; 15: (impression) poet’s influence.' in source
assert all(text in source for _, text, _ in facts)
card.pop('tariffModel')
card.pop('answerPresentation')
card['kind'] = 'rubric'
card['rubric'] = {
    'system': 'language-points', 'count': 1, 'taskRequirements': requirements,
    'groups': [{'id': 'response', 'label': 'Complete response',
                'rows': [{'id': key, 'text': text, 'marks': marks} for key, text, marks in facts],
                'criteria': [{'id': 'poet-influence', 'label': 'poet’s influence', 'maxMarks': 15,
                              'permittedMarks': list(range(16)), 'guidance': []}]}],
    'markingGuideNote': 'Claim the two answers priced at five marks, then assess the poet’s influence against the original guidance.',
}
card['notes'] += ' Prepared mixed contract: two exact factual answers at five marks and the printed impression criterion at fifteen. Shared source acceptance and app review pending.'
cards.append(card)
decisions.append({'id': cid, 'facts': facts, 'impression': 15})
(preview / 'older-named-candidates.json').write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
(preview / 'older-named-source-decisions.json').write_text(json.dumps({
    'cases': decisions, 'sourceGateAccepted': False, 'authoredWritten': False, 'releaseReady': False,
}, ensure_ascii=False, indent=2) + '\n')
print('Prepared six older named/mixed candidates; no authored write.')
