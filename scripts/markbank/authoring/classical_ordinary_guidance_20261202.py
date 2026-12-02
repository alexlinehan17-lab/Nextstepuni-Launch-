#!/usr/bin/env python3
"""Append 22 separately priced Ordinary tasks from inspected original sources."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = 'b97f38aeadcc3ad3a0c44fd511a1e6e136caf9ad'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-ordinary-guidance-20261202'
SOURCE = ROOT / 'scripts/markbank/authoring/reviews/classical-studies-20261130/2026-ol'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'
FIGURES = 'components/MarkBank/figures-classical-studies.json'
GRID_KEY = 'classical-studies-2026-ol-q3a-goddess-grid'


def old(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


def norm(text):
    return ' '.join(text.split())


def build():
    subprocess.run(['python3', str(REVIEW / 'prepare-source.py'), '--check'], cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    for manifest, image_key in [('regions.json', 'reviewPath'), ('full-pages.json', 'imagePath')]:
        for item in json.loads((REVIEW / manifest).read_text()):
            assert item['visuallyChecked'] is True
            assert hashlib.sha256((ROOT / item['sourcePath']).read_bytes()).hexdigest() == item['sourceSha256']
            assert hashlib.sha256((ROOT / item[image_key]).read_bytes()).hexdigest() == item['imageSha256']
    sources = json.loads((SOURCE / 'sources.json').read_text())
    regions = {item['key']: item for item in json.loads((REVIEW / 'regions.json').read_text())}
    pages = {role: json.loads((SOURCE / f'{role}-pages.json').read_text()) for role in ['paper', 'scheme']}
    zero = norm(pages['scheme'][6]['text'].split('General Information:', 1)[1].split('Section A:', 1)[0].strip().removeprefix('- '))
    assert zero == '0 marks given if an answer is not attempted or not valid according to marking scheme.'
    cards, records = [], []
    for task in json.loads((REVIEW / 'task-specs.json').read_text()):
        key = task['key']
        q = int(re.search(r'\d+', key)[0])
        source_regions = [regions[k] for k in task['sourceKeys']]
        role = source_regions[0]['role']
        assert all(r['role'] == role for r in source_regions)
        source = next(s for s in sources if s['role'] == role)
        row = {'id': 'response', 'kind': 'criterion', 'verbatim': task['descriptor'],
               'marks': task['totalMarks'], 'permittedMarks': task['permittedMarks'],
               'contextNote': '\n'.join([*task['bands'], zero])}
        if key == 'q3a':
            row['id'] = 'grid'
            row['parts'] = [{'id': field, 'verbatim': label, 'marks': 2, 'permittedMarks': [0, 2]}
                            for field, label in [('name', 'Name of Roman Goddess'),
                                                 ('domain', 'Domain (goddess of...)'), ('symbol', 'Symbol')]]
        elif key == 'q8c':
            row['id'] = 'facts'
            row['parts'] = [{'id': f'fact-{n}', 'verbatim': f'Fact {n}', 'marks': 3,
                             'permittedMarks': [0, 3]} for n in range(1, 5)]
        label = 'PRINTED QUESTION'
        if role == 'illustrations':
            letters = ''.join(k.removeprefix('images-').removeprefix('image-') for k in task['sourceKeys']).upper()
            label = ('Image ' if len(letters) == 1 else 'Images ') + ' and '.join(letters)
        kind = 'source-illustration' if role == 'illustrations' else 'source-question'
        if key == 'q10a':
            label, kind = 'OFFICIAL EXTRACT', 'source-text'
        card = {'id': task['id'], 'subjectId': 'classical-studies', 'level': 'ordinary',
                'year': 2026, 'section': 'A', 'topicId': task['topicId'],
                'conceptId': concept_for(task['questionText']), 'questionRef': f'2026 OL Q{q}({key[-1]})',
                'questionText': task['questionText'], 'tariffModel': {'kind': 'fixed'},
                'totalMarks': task['totalMarks'], 'coversAsks': 1, 'rows': [row],
                'sourceMaterial': {'kind': kind, 'label': label, 'title': label,
                    'pages': [r['pdfPage'] for r in source_regions], 'regions': [r['region'] for r in source_regions],
                    'sourceFileid': source['officialFileid'].removesuffix('.pdf'),
                    'attribution': source_regions[0]['attribution'],
                    'presentationNote': 'The original printed material required for this question.'}}
        if task['stem']:
            card['stem'] = task['stem']
        if key == 'q3a':
            card['questionFigureKey'] = GRID_KEY
            card['questionFigureIncludesPrompt'] = True
        if key == 'q5c':
            original = norm(pages['paper'][6]['text'])
            for sentence in card['stem'].split('\n')[1:]:
                assert sentence in original
        if key == 'q6c':
            original = norm(pages['paper'][7]['text'])
            assert 'Euripides’ Medea or Sophocles’ Philoctetes' in original
            assert 'your favourite scene from the play.' in original
        selection = 'No finite choice; answer the one complete printed task.'
        if key == 'q3c':
            selection = 'The three suggested headings are illustrative, not independently priced or a finite choice.'
        elif key == 'q9b':
            selection = 'Choose one of two printed alternatives; same guidance and canonical topic, so retain both on one card.'
        elif key in ['q6b', 'q6c', 'q10a', 'q10b', 'q10c']:
            selection = 'Open work/source choice or and/or remains one complete task; no combination expansion.'
        records.append({**task, 'generalZeroPdfPage': 7, 'generalZeroRule': zero,
                        'sourceRegions': source_regions, 'selection': selection,
                        'assessment': 'Three separately priced grid fields.' if key == 'q3a' else
                        'Four independently priced valid facts; no invented examples.' if key == 'q8c' else
                        'Whole-response criterion; every permitted award is printed in its scheme entry, plus the printed general zero.',
                        'necessaryContext': task['stem'],
                        'section11': 'Exact own task, scheme entry and required source only; neighbouring assessed asks excluded.'})
        cards.append(card)
    assert len(cards) == 22 and sum(c['totalMarks'] for c in cards) == 225
    return cards, {'base': BASE, 'sources': sources, 'cards': records}


def grid_figure(write):
    region = next(r for r in json.loads((REVIEW / 'regions.json').read_text()) if r['key'] == 'q3a-grid')
    data = (ROOT / region['reviewPath']).read_bytes()
    assert region['visuallyChecked'] and hashlib.sha256(data).hexdigest() == region['imageSha256']
    record = {'src': f'/exam-figures/classical-studies/{GRID_KEY}.png', 'md5': hashlib.md5(data).hexdigest(),
              'alt': 'Question 3(a). Complete the grid below with information about the goddess of the temple in Image D. '
                     'Three columns: Name of Roman Goddess; Domain (goddess of...); Symbol. One blank answer row.',
              'attribution': region['attribution']}
    before = json.loads(old(FIGURES))
    assert GRID_KEY not in before
    after = {**before, GRID_KEY: record}
    target = ROOT / 'public' / record['src'].lstrip('/')
    if write:
        assert json.loads((ROOT / FIGURES).read_text()) in [before, after]
        assert not target.exists() or target.read_bytes() == data
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        (ROOT / FIGURES).write_text(json.dumps(after, ensure_ascii=False, indent=2) + '\n')
    assert json.loads((ROOT / FIGURES).read_text()) == after and target.read_bytes() == data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    cards, records = build()
    before_text = old(MANIFEST)
    before = json.loads(before_text)
    assert len(before) == 523 and not ({c['id'] for c in cards} & {c['id'] for c in before})
    original_filings = json.loads(old(FILINGS))
    filings = json.loads(old(FILINGS))
    for task in records['cards']:
        filings['asks'][task['id']] = [[task['heading']], 'x']
    grid_figure(args.write)
    if args.write:
        assert json.loads((ROOT / MANIFEST).read_text()) in [before, before + cards]
        assert json.loads((ROOT / FILINGS).read_text()) in [original_filings, filings]
        suffix = json.dumps(cards, ensure_ascii=False, indent=2)[1:-1].strip('\n')
        (ROOT / MANIFEST).write_text(before_text.rstrip()[:-1].rstrip() + ',\n' + suffix + '\n]\n')
        (ROOT / FILINGS).write_text(json.dumps(filings, ensure_ascii=False, separators=(',', ':')) + '\n')
        (REVIEW / 'cards.json').write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
        (REVIEW / 'source-records.json').write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n')
    assert json.loads((ROOT / MANIFEST).read_text()) == before + cards
    assert json.loads((ROOT / FILINGS).read_text()) == filings
    print('22 complete Ordinary tasks / 225 marks; all 523 previous full authored objects and filings unchanged.')


if __name__ == '__main__':
    main()
