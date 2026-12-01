#!/usr/bin/env python3
"""Lift the two 2026 Higher Q3 tasks, retaining the complete matching table."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from hist_topics import concept_for

ROOT = Path(__file__).resolve().parents[3]
BASE = '993682d35afc6770d737c0aa2fd21daec70162fe'
SOURCE = ROOT / 'scripts/markbank/authoring/reviews/classical-studies-20261130/2026-hl'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-higher-points-20261201'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'
FIGURES = 'components/MarkBank/figures-classical-studies.json'


def norm(text):
    return ' '.join(text.split())


def original(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


def source_inputs():
    sources = json.loads((SOURCE / 'sources.json').read_text())
    for source in sources:
        assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
    paper = json.loads((SOURCE / 'paper-pages.json').read_text())[4]['text']
    scheme = json.loads((SOURCE / 'scheme-pages.json').read_text())[7]['text']
    block = paper.split('Question 3', 1)[1].split('(20 marks)', 1)[1]
    stem, rest = block.split('(a)', 1)
    raw_a, raw_b = rest.split('(b)', 1)
    # An invisible PDF hyperlink occupies the answer box, not the print.
    question_a = norm(raw_a.split('https://', 1)[0])
    assert 'https://en.wikipedia.org/' in raw_a
    raw_b = raw_b.split('(c)', 1)[0]
    question_b, cells = raw_b.split('Description', 1)
    heading, cells = cells.split('Roman Name', 1)
    assert not heading.strip()
    descriptions = [line.strip() for line in cells.splitlines() if line.strip()]
    assert len(descriptions) == 4
    section = scheme.split('Question 3.', 1)[1].split('Question 4.', 1)[0]
    entry_a = norm(section.split('(a)', 1)[1].split('(b)', 1)[0])
    entry_b = norm(section.split('(b)', 1)[1].split('(c)', 1)[0])
    assert entry_a.startswith('2 marks, 1 mark each: ')
    assert entry_b.startswith('4 marks, 1 mark each: ')
    answers_a = entry_a.split(':', 1)[1].strip().split(', ')
    answers_b = entry_b.split(':', 1)[1].strip().split(', ')
    assert len(answers_a) == 2 and len(answers_b) == 4
    return sources, norm(stem), question_a, norm(question_b), descriptions, answers_a, answers_b, {
        'rawQuestionA': raw_a, 'rawQuestionB': raw_b,
        'schemeA': entry_a, 'schemeB': entry_b,
        'hiddenHyperlinkExcluded': True,
        'matchingHeadings': ['Description', 'Roman Name'],
        'matchingDescriptions': descriptions,
        'paperPdfPage': 5, 'schemePdfPage': 8, 'imagePdfPage': 3,
    }


def build():
    sources, stem, qa, qb, descriptions, aa, ab, record = source_inputs()
    regions = json.loads((REVIEW / 'regions.json').read_text())
    assert all(r['visuallyChecked'] for r in regions), 'Inspect both final crops first'
    figures = {}
    for region in regions:
        data = (ROOT / 'public' / region['src'].lstrip('/')).read_bytes()
        assert hashlib.sha256(data).hexdigest() == region['imageSha256']
        figures[region['key']] = {
            'src': region['src'], 'md5': hashlib.md5(data).hexdigest(),
            'alt': region['alt'], 'attribution': region['attribution'],
        }
    cards = []
    for part, question, answers, maximum, figure in [
        ('a', qa, aa, 2, regions[0]['key']), ('b', qb, ab, 4, regions[1]['key']),
    ]:
        rows = [{'id': f'r-{i+1}', 'kind': 'point', 'verbatim': answer, 'marks': 1}
                for i, answer in enumerate(answers)]
        if part == 'b':
            for row, description in zip(rows, descriptions):
                # The exact paper description preserves which blank the name fills.
                row['contextNote'] = description
        cards.append({
            'id': f'clas-2026-hl-q3{part}', 'subjectId': 'classical-studies',
            'level': 'higher', 'year': 2026, 'section': 'A',
            'topicId': 'classical-studies-3-0', 'conceptId': concept_for(question),
            'questionRef': f'2026 HL Q3({part})', 'questionText': question, 'stem': stem,
            'questionFigureKey': figure, 'questionFigureIncludesPrompt': False,
            'tariffModel': {'kind': 'fixed'}, 'totalMarks': maximum, 'rows': rows,
            'coversAsks': 1,
            'sourceMaterial': {
                'kind': 'source-illustration', 'label': 'Image C', 'title': 'Image C',
                'pages': [3], 'regions': [regions[0]['region']],
                'sourceFileid': sources[1]['officialFileid'].removesuffix('.pdf'),
                'attribution': regions[0]['attribution'],
                'presentationNote': 'The original printed image required for this question.',
            },
        })
    assert sum(c['totalMarks'] for c in cards) == 6
    return cards, figures, record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    cards, figures, record = build()
    before_raw = original(MANIFEST)
    before = json.loads(before_raw)
    assert len(before) == 516 and not ({c['id'] for c in cards} & {c['id'] for c in before})
    filing = json.loads(original(FILINGS))
    for card in cards:
        filing['asks'][card['id']] = [['classical-studies-higher-mythology'], 'x']
    if args.write:
        actual = json.loads((ROOT / MANIFEST).read_text())
        assert actual in (before, before + cards), 'Refuse to replace unrelated work'
        assert json.loads((ROOT / FILINGS).read_text()) in (json.loads(original(FILINGS)), filing)
        target = ROOT / FIGURES
        assert not target.exists() or json.loads(target.read_text()) == figures
        prefix = before_raw.rstrip()
        assert prefix.endswith(']')
        suffix = json.dumps(cards, ensure_ascii=False, indent=2)[1:-1].strip('\n')
        (ROOT / MANIFEST).write_text(prefix[:-1].rstrip() + ',\n' + suffix + '\n]\n')
        (ROOT / FILINGS).write_text(json.dumps(filing, ensure_ascii=False, separators=(',', ':')) + '\n')
        target.write_text(json.dumps(figures, ensure_ascii=False, indent=2) + '\n')
        (REVIEW / 'cards.json').write_text(json.dumps(cards, ensure_ascii=False, indent=2) + '\n')
        (REVIEW / 'source-record.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    assert json.loads((ROOT / MANIFEST).read_text()) == before + cards
    assert json.loads((ROOT / FILINGS).read_text()) == filing
    assert json.loads((ROOT / FIGURES).read_text()) == figures
    print('Two source-lifted tasks; all 516 prior authored cards unchanged; 6 published marks.')


if __name__ == '__main__':
    main()
