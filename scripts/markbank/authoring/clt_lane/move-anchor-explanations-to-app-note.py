"""Apply only the coordinator's source/app-wording placement correction."""
import copy
import hashlib
import json
from pathlib import Path

lane = Path(__file__).parent
preview = lane / 'remaining-reviewed-preview'
review_path = lane.parent / 'coordinator-20261214/later-named-anchor-review.json'
review = json.loads(review_path.read_text())
target = preview / 'named-criteria-candidates.json'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(target) == review['inputSha256'] and not review['faults']
assert review['sourceScopeAndValuesMatch'] and review['numericQuestionGuidanceMetadataUnchanged']
before = json.loads(target.read_text())
cards = copy.deepcopy(before)
by_id = {c['id']: c for c in cards}
notes = {}
for issue in review['affectedCriteria']:
    card = by_id[issue['id']]
    criterion = next(c for c in card['rubric']['criteria'] if c['id'] == issue['criterion'])
    for text in issue['moveToAppNote']:
        assert criterion['guidance'].count(text) == 1
        criterion['guidance'].remove(text)
        if text == 'The source prints no value in the D cell for this scale.':
            assert criterion['maxMarks'] == 6 and 'D: ' in criterion['guidance']
            text = 'The source prints no value in the D cell for the six-mark scale.'
        notes.setdefault(card['id'], []).append(text)
for cid, sentences in notes.items():
    by_id[cid]['rubric']['markingGuideNote'] += ' ' + ' '.join(dict.fromkeys(sentences))
for original, current in zip(before, cards):
    stripped = copy.deepcopy(current)
    stripped['rubric']['markingGuideNote'] = original['rubric']['markingGuideNote']
    for criterion, old in zip(stripped['rubric']['criteria'], original['rubric']['criteria']):
        criterion['guidance'] = old['guidance']
    assert stripped == original, current['id']
target.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
proof = {'reviewSha256': sha(review_path), 'beforeSha256': review['inputSha256'], 'outputSha256': sha(target),
         'criteriaCorrected': len(review['affectedCriteria']), 'cardsCorrected': len(notes),
         'numericQuestionGuidanceMetadataUnchanged': True, 'originalAnchorPairsUnchanged': True,
         'authoredWritten': False, 'sourceGateAccepted': False, 'releaseReady': False}
(preview / 'named-anchor-note-placement-proof.json').write_text(json.dumps(proof, indent=2) + '\n')
path = preview / 'named-anchor-guidance-proof.json'
anchor_proof = json.loads(path.read_text())
anchor_proof['beforeNoteCorrectionSha256'] = anchor_proof['outputSha256']
anchor_proof['outputSha256'] = proof['outputSha256']
anchor_proof['notePlacementCorrection'] = proof
path.write_text(json.dumps(anchor_proof, ensure_ascii=False, indent=2) + '\n')
packet = lane / 'batch2-scoring-candidates.json'
batch = json.loads(packet.read_text())
batch['named'] = [by_id[c['id']] for c in batch['named']]
packet.write_text(json.dumps(batch, ensure_ascii=False, indent=2) + '\n')
path = lane / 'batch2-scoring-packet-proof.json'
batch_proof = json.loads(path.read_text())
batch_proof['sha256'] = sha(packet)
batch_proof['appWordingMovedToMarkingNote'] = True
path.write_text(json.dumps(batch_proof, indent=2) + '\n')
print(f'Corrected {len(review["affectedCriteria"])} guidance arrays on {len(notes)} drafts; original anchors, numeric scoring and source metadata unchanged.')
