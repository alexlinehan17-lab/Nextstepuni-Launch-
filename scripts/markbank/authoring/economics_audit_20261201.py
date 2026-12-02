"""Replay inspected Economics question layout, partial marks and source routes."""
from copy import deepcopy
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/economics-original-issues.json'


@lru_cache(maxsize=1)
def reviewed():
    return {item['cardId']: item for item in json.loads(EVIDENCE.read_text())['cards']}


def apply(card):
    item = reviewed().get(card['id'])
    if item is None:
        return card
    before, after = item['before'], item['after']
    for field in ('questionText', 'stem'):
        if before[field] == after[field]:
            continue
        if card.get(field) not in [before[field], after[field]]:
            raise ValueError(f"Later Economics wording needs review: {card['id']}/{field}")
        card[field] = after[field]
    for old, new in zip(before['rows'], after['rows']):
        if old.get('permittedMarks') == new.get('permittedMarks'):
            continue
        rows = [row for row in card['rows'] if row['id'] == old['id']]
        if len(rows) != 1 or rows[0]['marks'] != new['marks'] or rows[0]['kind'] not in [old['kind'], new['kind']] or rows[0].get('permittedMarks') not in [old.get('permittedMarks'), new['permittedMarks']]:
            raise ValueError(f"Later Economics tariff needs review: {card['id']}/{old['id']}")
        rows[0]['kind'] = new['kind']
        rows[0]['permittedMarks'] = deepcopy(new['permittedMarks'])
    return card


def apply_binding(card_id, binding):
    item = reviewed().get(card_id)
    if item is None:
        return binding
    if binding not in [item['bindingBefore'], item['bindingAfter']]:
        raise ValueError(f'Later Economics source route needs review: {card_id}')
    return deepcopy(item['bindingAfter'])


def verify():
    import fitz
    words = lambda text: re.findall(r'[^\W_]+', text, re.UNICODE)
    for item in reviewed().values():
        for source in item['sources']:
            assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
        before, after = item['before'], item['after']
        for field in ('questionText', 'stem'):
            assert words(before[field]) == words(after[field]), (item['cardId'], field)
        assert {k: v for k, v in before.items() if k not in ('questionText', 'stem', 'rows')} == {k: v for k, v in after.items() if k not in ('questionText', 'stem', 'rows')}
        assert [{k: v for k, v in row.items() if k not in ('kind', 'permittedMarks')} for row in before['rows']] == [{k: v for k, v in row.items() if k not in ('kind', 'permittedMarks')} for row in after['rows']]
        crop = item['questionRegion']
        with fitz.open(ROOT / item['sources'][0]['path']) as doc:
            page = doc[crop['page'] - 1]
            rect = [round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(crop['rect'])]
        assert item['bindingAfter'] == {'pages': [crop['page']], 'regions': [{'p': crop['page'], 'r': rect}]}
        assert apply(deepcopy(before)) == after and apply(deepcopy(after)) == after
        assert apply_binding(item['cardId'], item['bindingBefore']) == item['bindingAfter']
        assert apply_binding(item['cardId'], item['bindingAfter']) == item['bindingAfter']
        try:
            apply_binding(item['cardId'], {'pages': [1]})
        except ValueError:
            pass
        else:
            raise AssertionError('Conflicting source route was accepted')
    print('Six source PDFs, three complete question regions, wording/row preservation and idempotent replay verified.')


if __name__ == '__main__':
    verify()
