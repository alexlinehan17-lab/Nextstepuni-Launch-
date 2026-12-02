"""Replay original-source French repairs; refuse to overwrite a later edit."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/french-original-issues.json'


def apply(cards, collection):
    by_id = {card['id']: card for card in cards}
    for item in json.loads(EVIDENCE.read_text())['cards']:
        if item['collection'] != collection:
            continue
        card = by_id.get(item['cardId'])
        if card is None:
            raise ValueError(f"Reviewed French card is missing: {item['cardId']}")
        before, after = item['before'], item['after']
        for field in set(before) | set(after):
            if before.get(field) == after.get(field) or card.get(field) == after.get(field):
                continue
            if card.get(field) != before.get(field):
                raise ValueError(f"Later French edit needs review: {card['id']} {field}")
            if field in after:
                card[field] = deepcopy(after[field])
            else:
                card.pop(field, None)
    return cards


def verify():
    import fitz
    evidence = json.loads(EVIDENCE.read_text())
    checked, crops = set(), 0
    for item in evidence['cards']:
        for source in item['sources']:
            path = ROOT / source['path']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256'], path
            checked.add(source['path'])
        for crop in item['crops']:
            source = next(s for s in item['sources'] if s['kind'] == crop['kind'])
            page = fitz.open(ROOT / source['path'])[crop['pdfPage'] - 1]
            assert page.get_text(clip=fitz.Rect(crop['rect'])) == crop['sourceText']
            assert list(page.rect)[2:] == crop['pageSize']
            crops += 1
        before, after = item['before'], item['after']
        for field in ['id', 'questionRef', 'totalMarks', 'tariffModel', 'topicId', 'conceptId']:
            assert before.get(field) == after.get(field), (before['id'], field)
        if item['collection'] == 'legacy':
            assert before['questionText'] == after['questionText']
            assert before['rows'][0]['group']['options'] == [r['verbatim'] for r in after['rows']]
            assert all(r['marks'] == 3 and r['permittedMarks'] == [0, 2, 3] for r in after['rows'])
            assert sum(g['marks'] for g in after['taskGroups']) == 30
        else:
            assert [(r['id'], r['maxMarks'], r['permittedMarks'], r.get('bands')) for r in before['rubric']['criteria']] == [(r['id'], r['maxMarks'], r['permittedMarks'], r.get('bands')) for r in after['rubric']['criteria']]
    for collection in ['legacy', 'writing', 'cloze']:
        items = [i for i in evidence['cards'] if i['collection'] == collection]
        before, after = [deepcopy(i['before']) for i in items], [i['after'] for i in items]
        assert apply(before, collection) == after
        assert apply(deepcopy(after), collection) == after
    conflict = [deepcopy(i['after']) for i in evidence['cards'] if i['collection'] == 'legacy']
    conflict[0]['rows'][0]['permittedMarks'] = [0, 1, 2, 3]
    try:
        apply(conflict, 'legacy')
    except ValueError:
        pass
    else:
        raise AssertionError('Conflicting gap tariff was not refused')
    print(f'Verified {len(checked)} original PDFs, {crops} exact crops and eight repairs; conflicting tariff refused.')


if __name__ == '__main__':
    verify()
