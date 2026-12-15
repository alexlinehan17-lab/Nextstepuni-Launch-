"""Apply the coordinator's exact appendix scope/anchor decision to drafts only."""
import copy
import hashlib
import json
import re
from pathlib import Path

lane = Path(__file__).parent
preview = lane / 'remaining-reviewed-preview'
coordinator = lane.parent / 'coordinator-20261214'
source = preview / 'named-criteria-source-evidence.json'
review = json.loads((coordinator / 'later-named-source-proof.json').read_text())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(source) == review['sourceEvidenceSha256'] and not review['faults']
evidence = json.loads(source.read_text())
original = preview / 'named-criteria-candidates-before-anchors.json'
target = preview / 'named-criteria-candidates.json'
proof_path = preview / 'named-anchor-guidance-proof.json'
if proof_path.exists() and sha(target) == json.loads(proof_path.read_text())['outputSha256']:
    print('Anchor guidance already matches the checked output; no change.')
    raise SystemExit(0)
if not original.exists():
    original.write_bytes(target.read_bytes())
assert target.read_bytes() == original.read_bytes(), 'Draft changed: inspect it before applying this decision.'
cards = json.loads(target.read_text())
original_cards = copy.deepcopy(cards)
anchor_evidence = {e['sitting']: e for e in evidence if 'printedAnchorTable' in e}
full_range = {e['sitting']: e['fullRangeInstruction'] for e in evidence if 'fullRangeInstruction' in e}
tables = {}
for tag, entry in anchor_evidence.items():
    text = entry['printedAnchorTable']['text']
    tables[tag] = {}
    for match in re.finditer(r'(?ms)^(\d+) Marks\s*\n(.*?)(?=^\d+ Marks\s*$|\Z)', text):
        maximum = int(match[1])
        values = [line.strip() for line in match[2].splitlines() if line.strip() and line.strip() not in 'ABCDE']
        if tag == '2016-hl' and maximum == 6:
            assert values == ['6 - 5', '4', '3', '2 -0']
            values.insert(3, '')  # The independently viewed D cell is blank.
        assert len(values) == 5, (tag, maximum, values)
        tables[tag][maximum] = list(zip('ABCDE', values))
    assert set(tables[tag]) == ({20, 14, 12, 10, 7, 6} if tag == '2016-hl' else {20, 10})
decisions = []
for card in cards:
    tag = f"{card['year']}-{'hl' if card['level'] == 'higher' else 'ol'}"
    eligible = (tag in ['2017-hl', '2014-hl'] and card['totalMarks'] == 50) or (tag == '2016-hl' and card['totalMarks'] >= 30)
    applied = []
    app_notes = []
    for criterion in card['rubric']['criteria']:
        anchors = tables.get(tag, {}).get(criterion['maxMarks']) if eligible else None
        if not anchors:
            continue
        entry = anchor_evidence[tag]
        app_notes.append(f'Printed anchors — marking scheme, Appendix 1, page {entry["page"]}.')
        criterion['guidance'] += [f'{label}: {value}' for label, value in anchors]
        if any(not value for _, value in anchors):
            app_notes.append('The source prints no value in the D cell for the six-mark scale.')
        app_notes.append('These are the printed anchor values; the full range of marks remains available.')
        applied.append({'criterionId': criterion['id'], 'maximum': criterion['maxMarks'], 'anchors': anchors,
                        'source': {'file': entry['file'], 'sha256': entry['sha256'], 'physicalPage': entry['page'],
                                   'rectangle': entry['printedAnchorTable']['box']}})
    card['rubric']['markingGuideNote'] += ' ' + full_range[tag]
    if app_notes:
        card['rubric']['markingGuideNote'] += ' ' + ' '.join(dict.fromkeys(app_notes))
    if tag == '2018-hl':
        card['rubric']['markingGuideNote'] += ' The Engagement descriptor prints “20marks Development e.g.”; the controls use this question’s own printed maxima.'
    card['notes'] = card['notes'].replace('appendix anchors and source-gate acceptance remain pending.',
                                         'appendix scope/anchors follow the coordinator source decision; source-gate and app acceptance remain pending.')
    decisions.append({'id': card['id'], 'anchors': applied, 'fullRangeInstruction': full_range[tag],
                      'sourceTypoDisclosed': tag == '2018-hl'})
for before, after in zip(original_cards, cards):
    # Only guidance/notes change; source questions, full passages, metadata and
    # every numeric award/control retain their already-checked values.
    reduced = copy.deepcopy(after)
    reduced['notes'] = before['notes']
    reduced['rubric']['markingGuideNote'] = before['rubric']['markingGuideNote']
    for criterion, old in zip(reduced['rubric']['criteria'], before['rubric']['criteria']):
        assert criterion['guidance'][:len(old['guidance'])] == old['guidance']
        criterion['guidance'] = old['guidance']
    assert reduced == before, after['id']
target.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
proof_path.write_text(json.dumps({
    'coordinatorDecisionSha256': sha(coordinator / 'LATER-NAMED-SOURCE-DECISION.md'),
    'sourceEvidenceSha256': sha(source), 'beforeSha256': sha(original), 'outputSha256': sha(target),
    'candidates': len(cards), 'criteriaWithAnchors': sum(len(d['anchors']) for d in decisions),
    'numericScoringUnchanged': True, 'questionGuidanceMetadataUnchanged': True, 'decisions': decisions,
    'sourcePageLinkInFinalAppPending': True, 'sourceGateAccepted': False, 'authoredWritten': False,
    'visualAccepted': False, 'releaseReady': False,
}, ensure_ascii=False, indent=2) + '\n')
print(f'Applied exact source guidance to {len(cards)} candidates; {sum(len(d["anchors"]) for d in decisions)} criterion anchors, no numeric changes.')
