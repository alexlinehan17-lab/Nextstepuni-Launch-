#!/usr/bin/env python3
"""Append two complete source-reviewed alternatives for 2023 Ordinary Q11(a)."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = 'a1994ac8e02d5a308787ed7c69181f97557697e1'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-2023-ordinary-labels-20261203'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'
FIGURES = 'components/MarkBank/figures-classical-studies.json'
EXCLUSIONS = 'scripts/markbank/authoring/exclusions/classical-studies.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def original(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)


def read(name):
    return json.loads((REVIEW / name).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    cards = read('cards.json')
    before = json.loads(original(MANIFEST))
    assert len(cards) == 2 and len(before) == 697
    assert not {c['id'] for c in cards} & {c['id'] for c in before}
    peer = read('independent-review/source-review.json')
    assert peer['status'] == 'SOURCE_BOUNDARY_AND_FILINGS_PASS'
    assert peer['proposalSha256'] == sha(REVIEW / 'cards-proposal.json')
    for old, card in zip(read('cards-proposal.json'), cards):
        expected = dict(old)
        expected['figureKey'] = expected.pop('questionFigureKey')
        expected.pop('questionFigureIncludesPrompt')
        expected['labelKey'] = [{'letter': str(i + 1), 'meaning': row['verbatim'].split('. ', 1)[1],
                                 'askedInThisQuestion': True} for i, row in enumerate(old['rows'])]
        assert card == expected, 'Only the existing diagram schema may differ from accepted source'
        assert card['totalMarks'] == sum(r['marks'] for r in card['rows']) == 20
        assert len(card['rows']) == 4 and all(r['marks'] == 5 for r in card['rows'])
        assert card['stem'].startswith('Choose Image Y or Image Z.')
    for source in read('sources.json'):
        assert sha(ROOT / source['path']) == source['sha256']
    for region in read('regions.json'):
        assert region['actuallyInspected']
        assert sha(ROOT / region['sourcePath']) == region['sourceSha256']
        assert sha(ROOT / region['imagePath']) == region['imageSha256']
    figures = json.loads(original(FIGURES))
    assets = []
    for key, entry in read('figure-inputs.json').items():
        assert key not in figures
        raw = (ROOT / entry['reviewSource']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == entry['sha256']
        assert hashlib.md5(raw).hexdigest() == entry['md5']
        figures[key] = {k: entry[k] for k in ['src', 'md5', 'alt', 'attribution']}
        assets.append((ROOT / 'public' / entry['src'].lstrip('/'), raw))
    filings = json.loads(original(FILINGS))
    assert len(filings['asks']) == 697
    for filing in read('author-filings.json'):
        assert filing['id'] not in filings['asks']
        filings['asks'][filing['id']] = [filing['headings'], 'x']
    refs = {c['questionRef'].split(' — ')[0] for c in cards}
    exclusions = json.loads(original(EXCLUSIONS))
    resolved = [e for e in exclusions if e['ref'] in refs]
    assert len(resolved) == 2 and {e['ref'] for e in resolved} == refs
    exclusions = [e for e in exclusions if e['ref'] not in refs]
    afters = [(MANIFEST, before + cards), (FIGURES, figures), (FILINGS, filings), (EXCLUSIONS, exclusions)]
    for path, after in afters:
        assert json.loads((ROOT / path).read_text()) in [json.loads(original(path)), after], path
    if args.write:
        suffix = json.dumps(cards, ensure_ascii=False, indent=2)[1:-1].strip('\n')
        (ROOT / MANIFEST).write_text(original(MANIFEST).rstrip()[:-1].rstrip() + ',\n' + suffix + '\n]\n')
        for path, after in afters[1:]:
            options = {'separators': (',', ':')} if path == FILINGS else {'indent': 1 if path == EXCLUSIONS else 2}
            (ROOT / path).write_text(json.dumps(after, ensure_ascii=False, **options) + '\n')
        for path, raw in assets:
            assert not path.exists() or path.read_bytes() == raw
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        (REVIEW / 'resolved-exclusions.json').write_text(json.dumps(resolved, indent=2) + '\n')
        for path, after in afters:
            assert json.loads((ROOT / path).read_text()) == after
    print(json.dumps({'draftInputsWritten': args.write, 'oldCardsPreserved': 697, 'newAlternativeTasks': 2,
                      'newTotal': 699, 'examPartMarks': 20, 'routeMarks': [20, 20],
                      'sourceReview': 'PASS', 'runtimeAndVisualReview': 'PENDING', 'releaseAccepted': False}))


if __name__ == '__main__':
    main()
