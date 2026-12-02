"""Replay the four source-reviewed Home Economics presentation repairs.

Each original section builder calls this with its own reviewed card. Source
hashes and exact before/after fields keep later content or tariff edits from
being silently overwritten. No unreviewed card or marking field is changed.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/home-economics-original-issues.json'


def apply(cards, card_ids):
    by_id = {card['id']: card for card in cards}
    evidence = {item['cardId']: item for item in json.loads(EVIDENCE.read_text())['cards']}
    for card_id in card_ids:
        if card_id not in by_id or card_id not in evidence:
            raise ValueError(f'Missing reviewed Home Economics card: {card_id}')
        card = by_id[card_id]
        before, after = evidence[card_id]['before'], evidence[card_id]['after']
        for field in set(before) | set(after):
            if before.get(field) == after.get(field) or card.get(field) == after.get(field):
                continue
            if card.get(field) != before.get(field):
                raise ValueError(f'Later Home Economics edit needs review: {card_id} {field}')
            if field in after:
                card[field] = deepcopy(after[field])
            else:
                card.pop(field, None)
    return cards


def verify():
    evidence = json.loads(EVIDENCE.read_text())['cards']
    checked = set()
    for item in evidence:
        for source in item['sources']:
            path = ROOT / source['path']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256'], path
            checked.add(source['path'])
        with fitz.open(ROOT / item['sources'][1]['path']) as doc:
            for crop in item['crops']:
                page = doc[crop['pdfPage'] - 1]
                assert [page.rect.width, page.rect.height] == crop['pdfDimensions']
                assert page.get_text(clip=fitz.Rect(crop['pdfRect']), sort=True).strip() == crop['sourceText']
        before, after = item['before'], item['after']
        assert len(before['rows']) == len(after['rows'])
        for old, new in zip(before['rows'], after['rows']):
            assert {k: v for k, v in old.items() if k != 'contextNote'} == {k: v for k, v in new.items() if k != 'contextNote'}
        for field in ['id', 'totalMarks', 'tariffModel', 'taskGroups', 'sourceMaterial', 'questionFigureKey']:
            assert before.get(field) == after.get(field), (before['id'], field)
    before = [deepcopy(item['before']) for item in evidence]
    after = [item['after'] for item in evidence]
    ids = [card['id'] for card in before]
    assert apply(before, ids) == after
    assert apply(deepcopy(after), ids) == after
    conflict = deepcopy(after)
    conflict[0]['rows'][0]['marks'] = 2
    try:
        apply(conflict, ids)
    except ValueError:
        pass
    else:
        raise AssertionError('Changed allocation was not refused')
    print(f'Verified {len(checked)} original PDFs and five source regions; four exact repairs replay; every scoring field is preserved; conflicting allocation refused.')


if __name__ == '__main__':
    verify()
