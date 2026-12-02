#!/usr/bin/env python3
"""Append eleven source-bounded 2026 Higher responses to the reviewed four-card draft."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = 'd4b9b50b5a86ce0f38a7b68ec0a4d98e5ce2bb85'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-responses-20261202'
SOURCE = ROOT / 'scripts/markbank/authoring/reviews/classical-studies-20261130/2026-hl'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'
FIGURES = 'components/MarkBank/figures-classical-studies.json'
SPECS = [
    (3, 'c', 5, 8, 14, list(range(15)), '3-0', 'mythology', 'q3c-question'),
    (4, 'b', 6, 8, 18, list(range(19)), '0-3', 'world-of-heroes', 'q4-passage'),
    (5, 'a', 7, 8, 12, list(range(13)), '1-2', 'greek-drama', 'paper-x-p04-images-de'),
    (5, 'b', 7, 8, 8, [0, 4, 6, 8], '1-0', 'greek-drama', 'q5b-question'),
    (6, 'a', 8, 9, 8, [0, 4, 6, 8], '1-1', 'greek-drama', 'paper-x-p05-image-f'),
    (6, 'b', 8, 9, 2, [0, 2], '1-1', 'greek-drama', 'q6b-question'),
    (6, 'c', 8, 9, 10, list(range(11)), '1-1', 'greek-drama', 'q6c-question'),
    (9, 'a', 12, 10, 12, list(range(13)), '3-2', 'funerary-practices', 'q9-passage'),
    (9, 'b', 12, 10, 8, [0, 4, 6, 8], '3-2', 'funerary-practices', 'q9b-question'),
    (10, 'a', 13, 10, 12, list(range(13)), '3-3', 'philosophy', 'q10-passage'),
    (10, 'b', 13, 10, 8, [0, 2, 4, 6, 8], '3-3', 'philosophy', 'q10-passage'),
]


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
    regions.append(json.loads((ROOT / 'scripts/markbank/authoring/reviews/classical-higher-points-20261201/regions.json').read_text())[3])
    region_map = {r['key'].removeprefix('classical-studies-2026-hl-'): r for r in regions}
    figures = json.loads(old(FIGURES))
    for region in regions:
        assert region['visuallyChecked'] is True
        assert hashlib.sha256((ROOT / region['sourcePath']).read_bytes()).hexdigest() == region['sourceSha256']
        path = ROOT / ('public' + region['src'] if region.get('src') else region['reviewPath'])
        assert hashlib.sha256(path.read_bytes()).hexdigest() == region['imageSha256']
        if region.get('src'):
            figures[region['key']] = {k: region[k] for k in ['src', 'alt', 'attribution']}
            figures[region['key']]['md5'] = hashlib.md5(path.read_bytes()).hexdigest()
    cards, records = [], []
    prior = json.loads(old(MANIFEST))
    for number, part, paper_page, scheme_page, maximum, permitted, topic, heading, region_key in SPECS:
        body = pages[paper_page - 1]['text'].split('(20 marks)', 1)[1].split('Leaving Certificate Examination', 1)[0]
        raw_question = body.split(f'({part})', 1)[1]
        raw_question = re.split(r'\([a-c]\)', raw_question, maxsplit=1)[0]
        question = norm(raw_question)
        glyph_repair = None
        if (number, part) == (9, 'a'):
            assert question.count('pracƟces') == 1
            question = question.replace('pracƟces', 'practices')
            glyph_repair = {'extracted': 'pracƟces', 'printed': 'practices', 'evidence': 'paper-12.png; original word visually read, no other substitution'}
        entry = schemes[scheme_page - 1]['text'].split(f'Question {number}.', 1)[1]
        entry = entry.split(f'Question {number + 1}.', 1)[0]
        entry = entry.split(f'({part})', 1)[1]
        entry = re.split(r'\([a-c]\)', entry, maxsplit=1)[0]
        lines = [line.strip() for line in entry.splitlines() if line.strip()]
        if lines[-1] == str(scheme_page - 2):
            lines.pop()
        # Preserve the source's logical band lines while joining only PDF line wrapping.
        bands = []
        for line in lines:
            if re.match(r'^\d+(?:\s*-\s*\d+)? marks?[:,]', line):
                bands.append(line)
            else:
                assert bands
                bands[-1] += ' ' + line
        assert bands[0].startswith(f'{maximum} marks')
        descriptor = re.sub(r'^\d+ marks[:,] ', '', bands[0], count=1)
        row = {'id': 'r-1', 'kind': 'criterion', 'verbatim': descriptor,
               'marks': maximum, 'permittedMarks': permitted,
               'contextNote': '\n'.join([*bands[1:], zero])}
        if (number, part) == (10, 'b'):
            assert descriptor == '4 marks each argument, clearly outlined.'
            row['id'] = 'arguments'
            row['parts'] = [{'id': f'argument-{i}', 'verbatim': f'Argument {i}', 'marks': 4,
                             'permittedMarks': [0, 2, 4]} for i in [1, 2]]
        region = region_map[region_key]
        passage = region_key.endswith('passage')
        illustration = region_key.startswith('paper-x')
        card = {'id': f'clas-2026-hl-q{number}{part}', 'subjectId': 'classical-studies',
                'level': 'higher', 'year': 2026, 'section': 'A',
                'topicId': f'classical-studies-{topic}', 'conceptId': concept_for(question),
                'questionRef': f'2026 HL Q{number}({part})', 'questionText': question,
                'tariffModel': {'kind': 'fixed'}, 'totalMarks': maximum, 'rows': [row], 'coversAsks': 1}
        if passage:
            lead = body.split('(a)', 1)[0].strip()
            first, rest = lead.split('\n', 1)
            card['stem'] = norm(first) + '\n\n' + norm(rest)
            if number == 4:
                assert card['stem'] == next(c for c in prior if c['id'] == 'clas-2026-hl-q4a-speaker')['stem']
        elif illustration:
            card['stem'] = norm(body.split('(a)', 1)[0])
            card['questionFigureKey'] = region['key']
            card['questionFigureIncludesPrompt'] = False
        card['sourceMaterial'] = {
            'kind': 'source-illustration' if illustration else 'source-text' if passage else 'source-question',
            'label': 'Images D and E' if number == 5 and part == 'a' else 'Image F' if illustration else 'OFFICIAL EXTRACT' if passage else 'PRINTED QUESTION',
            'title': 'Images D and E' if number == 5 and part == 'a' else 'Image F' if illustration else 'The printed passage' if passage else 'The printed question',
            'pages': [region['pdfPage']], 'regions': [region['region']],
            'sourceFileid': Path(region['sourcePath']).stem, 'attribution': region['attribution'],
            'presentationNote': 'The original printed source required for this question.' if passage or illustration else 'The original printed question.'}
        cards.append(card)
        records.append({'id': card['id'], 'paperPdfPage': paper_page, 'schemePdfPage': scheme_page,
                        'rawQuestion': raw_question, 'questionText': question, 'glyphRepair': glyph_repair,
                        'completePublishedEntry': '\n'.join(bands), 'generalZeroRule': zero,
                        'permittedMarks': permitted, 'topicId': card['topicId'],
                        'heading': f'classical-studies-higher-{heading}', 'sourceRegion': region['key'],
                        'dependency': 'Complete shared passage and introduction; no sibling ask.' if passage else
                        'Complete image choice/map and original shared lead; no sibling ask.' if illustration else
                        'Self-contained task; neighbouring photograph/passage and sibling asks are not required.',
                        'selection': 'One response choosing one of two scenes; same topic and published grid, both scenes retained.' if number == 5 and part == 'a' else
                        'Two arguments in one printed task, each exactly 0/2/4; no invented intermediate mark.' if number == 10 and part == 'b' else
                        'Open studied examples or whole analysis; no finite combination expansion.',
                        'filing': 'Source-specific curriculum/crosswalk reading; x is author filing, not independent agreement.'})
    assert len(cards) == 11 and sum(c['totalMarks'] for c in cards) == 112
    return cards, figures, {'base': BASE, 'sources': sources, 'cards': records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    cards, figures, record = build()
    before_text = old(MANIFEST)
    before = json.loads(before_text)
    assert len(before) == 526 and not ({c['id'] for c in cards} & {c['id'] for c in before})
    filing = json.loads(old(FILINGS))
    for item in record['cards']:
        filing['asks'][item['id']] = [[item['heading']], 'x']
    if args.write:
        assert json.loads((ROOT / MANIFEST).read_text()) in [before, before + cards], 'Unrelated authored change'
        assert json.loads((ROOT / FILINGS).read_text()) in [json.loads(old(FILINGS)), filing], 'Unrelated filing change'
        assert json.loads((ROOT / FIGURES).read_text()) in [json.loads(old(FIGURES)), figures], 'Unrelated figure change'
        suffix = json.dumps(cards, ensure_ascii=False, indent=2)[1:-1].strip('\n')
        (ROOT / MANIFEST).write_text(before_text.rstrip()[:-1].rstrip() + ',\n' + suffix + '\n]\n')
        (ROOT / FILINGS).write_text(json.dumps(filing, ensure_ascii=False, separators=(',', ':')) + '\n')
        (ROOT / FIGURES).write_text(json.dumps(figures, ensure_ascii=False, indent=2) + '\n')
        (REVIEW / 'cards.json').write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
        (REVIEW / 'source-records.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    assert json.loads((ROOT / MANIFEST).read_text()) == before + cards
    assert json.loads((ROOT / FILINGS).read_text()) == filing
    assert json.loads((ROOT / FIGURES).read_text()) == figures
    print('Eleven source-bounded tasks, 112 published marks; all 526 prior authored objects unchanged.')


if __name__ == '__main__':
    main()
