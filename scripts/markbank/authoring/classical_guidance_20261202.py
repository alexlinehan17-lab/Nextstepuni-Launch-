#!/usr/bin/env python3
"""Lift four complete 2026 Higher responses with their printed award ladders."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = '4eb7f450dc994371a623a3c553c41196f892fa7b'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-guidance-20261202'
SOURCE = ROOT / 'scripts/markbank/authoring/reviews/classical-studies-20261130/2026-hl'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'
FIGURES = 'components/MarkBank/figures-classical-studies.json'


def old(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


def norm(text):
    return ' '.join(text.split())


def build():
    sources = json.loads((SOURCE / 'sources.json').read_text())
    for source in sources:
        assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
    pages = json.loads((SOURCE / 'paper-pages.json').read_text())
    scheme = json.loads((SOURCE / 'scheme-pages.json').read_text())[6]['text']
    zero = scheme.split('General Information:', 1)[1].split('Question 1.', 1)[0].strip().removeprefix('- ')
    assert norm(zero) == '0 marks given if an answer is not attempted or not valid according to marking scheme.'
    a = json.loads((REVIEW / 'image-a-region.json').read_text())
    b = json.loads((ROOT / 'scripts/markbank/authoring/reviews/classical-higher-points-20261201/regions.json').read_text())[2]
    for region in [a, b]:
        assert region['visuallyChecked'] is True
        assert hashlib.sha256((ROOT / region['sourcePath']).read_bytes()).hexdigest() == region['sourceSha256']
        assert hashlib.sha256((ROOT / 'public' / region['src'].lstrip('/')).read_bytes()).hexdigest() == region['imageSha256']
    figures = json.loads(old(FIGURES))
    figures[a['key']] = {k: a[k] for k in ['src', 'alt', 'attribution']}
    figures[a['key']]['md5'] = hashlib.md5((ROOT / 'public' / a['src'].lstrip('/')).read_bytes()).hexdigest()
    cards, records = [], []
    for number, part, maximum, permitted, region in [
        (1, 'a', 8, [0, 4, 6, 8], a), (1, 'b', 12, list(range(13)), a),
        (2, 'b', 10, [0, 4, 8, 10], b), (2, 'c', 6, [0, 2, 4, 6], b),
    ]:
        paper = pages[number + 1]['text'].split('(20 marks)', 1)[1].split('Leaving Certificate Examination', 1)[0]
        stem = norm(paper.split('(a)', 1)[0])
        raw_question = paper.split(f'({part})', 1)[1]
        if part != ('b' if number == 1 else 'c'):
            raw_question = raw_question.split(f'({chr(ord(part) + 1)})', 1)[0]
        question = norm(raw_question)
        entry = scheme.split(f'Question {number}.', 1)[1]
        if number == 1:
            entry = entry.split('Question 2.', 1)[0]
        entry = entry.split(f'({part})', 1)[1]
        if part != ('b' if number == 1 else 'c'):
            entry = entry.split(f'({chr(ord(part) + 1)})', 1)[0]
        # The scheme's printed footer is not part of Q2(c)'s guidance.
        lines = [line.strip() for line in entry.splitlines() if line.strip()]
        if number == 2 and part == 'c':
            assert lines[-1] == '5'
            lines = lines[:-1]
        assert lines[0].startswith(f'{maximum} marks: ')
        descriptor = lines[0].split(': ', 1)[1]
        assert len(lines) == (5 if maximum == 12 else 4)
        printed_entry = '\n'.join(lines)
        row = {'id': 'r-1', 'kind': 'criterion', 'verbatim': descriptor,
               'marks': maximum, 'permittedMarks': permitted,
               'contextNote': '\n'.join(lines[1:]) + '\n' + norm(zero)}
        card = {'id': f'clas-2026-hl-q{number}{part}', 'subjectId': 'classical-studies',
                'level': 'higher', 'year': 2026, 'section': 'A',
                'topicId': 'classical-studies-3-1', 'conceptId': concept_for(question),
                'questionRef': f'2026 HL Q{number}({part})', 'questionText': question, 'stem': stem,
                'tariffModel': {'kind': 'fixed'}, 'totalMarks': maximum, 'rows': [row], 'coversAsks': 1,
                'questionFigureKey': region['key'], 'questionFigureIncludesPrompt': False,
                'sourceMaterial': {'kind': 'source-illustration', 'label': f'Image {"A" if number == 1 else "B"}',
                    'title': f'Image {"A" if number == 1 else "B"}', 'pages': [region['pdfPage']],
                    'regions': [region['region']], 'sourceFileid': 'LC008ALP004BV',
                    'attribution': region['attribution'],
                    'presentationNote': 'The original printed image required for this question.'}}
        cards.append(card)
        records.append({'id': card['id'], 'paperPdfPage': number + 2, 'schemePdfPage': 7,
                        'rawQuestion': raw_question, 'questionText': question, 'sharedStem': stem,
                        'completePublishedEntry': printed_entry, 'generalZeroRule': norm(zero),
                        'permittedMarks': permitted, 'wholeResponseCriterion': True,
                        'filing': 'Temples, following the source subject and established Temple of Vesta/Vestal tasks; x is not independent agreement.',
                        'boundary': 'Only this printed part; the other part(s), answer spaces, page furniture and scheme entries are excluded. Complete shared Image A/B stays.'})
    assert len(cards) == 4 and sum(c['totalMarks'] for c in cards) == 36
    return cards, figures, {'base': BASE, 'sources': sources, 'cards': records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    cards, figures, record = build()
    original_text = old(MANIFEST)
    before = json.loads(original_text)
    assert len(before) == 522 and not ({c['id'] for c in cards} & {c['id'] for c in before})
    filing = json.loads(old(FILINGS))
    for card in cards:
        filing['asks'][card['id']] = [['classical-studies-higher-temples'], 'x']
    if args.write:
        assert json.loads((ROOT / MANIFEST).read_text()) in [before, before + cards], 'Unrelated authored change'
        assert json.loads((ROOT / FILINGS).read_text()) in [json.loads(old(FILINGS)), filing], 'Unrelated filing change'
        assert json.loads((ROOT / FIGURES).read_text()) in [json.loads(old(FIGURES)), figures], 'Unrelated figure change'
        suffix = json.dumps(cards, ensure_ascii=False, indent=2)[1:-1].strip('\n')
        (ROOT / MANIFEST).write_text(original_text.rstrip()[:-1].rstrip() + ',\n' + suffix + '\n]\n')
        (ROOT / FILINGS).write_text(json.dumps(filing, ensure_ascii=False, separators=(',', ':')) + '\n')
        (ROOT / FIGURES).write_text(json.dumps(figures, ensure_ascii=False, indent=2) + '\n')
        (REVIEW / 'cards.json').write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
        (REVIEW / 'source-records.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    assert json.loads((ROOT / MANIFEST).read_text()) == before + cards
    assert json.loads((ROOT / FILINGS).read_text()) == filing
    assert json.loads((ROOT / FIGURES).read_text()) == figures
    print('Four complete criterion tasks, 36 published marks; all 522 prior authored objects unchanged.')


if __name__ == '__main__':
    main()
