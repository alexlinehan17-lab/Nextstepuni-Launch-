"""Check published task identity and boundaries against source-reviewed targets.

This supplements the printed-part ledger. It covers the thirteen older sittings
with 560 paper-counted asks, not the whole subject. It does not verify answers,
headings, recordings or source completeness; those have separate evidence.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

FIELDS = ('id', 'subjectId', 'year', 'level', 'conceptId', 'questionRef',
          'questionText', 'totalMarks', 'paperFileid')


def check(cards, expected, sittings):
    by_id = defaultdict(list)
    for card in cards:
        by_id[card['id']].append(card)
    scope = {(s['year'], s['level']) for s in sittings}
    short = {'higher': 'hl', 'ordinary': 'ol'}
    expected_ids = {row['id'] for row in expected}
    assert len(expected_ids) == len(expected)
    covered, gaps = [], []
    for row in expected:
        matches = by_id.get(row['id'], [])
        reasons = []
        if len(matches) != 1:
            reasons.append({'kind': 'missing' if not matches else 'duplicate', 'matches': len(matches)})
        else:
            for field in FIELDS:
                if row['expected'][field] != matches[0].get(field):
                    reasons.append({'kind': 'field-mismatch', 'field': field,
                                    'expected': row['expected'][field], 'actual': matches[0].get(field)})
        result = {'id': row['id'], 'asks': row['asks'], 'year': row['expected']['year'],
                  'level': short[row['expected']['level']]}
        if reasons:
            gaps.append({**result, 'reasons': reasons})
        else:
            covered.append(result)
    orphans = [c['id'] for c in cards if (c['year'], short.get(c['level'])) in scope and c['id'] not in expected_ids]
    duplicates = [cid for cid, matches in by_id.items() if len(matches) != 1]
    per_sitting = []
    for s in sittings:
        selected = lambda x: (x['year'], x['level']) == (s['year'], s['level'])
        rows = [r for r in expected if (r['expected']['year'], short[r['expected']['level']]) == (s['year'], s['level'])]
        assert sum(r['asks'] for r in rows) == s['asksCountedFromPapers']
        count = sum(r['asks'] for r in covered if selected(r))
        per_sitting.append({'year': s['year'], 'level': s['level'], 'countedAsks': s['asksCountedFromPapers'],
                            'coveredAsks': count, 'openAsks': s['asksCountedFromPapers'] - count})
    total = sum(s['asksCountedFromPapers'] for s in sittings)
    count = sum(r['asks'] for r in covered)
    return {'countedAsks': total, 'coveredAsks': count, 'openAsks': total - count,
            'expectedCards': len(expected), 'coveredCards': len(covered), 'gapCards': len(gaps),
            'gaps': gaps, 'orphans': orphans, 'duplicates': duplicates, 'sittings': per_sitting,
            'scope': 'Thirteen source-reviewed older sittings only; task identity and boundaries, not answer/heading/recording or whole-subject completion.'}


if __name__ == '__main__':
    cards, binding, output = map(Path, sys.argv[1:])
    b = json.loads(binding.read_text())
    result = check(json.loads(cards.read_text()), b['tasks'], b['sittings'])
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ['countedAsks', 'coveredAsks', 'openAsks', 'gapCards']}))
    raise SystemExit(1 if result['openAsks'] or result['orphans'] or result['duplicates'] else 0)
