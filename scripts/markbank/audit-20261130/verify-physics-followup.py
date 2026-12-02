#!/usr/bin/env python3
"""Re-read the Physics source and reject invalid partial-credit alternatives.

Requires the official PDFs mounted under examiner-reports as recorded by the
2013 Ordinary ledger. This is a source check, not a subject-completeness claim.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import sys
import fitz

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/markbank/authoring'))
import phys_review as review
import phys_review_2013_ol as ledger


def main():
    evidence = json.loads((Path(__file__).parent / 'source-followup.json').read_text())
    for card in evidence['cards']:
        for source in card['sources']:
            assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256'], source['path']

    _, cards, _, _ = review.build(ledger, 2013, 'ol')
    assert len(cards) == 100
    card = next(card for card in cards if card['id'] == 'phys-2013-ol-q3-ii')
    authored = json.loads((ROOT / 'scripts/markbank/authored/physics.json').read_text())
    shipped_input = next(card for card in authored if card['id'] == 'phys-2013-ol-q3-ii')
    assert card['rows'] == shipped_input['rows']
    assert card['rows'][-1]['marks'] == 6 and card['rows'][-1]['alone']
    assert card['totalMarks'] == 12

    own = json.loads((Path(__file__).parent / 'physics-2013-own-question-20261202.json').read_text())
    for filename, field in [('card-corrections.json', 'correction'), ('card-source-bindings.json', 'binding')]:
        published = json.loads((ROOT / 'scripts/markbank' / filename).read_text())
        assert published['physics'][own['cardId']] == own[field]
    for region in own['regions']:
        path = ROOT / region['source']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == region['sha256']
        assert region['visuallyInspected']
        with fitz.open(path) as pdf:
            page = pdf[region['page'] - 1]
            rect = fitz.Rect(region['rect'])
            assert region['region'] == {'p': region['page'], 'r': [
                round(value / (page.rect.width if i % 2 == 0 else page.rect.height), 8)
                for i, value in enumerate(region['rect'])]}
            assert page.get_text(clip=rect) == region['text']
            rendered = page.get_pixmap(dpi=region['dpi'], clip=rect, alpha=False).tobytes('png')
            assert hashlib.sha256(rendered).hexdigest() == region['imageSha256']

    original = ledger.TASKS
    for fault, message in [
        ('full_price', 'full routes must reach the total and partial routes stay below'),
        ('missing_partial_flag', 'full routes must reach the total and partial routes stay below'),
        ('missing_route', 'A partial-credit alternative must have its own route'),
    ]:
        ledger.TASKS = copy.deepcopy(original)
        row = next(task for task in ledger.TASKS if task['key'] == '3ii')['rows'][-1]
        if fault == 'full_price':
            row.update(marks=12, units=[12])
        elif fault == 'missing_partial_flag':
            row.pop('alone')
        else:
            row.pop('route')
        try:
            review.build(ledger, 2013, 'ol')
        except review.Refusal as error:
            assert message in str(error), str(error)
        else:
            raise AssertionError(f'Invalid partial-credit route accepted: {fault}')
        finally:
            ledger.TASKS = original
    print('PASS: pinned source hashes; 100 source-derived cards; exact repaired rows; three invalid partial-credit routes refused; three own-task crops and runtime bindings reproduced.')


if __name__ == '__main__':
    main()
    sys.stdout.flush()
    # Match phys_review.py: its local PyMuPDF version can crash at teardown.
    os._exit(0)
