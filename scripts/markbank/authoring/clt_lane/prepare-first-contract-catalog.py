"""Run only after #592's merge is integrated; prepare the 28 scoring overlays.

Usage: python3 /path/to/this-file.py --shared-merge MERGE_SHA
No authored card is written. The reader hook and final batch checks follow.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser()
parser.add_argument('--shared-merge', required=True)
args = parser.parse_args()
subprocess.run(['git', 'merge-base', '--is-ancestor', args.shared_merge, 'HEAD'], check=True)
lane = Path(__file__).parent
sys.path.insert(0, 'scripts/markbank/authoring')
from clt_contracts import SCORING_FIELDS, fingerprint

fixture = Path('test/fixtures/classicalScoringContracts.json')
expected = json.loads((lane / 'first-contract-preservation-precheck.json').read_text())
assert hashlib.sha256(fixture.read_bytes()).hexdigest() == expected['fixtureSha256'], 'Merged fixture changed: review its differences first.'
data = json.loads(fixture.read_text())
accepted = data['named'] + data['choices'] + [data['arch']]
assert len(accepted) == 28 and len({c['id'] for c in accepted}) == 28
reader = {c['id']: c for c in json.loads((lane / 'batch1-published-draft.json').read_text())}
assert len(reader) == 267
authored = {c['id']: c for c in json.loads(Path('scripts/markbank/authored/classical-studies.json').read_text())}
assert all(card == authored[cid] for cid, card in reader.items()), 'Current prepared cards changed since review.'
contracts = {}
for accepted_card in accepted:
    original = reader[accepted_card['id']]
    for key in ['id', 'subjectId', 'level', 'year', 'section', 'topicId', 'conceptId',
                'questionRef', 'questionText', 'totalMarks', 'coversAsks', 'stem', 'sourceMaterial']:
        assert original.get(key) == accepted_card.get(key), (original['id'], key)
    requirements = (accepted_card['rubric']['taskRequirements'] if accepted_card.get('kind') == 'rubric'
                    else [row['verbatim'] for row in accepted_card['rows']])
    for row in original['rows']:
        assert any(row['verbatim'] in text for text in requirements), original['id']
    contracts[original['id']] = {
        'readerSha256': fingerprint(original),
        'scoring': {key: accepted_card[key] for key in sorted(SCORING_FIELDS) if key in accepted_card},
    }
path = Path('scripts/markbank/authoring/clt_scoring_contracts.json')
assert not path.exists(), 'Catalog already exists; do not overwrite reviewed contracts blindly.'
path.write_text(json.dumps({'sharedMerge': args.shared_merge, 'fixtureSha256': expected['fixtureSha256'],
                           'cards': contracts}, ensure_ascii=False, indent=2) + '\n')
print('Prepared 28 scoring-only overlays; no reader hook or authored write yet.')
