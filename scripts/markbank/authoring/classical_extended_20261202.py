#!/usr/bin/env python3
"""Lift the 2026 Higher Q11(a) question and complete five-band assessment."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import fitz
from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = '3e4adbed49e0531060eb19f06e2e1a7761d65111'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-extended-20261202'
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
    regions = json.loads((REVIEW / 'regions.json').read_text())
    region = next(r for r in regions if r['key'] == 'q11a-question')
    for item in regions:
        assert item['visuallyChecked'] is True
        assert hashlib.sha256((ROOT / item['sourcePath']).read_bytes()).hexdigest() == item['sourceSha256']
        assert hashlib.sha256((ROOT / item['reviewPath']).read_bytes()).hexdigest() == item['imageSha256']
    paper = json.loads((SOURCE / 'paper-pages.json').read_text())[16]['text']
    schemes = json.loads((SOURCE / 'scheme-pages.json').read_text())
    stem, question = paper.split('Answer the questions which follow.', 1)[1].split('(a)', 1)
    quote, attribution = stem.strip().rsplit('- Zeus, the Odyssey', 1)
    assert not attribution.strip()
    stem = norm(quote) + '\n\n- Zeus, the Odyssey'
    question = norm(question.split('(40 marks)', 1)[0])
    assert question == 'Discuss how certain characters in the Odyssey ‘suffer because of their own recklessness’.'
    zero = norm(schemes[6]['text'].split('General Information:', 1)[1].split('Question 1.', 1)[0].strip().removeprefix('- '))
    assert zero == '0 marks given if an answer is not attempted or not valid according to marking scheme.'
    descriptor = norm(schemes[10]['text'].split('11(a)', 1)[1].split('Marks', 1)[0])
    assert descriptor == 'A discussion of the statement, supported by specific, accurate, and relevant examples of characters in the Odyssey.'
    # Read each side of each original table cell separately. Whole-page text
    # interleaves left-hand band names with the right-hand descriptors.
    bands = []
    scheme_source = next(s for s in sources if s['role'] == 'scheme')
    with fitz.open(ROOT / scheme_source['path']) as doc:
        page = doc[10]
        for top, bottom, low, high in [(.277, .382, 36, 40), (.383, .486, 31, 35),
                                      (.487, .591, 21, 30), (.592, .697, 11, 20),
                                      (.698, .768, 1, 10)]:
            def cell(left, right):
                return page.get_text(clip=fitz.Rect(left * page.rect.width, top * page.rect.height,
                                                   right * page.rect.width, bottom * page.rect.height))
            left = [line.strip() for line in cell(.09, .242).splitlines() if line.strip()]
            assert left[0] == f'{low}-{high}'
            lines = [line.strip() for line in cell(.249, .922).splitlines() if line.strip()]
            bands.append({'printed': norm(' '.join(left)), 'descriptor': '\n'.join(lines),
                          'permittedMarks': list(range(low, high + 1)),
                          'sourceCells': [[.09, top, .242, bottom], [.249, top, .922, bottom]]})
    permitted = [0, *sorted(mark for band in bands for mark in band['permittedMarks'])]
    assert permitted == list(range(41))
    context = '\n\n'.join([*(band['printed'] + '\n' + band['descriptor'] for band in bands), zero])
    card = {'id': 'clas-2026-hl-q11a', 'subjectId': 'classical-studies', 'level': 'higher',
            'year': 2026, 'section': 'B', 'topicId': 'classical-studies-0-3',
            'conceptId': concept_for(question), 'questionRef': '2026 HL Q11(a)',
            'questionText': question, 'stem': stem, 'tariffModel': {'kind': 'fixed'},
            'totalMarks': 40, 'coversAsks': 1,
            'rows': [{'id': 'discussion', 'kind': 'criterion', 'verbatim': descriptor,
                      'marks': 40, 'permittedMarks': permitted, 'contextNote': context}],
            'sourceMaterial': {'kind': 'source-question', 'label': 'PRINTED QUESTION',
                'title': 'The printed question', 'pages': [17], 'regions': [region['region']],
                'sourceFileid': 'LC008ALP000EV', 'attribution': region['attribution'],
                'presentationNote': 'The original quotation and printed question.'}}
    record = {'base': BASE, 'sources': sources, 'cards': [{'id': card['id'], 'paperPdfPage': 17,
        'schemePdfPage': 11, 'generalZeroPdfPage': 7, 'questionText': question, 'stem': stem,
        'descriptor': descriptor, 'bands': bands, 'generalZeroRule': zero, 'permittedMarks': permitted,
        'heading': 'classical-studies-higher-world-of-heroes', 'topicId': card['topicId'],
        'boundary': 'One separately priced 40-mark discussion. Complete Zeus quotation and attribution stay; parent 120-mark heading, Q11(b) and writing lines omitted.',
        'selection': 'Open choice of relevant characters, not a finite selection or one card per character.',
        'assessment': 'One complete response on the exact five published bands; no descriptor sentence is an independent scoring point. Printed general zero retained.',
        'filing': 'The task explicitly assesses Homer’s Odyssey; canonical 2026 node classical-studies-0-3 maps uniquely to World of Heroes.',
        'transcription': 'PDF wrapping normalized; table cells associated geometrically. Every source word and its punctuation, including printed o list markers, retained.'}]}
    return [card], record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    cards, records = build()
    before_text = old(MANIFEST)
    before = json.loads(before_text)
    assert len(before) == 541 and not ({c['id'] for c in cards} & {c['id'] for c in before})
    original_filings = json.loads(old(FILINGS))
    filings = json.loads(old(FILINGS))
    for item in records['cards']:
        filings['asks'][item['id']] = [[item['heading']], 'x']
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
    print('One complete 40-mark Odyssey response; all 541 prior full authored objects unchanged.')


if __name__ == '__main__':
    main()
