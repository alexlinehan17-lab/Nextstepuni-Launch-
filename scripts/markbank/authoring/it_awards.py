"""Printed exceptions to the Italian reading and listening row grammar.

The general parser treats multiple listed answers as alternatives. These
sittings also price shorter answers, or require several details together.
Reviewed against the indicated pages of each card's marking scheme.
"""
import json
from pathlib import Path

_RULES = json.loads(Path(__file__).with_name('it-row-awards.json').read_text(encoding='utf-8'))


def apply_awards(card):
    key = card['id']
    if key in _RULES['details']:
        # These replace a single all-or-nothing menu, often with two parts.
        assert len(card['rows']) == 1 and card['rows'][0]['kind'] == 'anyN', key
        from copy import deepcopy
        card['rows'] = deepcopy(_RULES['details'][key])
    elif key in _RULES['shorter']:
        # A partial alternative to a whole response can't be added to its
        # component parts. Offer only the reachable totals on that response.
        rows = card['rows']
        rules = _RULES['shorter'][key]
        sources = {r['from'] for r in rules}
        notes = {i: rows[i].pop('contextNote') for i in sources}
        for rule in reversed(rules):
            start = rule['start']
            prices = rule['prices']
            group = rows[start:start + len(prices)]
            assert all(r['kind'] == 'point' for r in group), key
            assert [r['marks'] for r in group] == prices, key
            assert rule['steps'][-1] == sum(prices), key
            row = group[0].copy()
            if len(prices) > 1:
                assert all(r['verbatim'] in rule['verbatim'] for r in group), key
                row['verbatim'] = rule['verbatim']
                row['marks'] = sum(prices)
            row.update(kind='criterion', permittedMarks=rule['steps'],
                       contextNote=rule.get('note', notes[rule['from']]))
            rows[start:start + len(prices)] = [row]
