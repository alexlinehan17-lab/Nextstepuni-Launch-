"""Exact, source-priced aggregate partial credit for 2013 Higher Q4(a)."""
import copy
import hashlib
import json
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[3]
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/construction-mixed-credit-20261202.json'


def reviewed_corrections():
    review = json.loads(REVIEW.read_text())
    source = review['source']
    path = ROOT / source['path']
    assert source['visuallyInspected']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256']
    with fitz.open(path) as doc:
        text = ' '.join(doc[source['page'] - 1].get_text().split())
        assert '9 × 4 marks (Sketch 3 Annotation 1)' in text
    assert review['publishedItems'] == 9 and review['perItemAwards'] == [0, 1, 3, 4]
    sums = {0}
    for _ in range(review['publishedItems']):
        sums = {a + b for a in sums for b in review['perItemAwards']}
    assert sorted(sums) == list(range(37))
    authored = {c['id']: c for c in json.loads((ROOT / 'scripts/markbank/authored/construction-studies.json').read_text())}
    result = {}
    for record in review['records']:
        card = authored[record['cardId']]
        expected = copy.deepcopy(card['rows'])
        row = next(r for r in expected if r['id'] == record['rowId'])
        assert row['marks'] == 36
        assert row['permittedMarks'] == record['beforePermittedMarks'] == list(range(0, 37, 4))
        row['permittedMarks'] = sorted(sums)
        assert row['permittedMarks'] == record['afterPermittedMarks']
        assert record['correctionAfter']['set']['rows'] == expected
        if record['correctionBefore']:
            after = copy.deepcopy(record['correctionAfter'])
            del after['set']['rows']
            assert after == record['correctionBefore']
        result[record['cardId']] = record
    assert set(result) == {'cons-2013-hl-q4-a', 'cons-2013-hl-q4-complete'}
    return result
