#!/usr/bin/env python3
"""Paper-only fallback anchors for Mandarin's six listening sections.

Each booklet prints one section on each of pages 4–9. Read every heading and
check it against the existing section-numbered answer map. This supplies a
complete hosted fallback without claiming to map any marking-scheme answer.
"""
import argparse
import json
from pathlib import Path
import re

from man_more import Docs
import man_text

ROOT = Path(__file__).resolve().parents[3]


def anchors(year, level):
    d = Docs(year, level)
    fileid = Path(d.paths['aural']).resolve().name
    rows = []
    for number in range(4, d.pages('aural') + 1):
        page = d.doc('aural')[number - 1]
        for row in man_text.page_rows(page, (year, level), number, 'A00', printed_only=True):
            text = ' '.join(g[2] for g in row['groups'])
            match = re.fullmatch(r'Section ([A-F])', text)
            if match:
                rows.append((match[1], number, row['y'] / page.rect.height))
    assert [r[0] for r in rows] == list('ABCDEF'), (year, level, rows)
    assert len({r[1] for r in rows}) == 6, (year, level, rows)
    old = json.loads((ROOT / 'scripts/paper-trail/answers' / str(year) / (fileid + '.json')).read_text())
    assert [r['n'] for r in old['q']] == list('123456')
    out = []
    for n, ((letter, page, y), before) in enumerate(zip(rows, old['q']), 1):
        assert before['pP'] == page and before['pY'][0] <= y <= before['pY'][0] + .04, (year, level, letter)
        out.append({'n': str(n), 'label': 'Section ' + letter, 'pP': page,
                    'pY': [before['pY'][0], 1], 'endP': page, 'endY': 1,
                    'region': [{'p': 1}], 'mode': 'pagejump', 'conf': .5})
    return {'v': 1, 'paperFileid': fileid, 'schemeFileid': '', 'component': 'A00',
            'band': [1, 1], 'copyright': '© State Examinations Commission', 'paperOnly': 1, 'q': out}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for year in range(2022, 2027):
        for level in ('hl', 'ol'):
            data = anchors(year, level)
            path = ROOT / 'public/paper-anchors' / str(year) / (data['paperFileid'] + '.json')
            text = json.dumps(data, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n'
            if args.check:
                assert path.read_text() == text, path
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
    print('Ten listening booklets: all six printed headings match their existing section maps.')


if __name__ == '__main__':
    main()
