"""Full-object proof for the restored reader and independently inspected boundaries."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

base = '3a3313d425c1a2f80625d8b827b4828a758295b8'
root = Path('scripts/markbank/authoring/reviews/applied-boundaries-20261201')
review = json.loads((root / 'review.json').read_text())
records = {record['cardId']: record for record in review['records']}
def before(path):
    return subprocess.check_output(['git', 'show', f'{base}:{path}'])
path = 'components/MarkBank/cards/applied-maths/reviewed.json'
old = json.loads(before(path)); new = json.loads(Path(path).read_bytes())
assert [card['id'] for card in old] == [card['id'] for card in new]
changed = []
for a, b in zip(old, new):
    if a == b:
        continue
    cid = a['id']; assert cid in records, cid
    record = records[cid]; expected = copy.deepcopy(a)
    expected['sourceMaterial']['regions'] = record['paperRegions']
    solution = record.get('solutionBoundary')
    if solution:
        expected['rubric']['solution']['regions'] = [solution['region']]
        assert len(expected['rubric']['allocations']) == len(b['rubric']['allocations'])
        for allocation, actual in zip(expected['rubric']['allocations'], b['rubric']['allocations']):
            region = actual['region']; outer = solution['region']
            assert region['p'] == solution['page'], cid
            x0, y0, x1, y1 = region['r']
            assert outer[0] <= x0 < x1 <= outer[2] and outer[1] <= y0 < y1 <= outer[3], cid
            allocation['region'] = region
    if record.get('allocationReview'):
        allocation_review = record['allocationReview']
        assert allocation_review['visuallyInspected'], cid
        assert b['rubric']['allocations'] == allocation_review['after'], cid
        for prior, inspected in zip(expected['rubric']['allocations'], allocation_review['after']):
            assert {k: v for k, v in prior.items() if k != 'region'} == {k: v for k, v in inspected.items() if k != 'region'}, cid
        expected['rubric']['allocations'] = copy.deepcopy(allocation_review['after'])
    assert expected == b, f'Unexpected field change: {cid}'
    changed.append(cid)
assert set(changed) == set(records), (changed, list(records))
proof = dict(reviewedHead=base, reviewedCards=len(new), changedIds=changed,
    unchangedFullObjects=len(new)-len(changed), everyIdOrderWordingMarkAndNonBoundaryFieldPreserved=True,
    files={path: hashlib.sha256(Path(path).read_bytes()).hexdigest()})
for name in ['higher.ts', 'ordinary.ts', 'reviewed.ts']:
    path = 'components/MarkBank/cards/applied-maths/' + name
    assert before(path) == Path(path).read_bytes(), path
    proof['files'][path] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
path = 'data/examTopics/applied-mathematics-reviewed-questions.json'
assert before(path) == Path(path).read_bytes(), 'Atlas rows changed'
proof['files'][path] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
path = 'components/MarkBank/cards/sizes.json'
assert json.loads(before(path))['applied-maths'] == json.loads(Path(path).read_text())['applied-maths'], path
baseline_path = Path('scripts/markbank/coverage-baseline.json')
baseline_text = baseline_path.read_text()
baseline = json.loads(baseline_text)
previous_measurements = json.loads(before(str(baseline_path)))['applied-maths']
# Only the content fingerprint may advance after the full-object proof below.
# Counts, addresses, corpus coverage and every other measurement stay frozen.
previous_measurements['contentHash'] = baseline['applied-maths']['contentHash']
assert previous_measurements == baseline['applied-maths'], 'Applied historical coverage measurements changed'
for path in Path('scripts/markbank/authoring/translated/applied-maths').glob('*.json'):
    old_translation = json.loads(before(str(path))); actual = json.loads(path.read_text())
    for a, b in zip(old_translation['papers'], actual['papers']):
        a['canonicalReviewSha256'] = b['canonicalReviewSha256']
    assert old_translation == actual, f'Native Irish fields changed: {path}'
path = 'scripts/markbank/authoring/translated/applied-maths-crop-review.json'
old_crop_review = json.loads(before(path)); actual = json.loads(Path(path).read_text())
for a, b in zip(old_crop_review['papers'], actual['papers']):
    a['ledgerSha256'] = b['ledgerSha256']
assert old_crop_review == actual, 'Native Irish crop-review fields changed'
map_changes = json.loads((root / 'paper-trail-map-changes.json').read_text())
for path in sorted({record['file'] for record in map_changes}):
    expected = json.loads(before(path)); actual = json.loads(Path(path).read_text())
    for record in [item for item in map_changes if item['file'] == path]:
        keys = record['pointer'].strip('/').split('/'); target = expected
        for key in keys[:-1]:
            target = target[int(key)] if isinstance(target, list) else target[key]
        key = int(keys[-1]) if isinstance(target, list) else keys[-1]
        assert target[key] == record['before'], record
        target[key] = record['after']
    assert expected == actual, path
assert json.loads(Path('scripts/markbank/authored/applied-maths-steps-residue.json').read_text())['cards'] == []
proof.update(nativeIrishFieldsPreserved=True, atlasRowsPreserved=True, paperTrailMapChanges=map_changes, stepResidue=0)
sys.path.insert(0, 'scripts/markbank/authoring')
from reconcile import content_hash
fingerprint = content_hash('applied-maths')
previous_fingerprint = baseline['applied-maths']['contentHash']
if fingerprint != previous_fingerprint:
    start = baseline_text.index('"applied-maths": {')
    needle = f'"contentHash": "{previous_fingerprint}"'
    index = baseline_text.index(needle, start)
    replacement = baseline_text[:index] + baseline_text[index:].replace(needle, f'"contentHash": "{fingerprint}"', 1)
    baseline['applied-maths']['contentHash'] = fingerprint
    assert json.loads(replacement) == baseline
    baseline_path.write_text(replacement)
proof.update(previousContentHash=previous_fingerprint, contentHash=fingerprint)
print(json.dumps(proof, indent=2))
Path(sys.argv[1]).write_text(json.dumps(proof, indent=2) + '\n')
