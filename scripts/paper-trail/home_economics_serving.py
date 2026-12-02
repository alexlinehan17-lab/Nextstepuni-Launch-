#!/usr/bin/env python3
"""Keep the 2012 Ordinary full-paper links distinct from Atlas numbering."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILE = 'LC098GLP000EV.pdf.json'
PACKET = Path(__file__).with_name('home-economics-serving')


def build_maps(root=ROOT):
    receipt = json.loads((PACKET / 'source.json').read_text())
    old_raw = (PACKET / '2012-ordinary-legacy.json').read_bytes()
    source_raw = (root / 'scripts/paper-trail/answers/2012' / FILE).read_bytes()
    if hashlib.sha256(old_raw).hexdigest() != receipt['legacySha256']:
        raise ValueError('Legacy full-paper identity evidence changed')
    if hashlib.sha256(source_raw).hexdigest() != receipt['reviewedMapSha256']:
        raise ValueError('Reviewed Atlas source changed: review and update its source pin first')
    old, source = json.loads(old_raw), json.loads(source_raw)
    identities = {q['label']: q['n'] for q in old['q']}
    identities.update({label: n for n, label in receipt['addedIdentities'].items()})
    if len(identities) != 20 or {q['label'] for q in source['q']} != set(identities):
        raise ValueError('A reviewed question is missing or duplicated')
    full = copy.deepcopy(source)
    for q in full['q']:
        q['topicN'] = q['n']
        q['n'] = identities[q['label']]
    full['q'].sort(key=lambda q: int(q['n']))
    if [q['n'] for q in full['q'][:18]] != [q['n'] for q in old['q']]:
        raise ValueError('Legacy full-paper order changed')
    for previous, current in zip(old['q'], full['q']):
        if (previous['label'], previous['pP']) != (current['label'], current['pP']):
            raise ValueError('Legacy question identity changed')
    return {
        root / 'public/paper-answers/2012' / FILE: json.dumps(full, ensure_ascii=False, indent=2) + '\n',
        root / 'public/paper-topic-answers/2012' / FILE: source_raw.decode(),
    }


def write_maps(root=ROOT):
    for path, data in build_maps(root).items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.check:
        for path, expected in build_maps().items():
            if not path.exists() or path.read_text() != expected:
                raise SystemExit(f'STALE: {path}')
    else:
        write_maps()
    print('Home Economics: 18 legacy full-paper links retained, 2 added; all 20 Atlas identities retained')


if __name__ == '__main__':
    main()
