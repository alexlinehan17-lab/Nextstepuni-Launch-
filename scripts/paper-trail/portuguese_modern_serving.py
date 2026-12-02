#!/usr/bin/env python3
"""Build four source-reviewed Portuguese written maps, retaining legacy links."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKET = Path(__file__).with_name('portuguese-modern-serving')


def build_maps(root=ROOT):
    receipt = json.loads((PACKET / 'source.json').read_text())
    outputs = {}
    for pin in receipt['papers']:
        if pin['reviewStatus'] != 'accepted':
            raise ValueError(f"Original source review remains open: {pin['fileid']}")
        raw = (PACKET / pin['legacyFile']).read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin['legacySha256']:
            raise ValueError('Legacy identity evidence changed')
        legacy = json.loads(raw)
        parents = pin['legacyContainingQuestion']
        if [q['n'] for q in legacy['q']] != list(parents):
            raise ValueError('Unreviewed legacy question addresses')
        count = len(legacy['q'])
        if list(parents) != [str(i) for i in range(1, count + 1)]:
            raise ValueError('Expected consecutive shipped paragraph addresses')
        fileid, year = pin['fileid'], pin['year']
        topic = {
            'v': 1, 'paperFileid': fileid, 'schemeFileid': fileid,
            'component': legacy.get('component', ''), 'band': pin['schemeBand'],
            'copyright': '© State Examinations Commission',
            'maxCropPages': pin['maxCropPages'], 'q': copy.deepcopy(pin['questions']),
        }
        if [q['n'] for q in topic['q']] != ['1', '2', '3', '4', '5']:
            raise ValueError('Expected the five inspected printed questions')
        for q in topic['q']:
            q.update(mode='crop', conf=1)
        full = copy.deepcopy(topic)
        full['band'] = legacy['band']
        full['q'] = []
        for old in legacy['q']:
            containing = next(q for q in topic['q'] if q['n'] == parents[old['n']])
            q = copy.deepcopy(old)
            q.update(topicN=containing['n'], parentN=str(count + int(containing['n'])),
                     label=containing['label'], mode='crop', conf=1,
                     paperRegion=copy.deepcopy(containing['paperRegion']),
                     schemeRegion=copy.deepcopy(containing['region']))
            full['q'].append(q)
        for q in topic['q']:
            current = copy.deepcopy(q)
            current.update(topicN=q['n'], n=str(count + int(q['n'])))
            full['q'].append(current)
        anchors = copy.deepcopy(topic)
        anchors.update(paperOnly=1, schemeFileid='', band=pin['anchorBand'])
        for q in anchors['q']:
            q.update(mode='pagejump', conf=0, region=[])
        for path, data in [
            (f'scripts/paper-trail/answers/{year}/{fileid}.json', full),
            (f'public/paper-answers/{year}/{fileid}.json', full),
            (f'public/paper-topic-answers/{year}/{fileid}.json', topic),
            (f'public/paper-anchors/{year}/{fileid}.json', anchors),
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
    print('Portuguese: four reviewed written maps preserve all legacy links and expose five complete questions each')


if __name__ == '__main__':
    main()
