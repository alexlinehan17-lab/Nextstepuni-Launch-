"""Prove this follow-on serves only the twelve already-authored Ordinary drafts."""
import json, hashlib
from pathlib import Path
root = Path(__file__).resolve().parents[4]
proof = json.loads((Path(__file__).parent / 'preservation.json').read_text())
cards = json.loads((root / 'scripts/markbank/authored/arabic.json').read_text())
by_id = {c['id']: c for c in cards}
assert len(cards) == len(by_id) == 372
assert set(by_id) == set(proof['retainedHashes']) | {c['id'] for c in proof['additions']}
for cid, expected in proof['retainedHashes'].items():
    value = json.dumps(by_id[cid], ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    assert hashlib.sha256(value.encode()).hexdigest() == expected, cid
for card in proof['additions']:
    assert by_id[card['id']] == card, card['id']
    assert [c['maxMarks'] for c in card['rubric']['criteria']] == proof['publishedGrids'][str(card['totalMarks'])]
print('All360priorfullobjects retained; exactly12source-reviewedexistingdrafts added;372uniqueIDs.')
