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
    print('PASS: pinned source hashes; 100 source-derived cards; exact repaired rows; three invalid partial-credit routes refused.')


if __name__ == '__main__':
    main()
    sys.stdout.flush()
    # Match phys_review.py: its local PyMuPDF version can crash at teardown.
    os._exit(0)
