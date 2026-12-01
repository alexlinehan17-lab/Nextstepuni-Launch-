#!/usr/bin/env python3
"""Lift 2026 Higher Q2/Q3/Q4 responses with exact source and task boundaries."""
import argparse
import copy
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


def identification_inputs(sources, regions):
    pages = json.loads((SOURCE / 'paper-pages.json').read_text())
    scheme = json.loads((SOURCE / 'scheme-pages.json').read_text())
    raw_q2 = pages[3]['text'].split('(20 marks)', 1)[1]
    stem2, rest = raw_q2.split('(a)', 1)
    question2 = norm(rest.split('Feature:', 1)[0])
    shared_command = 'State the name of '
    assert question2.startswith(shared_command)
    feature, temple = question2.split(' and ', 1)
    assert temple == 'the temple it comes from.'
    raw_q4 = pages[5]['text'].split('(20 marks)', 1)[1]
    stem4, rest = raw_q4.split('(a)', 1)
    question4 = norm(rest.split('Speaker:', 1)[0])
    speaker, addressee = question4.split(' and ', 1)
    assert speaker == 'Who is the speaker of this passage'
    assert addressee == 'who is being addressed?'
    lead, passage = stem4.strip().split('\n', 1)
    assert norm(lead) == 'Read the passage below from Book 11 of the Odyssey.'
    assert norm(passage).endswith('supersede him would soon have me to deal with.’')
    entries = []
    for q, page, maximum, per in [(2, 6, 4, 2), (4, 7, 2, 1)]:
        entry = norm(scheme[page]['text'].split(f'Question {q}.', 1)[1].split('(a)', 1)[1].split('(b)', 1)[0])
        assert entry.startswith(f'{maximum} marks, {per} mark' + ('s' if per == 2 else '') + ' each: ')
        answers = entry.split(':', 1)[1].strip().split(', ')
        assert len(answers) == 2
        entries.append((entry, answers))
    b, passage_region = regions[2:]
    cards = []
    for q, part, question, stem, answer, marks, topic in [
        (2, 'feature', feature, norm(stem2), entries[0][1][0], 2, '3-1'),
        (2, 'temple', shared_command + temple, norm(stem2), entries[0][1][1], 2, '3-1'),
        (4, 'speaker', speaker, norm(lead) + '\n\n' + norm(passage), entries[1][1][0], 1, '0-3'),
        (4, 'addressee', addressee, norm(lead) + '\n\n' + norm(passage), entries[1][1][1], 1, '0-3'),
    ]:
        region = b if q == 2 else passage_region
        source = sources[1] if q == 2 else sources[0]
        card = {
            'id': f'clas-2026-hl-q{q}a-{part}', 'subjectId': 'classical-studies',
            'level': 'higher', 'year': 2026, 'section': 'A',
            'topicId': f'classical-studies-{topic}', 'conceptId': concept_for(question),
            'questionRef': f'2026 HL Q{q}(a) — {part.title()}', 'questionText': question, 'stem': stem,
            'tariffModel': {'kind': 'fixed'}, 'totalMarks': marks,
            'rows': [{'id': 'r-1', 'kind': 'point', 'verbatim': answer, 'marks': marks}], 'coversAsks': 1,
            'sourceMaterial': {
                'kind': 'source-illustration' if q == 2 else 'source-text',
                'label': 'Image B' if q == 2 else 'OFFICIAL EXTRACT',
                'title': 'Image B' if q == 2 else 'The printed passage',
                'pages': [region['pdfPage']], 'regions': [region['region']],
                'sourceFileid': source['officialFileid'].removesuffix('.pdf'),
                'attribution': region['attribution'],
                'presentationNote': 'The original printed source required for this question.',
            },
        }
        if q == 2:
            card.update(questionFigureKey=b['key'], questionFigureIncludesPrompt=False)
        cards.append(card)
    # These are source spans, not rewritten questions. Only the exact common
    # imperative is repeated for the second Q2 operand; no connector/answer leaks.
    spans = []
    for card, original_question, pieces in [
        (cards[0], question2, [feature]), (cards[1], question2, [shared_command, temple]),
        (cards[2], question4, [speaker]), (cards[3], question4, [addressee]),
    ]:
        offsets = [[original_question.index(piece), original_question.index(piece) + len(piece)] for piece in pieces]
        assert ''.join(original_question[a:z] for a, z in offsets) == card['questionText']
        spans.append({'id': card['id'], 'originalQuestion': original_question, 'spans': offsets,
                      'questionText': card['questionText'], 'sourceLabel': card['id'].rsplit('-', 1)[1].title() + ':'})
    return cards, {'question2': question2, 'question4': question4, 'scheme2a': entries[0][0],
                   'scheme4a': entries[1][0], 'sourceSpans': spans,
                   'fullPassage': norm(passage), 'paperPages': [4, 6], 'schemePages': [7, 8],
                   'hiddenQuestion2HyperlinkExcluded': 'https://en.wikipedia.org/' in rest or 'https://en.wikipedia.org/' in raw_q2}


def build():
    sources, stem, qa, qb, descriptions, aa, ab, record = source_inputs()
    regions = json.loads((REVIEW / 'regions.json').read_text())
    assert all(r['visuallyChecked'] for r in regions), 'Inspect all final crops first'
    figures = {}
    for region in regions:
        if 'src' not in region:
            assert hashlib.sha256((ROOT / region['reviewPath']).read_bytes()).hexdigest() == region['imageSha256']
            continue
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
    # This task explicitly says "table below". The existing non-solution
    # figure slot renders after its typed instruction; no shared UI change.
    cards[1]['figureKey'] = cards[1].pop('questionFigureKey')
    cards[1]['questionFigureKey'] = regions[0]['key']
    identification_cards, identification_record = identification_inputs(sources, regions)
    cards.extend(identification_cards)
    record['identification'] = identification_record
    assert len(cards) == 6 and sum(c['totalMarks'] for c in cards) == 12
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
        topic = {'3-0': 'mythology', '3-1': 'temples', '0-3': 'world-of-heroes'}[card['topicId'].removeprefix('classical-studies-')]
        filing['asks'][card['id']] = [[f'classical-studies-higher-{topic}'], 'x']
    if args.write:
        actual = json.loads((ROOT / MANIFEST).read_text())
        legacy = copy.deepcopy(cards)
        legacy[1]['questionFigureKey'] = legacy[1].pop('figureKey')
        legacy[1]['questionFigureIncludesPrompt'] = False
        for card in legacy[2:]:
            core, part = card['questionRef'].split(' — ')
            card['questionRef'] = core.removesuffix(')') + '-' + part.lower() + ')'
        intermediate = copy.deepcopy(cards)
        intermediate[1].pop('questionFigureKey')
        intermediate[1].pop('questionFigureIncludesPrompt')
        assert actual in (before, before + legacy[:2], before + legacy, before + intermediate, before + cards), 'Refuse to replace unrelated work'
        old_filing = json.loads(original(FILINGS))
        for card in cards[:2]:
            old_filing['asks'][card['id']] = filing['asks'][card['id']]
        assert json.loads((ROOT / FILINGS).read_text()) in (json.loads(original(FILINGS)), old_filing, filing)
        target = ROOT / FIGURES
        assert not target.exists() or json.loads(target.read_text()) in (dict(list(figures.items())[:2]), figures)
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
    print('Six source-lifted tasks; all 516 prior authored cards unchanged; 12 published marks.')


if __name__ == '__main__':
    main()
