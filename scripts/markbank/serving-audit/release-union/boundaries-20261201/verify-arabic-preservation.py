"""Verify all Arabic release cards against the retained before/after source proof."""
import hashlib
import json
from pathlib import Path
root = Path(__file__).resolve().parents[5]
folder = Path(__file__).resolve().parent
proof = json.loads((folder / 'arabic-preservation-proposal.json').read_text())
cards = json.loads((root / 'scripts/markbank/authored/arabic.json').read_text())
by_id = {card['id']: card for card in cards}
expected = set(proof['unchangedHashes']) | {change['id'] for change in proof['changes']}
follow_on = json.loads((root / 'scripts/markbank/serving-audit/arabic-completed-20261202/preservation.json').read_text())
expected |= {card['id'] for card in follow_on['additions']}
assert len(cards) == len(by_id) == 372
for card in follow_on['additions']:
    assert by_id[card['id']] == card
assert set(by_id) == expected
for cid, expected_hash in proof['unchangedHashes'].items():
    value = json.dumps(by_id[cid], ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    assert hashlib.sha256(value.encode()).hexdigest() == expected_hash, cid
for change in proof['changes']:
    cid = change['id']
    assert by_id[cid] == change['after'], cid
    assert change['before']['totalMarks'] == change['after']['totalMarks'], cid
    assert set(change['fields']) <= {'sourceMaterial', 'questionText', 'rubric'}, cid
print(f"Arabic: all {len(cards)} IDs/marks retained; {len(proof['unchangedHashes'])} unchanged objects; {len(proof['changes'])} exact reviewed repairs.")
