#!/usr/bin/env python3
"""Append the four remaining 2026 Higher Section A tasks at published boundaries."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = 'b74642364d87d06cc7142f246db00670fc2babcf'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-section-a-20261202'
SOURCE = ROOT / 'scripts/markbank/authoring/reviews/classical-studies-20261130/2026-hl'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'


def old(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


def norm(text):
    return ' '.join(text.split())


def build():
    sources = json.loads((SOURCE / 'sources.json').read_text())
    for source in sources:
        assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
    pages = json.loads((SOURCE / 'paper-pages.json').read_text())
    schemes = json.loads((SOURCE / 'scheme-pages.json').read_text())
    zero = norm(schemes[6]['text'].split('General Information:', 1)[1].split('Question 1.', 1)[0].strip().removeprefix('- '))
    assert zero == '0 marks given if an answer is not attempted or not valid according to marking scheme.'
    regions = json.loads((REVIEW / 'regions.json').read_text())
    region_map = {r['key'].removeprefix('classical-studies-2026-hl-'): r for r in regions}
    for region in regions:
        assert region['visuallyChecked'] is True
        assert hashlib.sha256((ROOT / region['sourcePath']).read_bytes()).hexdigest() == region['sourceSha256']
        assert hashlib.sha256((ROOT / region['reviewPath']).read_bytes()).hexdigest() == region['imageSha256']
    headings = ['Extract A: Alexander the Great by Plutarch', 'Extract B: Julius Caesar by Plutarch']
    lead = pages[9]['text'].split('(20 marks)', 1)[1].split('(a)', 1)[0].strip()
    instruction, a = lead.split(headings[0], 1)
    a, b = a.split(headings[1], 1)
    assert instruction.count('\uf0fc') == 1
    instruction = instruction.replace('\uf0fc', '✓')
    stem = '\n\n'.join([norm(instruction), headings[0] + ' ☐', norm(a), headings[1] + ' ☐', norm(b)])
    assert stem.endswith('the empire.') and 'where he might win honour.' in stem
    q7 = pages[8]['text'].split('Briefly discuss', 1)[1].split('\n  1.', 1)[0]
    q7 = 'Briefly discuss' + q7
    q7 = '\n'.join(norm(line) for line in q7.splitlines() if line.strip())
    assert q7.count('•') == 2 and q7.endswith('Mark Antony; Brutus; Cleopatra.')
    questions = {
        'q7': q7,
        'q8a': norm(pages[9]['text'].split('(a)', 1)[1].split('Leaving Certificate Examination', 1)[0]),
        'q8b': norm(pages[10]['text'].split('(b)', 1)[1].split('(c)', 1)[0]),
        'q8c': norm(pages[10]['text'].split('(c)', 1)[1].split('Leaving Certificate Examination', 1)[0]),
    }
    entries = {'q7': schemes[8]['text'].split('Question 7.  20 marks', 1)[1].split('Question 8.', 1)[0]}
    q8 = schemes[8]['text'].split('Question 8.  20 marks', 1)[1]
    for part in 'abc':
        entry = q8.split(f'({part})', 1)[1]
        entries['q8' + part] = re.split(r'\([abc]\)', entry, maxsplit=1)[0]
    cards, records = [], []
    specs = [('q7', 20, list(range(21)), '2-2', 'q7-question'),
             ('q8a', 7, [0, 2, 4, 7], '2-2', 'q8-passages'),
             ('q8b', 1, [0, 1], '2-4', 'q8b-question'),
             ('q8c', 12, list(range(13)), '2-4', 'q8-passages')]
    for key, maximum, permitted, topic, region_key in specs:
        lines = [line.strip() for line in entries[key].splitlines() if line.strip()]
        if lines[-1] == '7':
            lines.pop()
        bands = []
        for line in lines:
            if re.match(r'^\d+(?:\s*-\s*\d+)? marks?(?:[:,]| each)', line):
                bands.append(line)
            else:
                assert bands
                bands[-1] += ' ' + line
        descriptor = bands[0] if key == 'q7' else re.sub(r'^\d+ marks?: ', '', bands[0], count=1)
        row = {'id': 'responses' if key == 'q7' else 'r-1', 'kind': 'criterion', 'verbatim': descriptor,
               'marks': maximum, 'permittedMarks': permitted, 'contextNote': '\n'.join([*bands[1:], zero])}
        if key == 'q7':
            assert descriptor == '10 marks each, choose any two. A detailed analysis of their impact on Alexander or Caesar.'
            row['parts'] = [{'id': f'person-{i}', 'verbatim': f'Person {i}', 'marks': 10,
                             'permittedMarks': list(range(11))} for i in [1, 2]]
        region = region_map[region_key]
        ref = 'Q7' if key == 'q7' else f'Q8({key[-1]})'
        card = {'id': f'clas-2026-hl-{key}', 'subjectId': 'classical-studies', 'level': 'higher',
                'year': 2026, 'section': 'A', 'topicId': f'classical-studies-{topic}',
                'conceptId': concept_for(questions[key]), 'questionRef': f'2026 HL {ref}',
                'questionText': questions[key], 'tariffModel': {'kind': 'fixed'},
                'totalMarks': maximum, 'rows': [row], 'coversAsks': 1}
        if key in ['q8a', 'q8c']:
            card['stem'] = stem
            if key == 'q8c':
                card['stem'] += '\n\nContext from part (b):\nanother ancient author from your study of Alexander or Caesar.'
        elif key == 'q8b':
            card['stem'] = '\n\n'.join(headings)
        passage = region_key == 'q8-passages'
        card['sourceMaterial'] = {'kind': 'source-text' if passage else 'source-question',
            'label': 'EXTRACTS A AND B' if passage else 'PRINTED QUESTION',
            'title': 'Extracts A and B' if passage else 'The printed question',
            'pages': [region['pdfPage']], 'regions': [region['region']],
            'sourceFileid': 'LC008ALP000EV', 'attribution': region['attribution'],
            'presentationNote': 'The complete original extracts and printed choice.' if passage else 'The original printed question.'}
        cards.append(card)
        records.append({'id': card['id'], 'paperPdfPage': 9 if key == 'q7' else 10 if key == 'q8a' else 11,
                        'schemePdfPage': 9, 'questionText': questions[key], 'completePublishedEntry': '\n'.join(bands),
                        'generalZeroRule': zero, 'permittedMarks': permitted, 'topicId': card['topicId'],
                        'heading': 'classical-studies-higher-power-and-identity', 'sourceRegion': region['key'],
                        'dependency': {
                            'q7': 'All six named choices retained. TV/film stills G/H are illustrative, not evidence requested by this influence question; source paper/Paper X inspected and both omitted with their leads.',
                            'q8a': 'Both complete same-topic/same-grid extracts, exact introductions and printed choice retained. No sibling ask.',
                            'q8b': 'Both original Plutarch headings supply the necessary another-author reference; whole passages and sibling asks not required.',
                            'q8c': 'Both complete extracts plus neutral prior-part fact; no copied part (b) question or part (a) ask.',
                        }[key],
                        'selection': 'One choose-two-of-six card, exactly two 10-mark response slots.' if key == 'q7' else 'Same-grid/same-topic choice remains one task; no author/character expansion.',
                        'glyphMapping': 'Printed check mark U+F0FC mapped to ✓; two drawn empty boxes represented as ☐ beside their exact headings, verified on paper10 and final crop.' if passage else None,
                        'filing': 'Canonical 2026 Characterisation for influence/character; Prescribed Literary Sources for source naming/comparison; existing Power and Identity Atlas crosswalk.'})
    assert len(cards) == 4 and sum(c['totalMarks'] for c in cards) == 40
    return cards, {'base': BASE, 'sources': sources, 'cards': records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    cards, record = build()
    before_text = old(MANIFEST)
    before = json.loads(before_text)
    assert len(before) == 537 and not ({c['id'] for c in cards} & {c['id'] for c in before})
    filing = json.loads(old(FILINGS))
    for item in record['cards']:
        filing['asks'][item['id']] = [[item['heading']], 'x']
    if args.write:
        assert json.loads((ROOT / MANIFEST).read_text()) in [before, before + cards], 'Unrelated authored change'
        assert json.loads((ROOT / FILINGS).read_text()) in [json.loads(old(FILINGS)), filing], 'Unrelated filing change'
        suffix = json.dumps(cards, ensure_ascii=False, indent=2)[1:-1].strip('\n')
        (ROOT / MANIFEST).write_text(before_text.rstrip()[:-1].rstrip() + ',\n' + suffix + '\n]\n')
        (ROOT / FILINGS).write_text(json.dumps(filing, ensure_ascii=False, separators=(',', ':')) + '\n')
        (REVIEW / 'cards.json').write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
        (REVIEW / 'source-records.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    assert json.loads((ROOT / MANIFEST).read_text()) == before + cards
    assert json.loads((ROOT / FILINGS).read_text()) == filing
    print('Four remaining Higher Section A tasks, 40 published marks; all 537 prior authored objects unchanged.')


if __name__ == '__main__':
    main()
