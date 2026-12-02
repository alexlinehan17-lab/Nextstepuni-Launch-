"""Keep the typed assessed task beside its shared figure; restore two original solutions."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/dcg-original-solutions.json'


def apply(cards):
    # Retain the earlier audit's source-verified 15-mark part when rebuilding.
    # The 2 presentation marks belong to the complete Q4, not part (a).
    retained = next((c for c in cards if c['id'] == 'dcg-2018-ol-a4a'), None)
    if retained:
        guard = json.loads((EVIDENCE.parent / 'authored-input-hashes.json').read_text())[retained['id']]
        original = {k: v for k, v in retained.items() if k != 'questionFigureIncludesPrompt'}
        digest = hashlib.sha256(json.dumps(original, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        if digest not in [guard['before'], guard['after']]:
            raise ValueError('Later 2018 DCG tariff edit needs review')
        if digest == guard['before']:
            retained['totalMarks'] = 15
            retained['tariffModel'] = {'kind': 'fixed', 'notation': '(15)'}
            retained['rows'] = [r for r in retained['rows'] if r['verbatim'] != 'Presentation']
            retained['rows'][0]['contextNote'] = 'The 2 presentation marks belong to the complete Q4, not to this standalone 15-mark part (a).'
    # DCG's crops carry a complete shared question; each card assesses its own
    # part or named construction step. Keep that existing typed task visible.
    for card in cards:
        if card.get('questionFigureKey'):
            if card.get('questionFigureIncludesPrompt') not in [None, False]:
                raise ValueError(f"Later DCG prompt policy needs review: {card['id']}")
            card['questionFigureIncludesPrompt'] = False
    by_id = {c['id']: c for c in cards}
    for item in json.loads(EVIDENCE.read_text())['cards']:
        card = by_id.get(item['cardId'])
        if card is None:
            raise ValueError(f"Reviewed DCG card is missing: {item['cardId']}")
        field = 'additionalSourceMaterials'
        expected = item['after'][field]
        if card.get(field) not in [item['before'].get(field), expected]:
            raise ValueError(f"Later DCG source edit needs review: {card['id']}")
        card[field] = deepcopy(expected)
    return cards


def verify():
    import fitz
    evidence = json.loads(EVIDENCE.read_text())
    checked = set()
    for item in evidence['cards']:
        for source in item['sources']:
            path = ROOT / source['path']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256'], path
            checked.add(source['path'])
            doc = fitz.open(path)
            assert all(1 <= p <= len(doc) for p in source['visuallyVerifiedPdfPages'])
        before, after = item['before'], item['after']
        assert {k: v for k, v in after.items() if k not in ['additionalSourceMaterials', 'questionFigureIncludesPrompt']} == before
        source = after['additionalSourceMaterials'][0]
        assert source['pages'] == [18] and source['documentKind'] == 'scheme'
    before = [deepcopy(i['before']) for i in evidence['cards']]
    after = [i['after'] for i in evidence['cards']]
    assert apply(before) == after and apply(deepcopy(after)) == after
    conflict = deepcopy(after)
    conflict[0]['additionalSourceMaterials'][0]['pages'] = [9]
    try:
        apply(conflict)
    except ValueError:
        pass
    else:
        raise AssertionError('Conflicting solution-page binding was not refused')
    print(f'Verified {len(checked)} original PDFs; both solution bindings replay; existing question, figure and marking fields preserved.')


if __name__ == '__main__':
    verify()
