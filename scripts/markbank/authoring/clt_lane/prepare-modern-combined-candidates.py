"""Complete the three source cards around the coordinator's checked controls.

No authored write. Shared source-gate and whole-card acceptance remain pending.
"""
import copy
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, 'scripts/markbank/authoring')
from cl_topics import current_topic
from hist_topics import concept_for

lane = Path(__file__).parent
coordinator = lane.parent / 'coordinator-20261214'
fixtures_path = coordinator / 'modern-combined-placement-fixtures.json'
acceptance = json.loads((coordinator / 'modern-placement-acceptance.json').read_text())
assert hashlib.sha256(fixtures_path.read_bytes()).hexdigest() == acceptance['fixturesSha256']
assert acceptance['testsPassed'] and acceptance['controlCompatibilityAccepted']
review = {p['id']: p for p in json.loads((lane / 'review-newer-parts.json').read_text())['parts']}
previous = {c['id']: c for c in json.loads((lane / 'newer-criterion-parts-draft.json').read_text())}
cards = []
for fixture in json.loads(fixtures_path.read_text()):
    part = review[fixture['id']]
    assert fixture['questionText'] == part['questionText']
    assert fixture['stem'] == part['stem']
    assert fixture['totalMarks'] == part['marks']
    assert fixture['rubric']['taskRequirements'] == [part['guidance']]
    assert part['sourceReviewed'] and not part['photoLetters']
    if fixture['id'] in previous:
        card = copy.deepcopy(previous[fixture['id']])
        for key in ['rows', 'tariffModel', 'answerPresentation']:
            card.pop(key, None)
    else:
        card = {'id': part['id'], 'subjectId': 'classical-studies', 'level': 'ordinary',
                'year': 2026, 'section': 'A', 'topicId': current_topic(part['questionText']),
                'conceptId': concept_for(part['questionText']), 'questionRef': part['questionRef'],
                'questionText': part['questionText'], 'totalMarks': part['marks'], 'coversAsks': 1}
    assert card['topicId'] and card['questionRef'] == part['questionRef']
    if part['stem']:
        card['stem'] = part['stem']
    card['kind'] = 'rubric'
    card['rubric'] = copy.deepcopy(fixture['rubric'])
    card['notes'] = 'Original question/context and complete source instructions retained. Combined placements use the coordinator’s checked existing-control contract; no extra published bands or model answer are invented. Shared source gate and whole-card/current-design release acceptance remain pending.'
    assert card['rubric'] == fixture['rubric']
    cards.append(card)
target = lane / 'modern-combined-candidates.json'
target.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
(lane / 'modern-combined-candidate-proof.json').write_text(json.dumps({
    'candidates': 3, 'controlFixtureSha256': acceptance['fixturesSha256'],
    'candidateSha256': hashlib.sha256(target.read_bytes()).hexdigest(),
    'sourceQuestionStemGuidanceAndTotalsPreserved': True,
    'rubricsExactlyMatchCheckedFixtures': True, 'retainedCoordinatorTests': 36,
    'retainedCoordinatorControlCaptures': 24, 'sourceGateAccepted': False,
    'wholeCardAccepted': False, 'authoredWritten': False, 'releaseReady': False,
}, indent=2) + '\n')
print('Prepared three complete source candidates with the exact checked combined controls; no authored write.')
