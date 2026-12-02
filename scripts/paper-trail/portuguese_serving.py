#!/usr/bin/env python3
"""Build reviewed 2022 Ordinary written answers without renumbering old links."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKET = Path(__file__).with_name('portuguese-serving')


def build_maps(root=ROOT):
    receipt = json.loads((PACKET / 'source.json').read_text())
    outputs = {}
    for pin in receipt['papers']:
        if pin['reviewStatus'] != 'accepted':
            raise ValueError(f"Original source review remains open: {pin['fileid']}")
        fileid = pin['fileid']
        raw = (PACKET / f'{fileid}.legacy.json').read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin['legacySha256']:
            raise ValueError('Legacy identity evidence changed')
        legacy = json.loads(raw)
        if [q['n'] for q in legacy['q']] != [str(i) for i in range(1, 7)]:
            raise ValueError('Expected the six shipped paragraph addresses')
        topic = {
            'v': 1, 'paperFileid': fileid, 'schemeFileid': fileid,
            'component': '', 'band': [2, 17],
            'copyright': '© State Examinations Commission',
            'maxCropPages': 4, 'q': [],
        }
        for definition in receipt['questionRegions']:
            q = {key: copy.deepcopy(definition[key]) for key in ['label', 'pP', 'pY', 'paperRegion']}
            q.update(n=definition['topicN'], mode='crop', conf=1,
                     region=[{'p': p, 'r': [0, 0, 1, 1]} for p in definition['schemePages']])
            if definition.get('schemeNote'):
                q['schemeNote'] = definition['schemeNote']
            topic['q'].append(q)
        full = copy.deepcopy(topic)
        full['q'] = []
        full['band'] = legacy['band']
        # Old n=1..5 identify paragraphs in Text 1; n=6 identifies a paragraph
        # in Text 2. Keep their exact paper and region identities. The additive
        # audited fields give each link its complete containing question and
        # correct written scheme. They must not be printed-question anchors.
        for old in legacy['q']:
            containing = topic['q'][0 if int(old['n']) <= 5 else 1]
            q = copy.deepcopy(old)
            q.update(topicN=containing['n'], parentN=str(int(containing['n']) + 6),
                     label=containing['label'], mode='crop', conf=1,
                     paperRegion=copy.deepcopy(containing['paperRegion']),
                     schemeRegion=copy.deepcopy(containing['region']))
            full['q'].append(q)
        for q in topic['q']:
            current = copy.deepcopy(q)
            current.update(topicN=q['n'], n=str(int(q['n']) + 6))
            full['q'].append(current)
        anchors = copy.deepcopy(topic)
        anchors['paperOnly'] = 1
        anchors['schemeFileid'] = ''
        anchors['band'] = [1, 17]
        for q in anchors['q']:
            q.update(mode='pagejump', conf=0)
            q['region'] = []
            q.pop('schemeNote', None)
        for path, data in [
            (f'scripts/paper-trail/answers/2022/{fileid}.json', full),
            (f'public/paper-answers/2022/{fileid}.json', full),
            (f'public/paper-topic-answers/2022/{fileid}.json', topic),
            (f'public/paper-anchors/2022/{fileid}.json', anchors),
        ]:
            outputs[root / path] = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    for relative, expected in receipt['preservedFilesSha256'].items():
        if hashlib.sha256((root / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f'Unrelated authored/deck/topic content changed: {relative}')
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for path, expected in build_maps().items():
        if args.check:
            if not path.exists() or path.read_text() != expected:
                raise SystemExit(f'STALE: {path}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected)
    print('Portuguese: both versions retain six legacy links and expose five complete written questions')


if __name__ == '__main__':
    main()
