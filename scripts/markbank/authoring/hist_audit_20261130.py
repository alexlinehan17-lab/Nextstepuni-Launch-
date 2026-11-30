"""Replay source-verified History repairs without replacing a later edit."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/history-original-issues.json'


def apply(cards):
    by_id = {card['id']: card for card in cards}
    for item in json.loads(EVIDENCE.read_text())['cards']:
        card = by_id.get(item['cardId'])
        if card is None:
            raise ValueError(f"Reviewed History card is missing: {item['cardId']}")
        before, after = item['before'], item['after']
        for field in set(before) | set(after):
            if before.get(field) == after.get(field) or card.get(field) == after.get(field):
                continue
            if card.get(field) != before.get(field):
                raise ValueError(f"Later History edit needs review: {card['id']} {field}")
            if field in after:
                card[field] = deepcopy(after[field])
            else:
                card.pop(field, None)
    return cards


def verify():
    import fitz
    evidence = json.loads(EVIDENCE.read_text())
    checked = set()
    crops = 0
    for item in evidence['cards']:
        for source in item['sources']:
            path = ROOT / source['path']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256'], path
            checked.add(source['path'])
        for crop in item['crops']:
            source = next(s for s in item['sources'] if s['kind'] == crop['kind'])
            doc = fitz.open(ROOT / source['path'])
            page = doc[crop['pdfPage']-1]
            assert page.get_text(clip=fitz.Rect(crop['rect'])) == crop['sourceText']
            crops += 1
        before, after = item['before'], item['after']
        for field in ['id', 'questionRef', 'questionText', 'totalMarks', 'tariffModel', 'stem']:
            assert before.get(field) == after.get(field), (before['id'], field)
        if after.get('answerPresentation') == 'reference':
            assert [(r['id'], r['verbatim'], r['marks']) for r in before['rows']] == [(r['id'], r['verbatim'], r['marks']) for r in after['rows']]
    before = [deepcopy(item['before']) for item in evidence['cards']]
    after = [item['after'] for item in evidence['cards']]
    assert apply(before) == after
    assert apply(deepcopy(after)) == after
    conflict = deepcopy(after)
    next(c for c in conflict if c['id'] == 'hist-2010-ol-em-s3t2a-q2')['rows'][0]['group']['perOption'] = 3
    try:
        apply(conflict)
    except ValueError:
        pass
    else:
        raise AssertionError('A changed allocation was not refused')
    print(f'Verified {len(checked)} original PDFs and {crops} source crops; four exact repairs replay; conflicting allocation refused.')


if __name__ == '__main__':
    verify()
