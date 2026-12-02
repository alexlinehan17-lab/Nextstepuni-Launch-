"""Replay exact reviewed student-guidance edits without changing source/scoring.

This overlay follows the historical authoring and source-boundary replay. The
before/after strings are evidence, not a heuristic runtime text filter.
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EDITS = ROOT / 'scripts/markbank/serving-audit/lcvp-student-guidance-20261202/edits.json'


def notes_version(cards, version):
    result = copy.deepcopy(cards)
    by_id = {card['id']: card for card in result}
    if len(by_id) != len(result):
        raise ValueError('Duplicate LCVP card')
    for edit in json.loads(EDITS.read_text()):
        try:
            row = by_id[edit['id']]['rows'][edit['row']]
        except (KeyError, IndexError) as error:
            raise ValueError(f"{edit['id']}: reviewed note is missing") from error
        if row.get('contextNote') not in (edit['before'], edit['after']):
            raise ValueError(f"{edit['id']}: unreviewed guidance change")
        row['contextNote'] = edit[version]
    return result
