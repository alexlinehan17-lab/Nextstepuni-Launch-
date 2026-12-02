"""Source-verified November audit corrections, replayed after Engineering authoring.

The evidence contains exact original PDF hashes and reviewed before/after fields.
Refuse to replace a later edit to any field this review changes. Card identities,
unrelated fields and every other Engineering card remain untouched.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/engineering-original-issues.json'


def apply(cards):
    by_id = {card['id']: card for card in cards}
    for item in json.loads(EVIDENCE.read_text())['cards']:
        card = by_id.get(item['cardId'])
        if card is None:
            raise ValueError(f"Reviewed Engineering card is missing: {item['cardId']}")
        before, after = item['before'], item['after']
        for field in set(before) | set(after):
            if before.get(field) == after.get(field):
                continue
            if card.get(field) == after.get(field):
                continue
            if card.get(field) != before.get(field):
                raise ValueError(f"Later Engineering edit needs review: {card['id']} {field}")
            if field in after:
                card[field] = deepcopy(after[field])
            else:
                card.pop(field, None)
    return cards


def verify():
    evidence = json.loads(EVIDENCE.read_text())
    checked = set()
    for item in evidence['cards']:
        for source in item['sources']:
            path = ROOT / source['path']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256'], path
            checked.add(source['path'])
    before = [deepcopy(item['before']) for item in evidence['cards']]
    after = [item['after'] for item in evidence['cards']]
    assert apply(before) == after
    assert apply(deepcopy(after)) == after
    # A later edit to a reviewed scoring field must never be silently replaced.
    conflict = deepcopy(after)
    next(c for c in conflict if c['id'] == 'eng-2017-ol-q6-c-ii')['rows'][0]['group']['perOptionSteps'] = [4, 1]
    try:
        apply(conflict)
    except ValueError:
        pass
    else:
        raise AssertionError('A changed allocation was not refused')
    print(f"Verified {len(checked)} original PDFs; {len(after)} exact repairs replay and remain idempotent; conflicting allocation refused.")


if __name__ == '__main__':
    verify()
