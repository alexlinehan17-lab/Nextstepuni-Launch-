"""Replay three source-reader repairs without changing Construction answer rows."""
from copy import deepcopy
from functools import lru_cache
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/construction-original-issues.json'
FIELDS = ('sourceMaterial', 'questionFigureIncludesPrompt')


@lru_cache(maxsize=1)
def reviewed():
    return {item['cardId']: item for item in json.loads(EVIDENCE.read_text())['cards']}


def apply(card):
    item = reviewed().get(card['id'])
    if item is None:
        return card
    for field in FIELDS:
        if card.get(field) not in [item['before'].get(field), item['after'][field]]:
            raise ValueError(f"Later Construction presentation edit needs review: {card['id']}/{field}")
        card[field] = deepcopy(item['after'][field])
    return card


def validate(card):
    """The audited cards must keep the exact inspected source region and prompt policy."""
    item = reviewed().get(card['id'])
    if item is None:
        return False
    assert all(card.get(field) == item['after'][field] for field in FIELDS), card['id']
    return True


def verify():
    import fitz
    for item in reviewed().values():
        for source in item['sources']:
            assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
        before, after = item['before'], item['after']
        assert {k: v for k, v in before.items() if k not in FIELDS} == {k: v for k, v in after.items() if k not in FIELDS}
        figure = item['questionFigure']
        assert not figure['solution']
        with fitz.open(ROOT / figure['source']) as doc:
            page = doc[figure['page'] - 1]
            rect = [round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(figure['rect'])]
        assert after['sourceMaterial']['pages'] == [figure['page']]
        assert after['sourceMaterial']['regions'] == [{'p': figure['page'], 'r': rect}]
        assert apply(deepcopy(before)) == after and apply(deepcopy(after)) == after
        conflict = deepcopy(after)
        conflict['sourceMaterial']['pages'] = [1]
        try:
            apply(conflict)
        except ValueError:
            pass
        else:
            raise AssertionError('Conflicting source route was accepted')
    print('Three inspected source regions and six PDFs verified; replay is idempotent and rejects conflicting routes.')


if __name__ == '__main__':
    verify()
