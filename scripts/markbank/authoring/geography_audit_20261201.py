"""Replay four inspected Geography source/presentation repairs, preserving tariffs."""
from copy import deepcopy
from functools import lru_cache
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/geography-original-issues.json'
FIELDS = ('sourceMaterial', 'additionalSourceMaterials', 'note', 'schemeGuidance', 'criteria')


@lru_cache(maxsize=1)
def reviewed():
    return {item['cardId']: item for item in json.loads(EVIDENCE.read_text())['cards']}


def apply(card):
    item = reviewed().get(card['id'])
    if item is None:
        return card
    for field in FIELDS:
        before, after = item['before'].get(field), item['after'].get(field)
        if before == after:
            continue
        if card.get(field) not in [before, after]:
            raise ValueError(f"Later Geography source/presentation edit needs review: {card['id']}/{field}")
        card[field] = deepcopy(after)
    return card


def verify():
    import fitz
    for item in reviewed().values():
        for source in item['sources']:
            assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
        before, after = item['before'], item['after']
        assert {k: v for k, v in before.items() if k not in FIELDS} == {k: v for k, v in after.items() if k not in FIELDS}
        assert [{k: v for k, v in c.items() if k not in ('guidance', 'allocationGuidance')} for c in before['criteria']] == [{k: v for k, v in c.items() if k not in ('guidance', 'allocationGuidance')} for c in after['criteria']]
        for crop in item['regions']:
            source = item['sources'][0 if crop['document'] == 'paper' else 1]
            with fitz.open(ROOT / source['path']) as doc:
                page = doc[crop['page'] - 1]
                assert page.rect.contains(fitz.Rect(crop['rect']))
                rect = [round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(crop['rect'])]
            assert crop['region'] == {'p': crop['page'], 'r': rect}
            target = after['sourceMaterial'] if crop['document'] == 'paper' else after['additionalSourceMaterials'][0]
            assert target['pages'] == [crop['page']] and target['regions'] == [crop['region']]
        assert apply(deepcopy(before)) == after and apply(deepcopy(after)) == after
        conflict = deepcopy(after)
        conflict['sourceMaterial']['pages'] = [1]
        try:
            apply(conflict)
        except ValueError:
            pass
        else:
            raise AssertionError('Conflicting source route was accepted')
    print('Eight source PDFs, six inspected crops, tariff/criterion preservation and guarded replay verified.')


if __name__ == '__main__':
    verify()
