#!/usr/bin/env python3
"""Lift the eight complete 2026 Ordinary Section B assessment tasks."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = 'b8aa01179a7440b979a24aabbbc27999d7fb0b53'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-ordinary-extended-20261202'
SOURCE = ROOT / 'scripts/markbank/authoring/reviews/classical-studies-20261130/2026-ol'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'


def old(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


def norm(text):
    return ' '.join(text.split())


def paragraphs(text):
    """Preserve published paragraphs/list boundaries while removing PDF wraps."""
    text = re.sub(r'(?m)^\s*\d+\s*$', '', text).strip()
    text = re.sub(r'(?m)^\s*(?=•|(?:\d+(?:-\d+)? marks?\b))', '\n\n', text)
    return '\n\n'.join(norm(p) for p in re.split(r'\n\s*\n', text) if norm(p))


def build():
    # Refuse stale/mutated transcripts even when the pinned PDF remains present.
    sources = json.loads((SOURCE / 'sources.json').read_text())
    for filename in ['sources.json', 'paper-pages.json', 'scheme-pages.json', 'reading.json']:
        path = str((SOURCE / filename).relative_to(ROOT))
        assert (SOURCE / filename).read_text() == old(path), path
    for source in sources:
        assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
    for name, image_key in [('regions.json', 'reviewPath'), ('full-pages.json', 'imagePath')]:
        for item in json.loads((REVIEW / name).read_text()):
            assert item['visuallyChecked'] is True
            assert hashlib.sha256((ROOT / item['sourcePath']).read_bytes()).hexdigest() == item['sourceSha256']
            assert hashlib.sha256((ROOT / item[image_key]).read_bytes()).hexdigest() == item['imageSha256']
    regions = {r['key']: r for r in json.loads((REVIEW / 'regions.json').read_text())}
    pages = {role: json.loads((SOURCE / f'{role}-pages.json').read_text()) for role in ['paper', 'scheme']}
    paper = pages['paper'][14]['text']
    raw_stem = re.split(r'(?m)^\s*\(a\)\s+', paper, maxsplit=1)[1].split('(i)', 1)[0].strip()
    stem = paragraphs(raw_stem)
    assert stem.startswith('Read the statements below and answer the questions which follow.')
    assert 'and (b)' not in stem and '(a)' not in stem
    q11ai = norm(paper.split('(i)', 1)[1].split('(ii)', 1)[0])
    q11aii = norm(paper.split('(ii)', 1)[1].split('Leaving Certificate', 1)[0])
    q11b_raw = pages['paper'][15]['text'].split('(b)', 1)[1].split('Optional Planning Space:', 1)[0]
    parts = re.split(r'\((i{1,3})\)\s+', q11b_raw)
    assert len(parts) == 7 and [parts[i] for i in [1, 3, 5]] == ['i', 'ii', 'iii']
    q11b = norm(parts[0])
    for index in [1, 3, 5]:
        body = re.sub(r'\s+OR\s*$', '', parts[index + 1]).strip()
        question, guidance = body.split('Examples of points may include:', 1)
        q11b += '\n\n' + ('' if index == 1 else 'OR\n\n') + f'({parts[index]}) ' + norm(question)
        q11b += '\n\nExamples of points may include: ' + norm(guidance)
    zero = norm(pages['scheme'][6]['text'].split('General Information:', 1)[1].split('Section A:', 1)[0].strip().removeprefix('- '))
    assert zero == '0 marks given if an answer is not attempted or not valid according to marking scheme.'
    local = pages['scheme'][10]['text']
    ai = local.split('(i)', 1)[1].split('(ii)', 1)[0]
    aii = local.split('(ii)', 1)[1].split('(b)', 1)[0]

    def scalar(entry, marks, allowed):
        lines = paragraphs(entry).split('\n\n')
        assert lines[0].startswith(f'{marks} marks ')
        descriptor = re.sub(r'^\d+ marks\s+', '', lines[0])
        return [{'id': 'response', 'kind': 'criterion', 'verbatim': descriptor,
                 'marks': marks, 'permittedMarks': allowed, 'contextNote': '\n'.join([*lines[1:], zero])}]

    def essay_rows(page, development, quality, two_units=False):
        allocation = page.split('Development of Material (', 1)[0]
        dev_label = 'Development of material required to fully answer the question'
        quality_label = 'Overall quality of the answer'
        assert f'{dev_label} ({development} marks)' in norm(allocation)
        assert f'{quality_label} ({quality} marks)' in norm(allocation)
        dev = page.split(f'Development of Material ({development} marks)', 1)[1].split(f'Overall Quality ({quality} marks)', 1)[0]
        qual = page.split(f'Overall Quality ({quality} marks)', 1)[1]
        allowed = sorted({a + b for a in [0, 4, 7, 10] for b in [0, 4, 7, 10]}) if two_units else list(range(31))
        rows = [{'id': 'development', 'kind': 'criterion', 'verbatim': dev_label,
                 'marks': development, 'permittedMarks': allowed, 'contextNote': paragraphs(dev) + '\n\n' + zero},
                {'id': 'quality', 'kind': 'criterion', 'verbatim': quality_label,
                 'marks': quality, 'permittedMarks': list(range(quality + 1)),
                 'contextNote': paragraphs(qual) + '\n\n' + zero}]
        if two_units:
            assert 'Two units of development, 10 marks each' in norm(dev)
            rows[0]['parts'] = [{'id': f'unit-{n}', 'verbatim': f'Unit of development {n}',
                                'marks': 10, 'permittedMarks': [0, 4, 7, 10]} for n in [1, 2]]
        else:
            # A total for development, not one compulsory two/three/four-unit
            # structure. Every integer is obtainable from the printed1..15
            # per-unit bands within30; do not attach invented fixed unit shares.
            assert 'Indicative structure of units: (15 + 15), (10+10+10), (8+8+7+7)' in norm(dev)
            assert sorted({a + b for a in range(16) for b in range(16)}) == allowed
        return rows

    specs = [
        ('q11ai', 'Q11(a)(i)', q11ai, 15, 12, '0-0', 'world-of-heroes', scalar(ai, 12, [0, 6, 10, 12]), stem),
        ('q11aii', 'Q11(a)(ii)', q11aii, 15, 8, '0-0', 'world-of-heroes', scalar(aii, 8, [0, 4, 8]), stem),
        ('q11b', 'Q11(b)', q11b, 16, 30, '0-2', 'world-of-heroes', essay_rows(local, 20, 10, True), None),
    ]
    topics = {12: ('2-1', 'power-and-identity'), 13: ('3-1', 'temples'),
              14: ('1-2', 'greek-drama'), 15: ('3-3', 'philosophy'), 16: ('3-2', 'funerary-practices')}
    for q, (topic, heading) in topics.items():
        text = re.split(rf'Question {q}\s+\(50 marks\)', pages['paper'][18]['text'], maxsplit=1)[1]
        text = re.split(r'\n\s*OR\s*\n|Leaving Certificate', text, maxsplit=1)[0].strip()
        question = paragraphs(text) if q == 12 else norm(text)
        specs.append((f'q{q}', f'Q{q}', question, 19, 50, topic, heading,
                      essay_rows(pages['scheme'][11]['text'], 30, 20), None))
    cards, records = [], []
    for key, address, question, pp, marks, topic, heading, rows, context in specs:
        region = regions[key + '-question']
        card = {'id': 'clas-2026-ol-' + key, 'subjectId': 'classical-studies', 'level': 'ordinary',
                'year': 2026, 'section': 'B', 'topicId': 'classical-studies-' + topic,
                'conceptId': concept_for(question), 'questionRef': '2026 OL ' + address,
                'questionText': question, 'tariffModel': {'kind': 'fixed'}, 'totalMarks': marks,
                'coversAsks': 1, 'rows': rows,
                'sourceMaterial': {'kind': 'source-question', 'label': 'PRINTED QUESTION',
                    'title': 'The printed question', 'pages': [pp], 'regions': [region['region']],
                    'sourceFileid': 'LC008GLP000EV', 'attribution': region['attribution'],
                    'presentationNote': 'The original printed question and its required context.'}}
        if context:
            card['stem'] = context
        selection = ('One choose-one question with all three original options and every illustrative prompt; all share the World of Heroes narrative topic and exact20+10 guide. No character combinations.' if key == 'q11b' else
                     'Open character/work/evidence/event choice, and/or or illustrative headings; no finite combination expansion. Q12–16 are separate alternatives with distinct canonical topics and their own50-mark task.')
        records.append({'id': card['id'], 'questionText': question, 'stem': context,
            'paperPdfPage': pp, 'schemePdfPage': 11 if key.startswith('q11') else 12,
            'generalZeroPdfPage': 7, 'topicId': card['topicId'], 'heading': 'classical-studies-ordinary-' + heading,
            'selection': selection, 'assessmentRows': rows, 'boundary': region,
            'section11': 'Own complete task and necessary shared statements only; no neighbouring assessed ask or other essay alternative.'})
        cards.append(card)
    assert len(cards) == 8 and sum(c['totalMarks'] for c in cards) == 300
    return cards, {'base': BASE, 'sources': sources, 'cards': records,
                   'assessment': 'Q11=12+8+30, with30 split into two independently priced10 units and quality10. Q12–16 retain development30 plus quality20; flexible indicative unit structures are never fixed shares.',
                   'sourceTypography': 'The source prints11bii twice in its introductory common-guide applicability list. The original source evidence preserves it; operative complete development/quality guidance is used without rewriting that source list.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    cards, records = build()
    before_text = old(MANIFEST)
    before = json.loads(before_text)
    assert len(before) == 545 and not ({c['id'] for c in cards} & {c['id'] for c in before})
    original_filings = json.loads(old(FILINGS))
    filings = json.loads(old(FILINGS))
    for task in records['cards']:
        filings['asks'][task['id']] = [[task['heading']], 'x']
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
    print('Eight complete Ordinary Section B tasks; all545 prior full authored objects and filings unchanged.')


if __name__ == '__main__':
    main()
