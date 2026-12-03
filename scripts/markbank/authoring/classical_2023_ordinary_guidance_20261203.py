#!/usr/bin/env python3
"""Prepare eleven source-backed 2023 Ordinary tasks without altering old cards."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = '39b6925cd'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-2023-ordinary-guidance-20261203'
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


def prepare():
    cards = read('cards.json')
    assert len(cards) == 11 and sum(c['totalMarks'] for c in cards) == 138
    assert all(c['year'] == 2023 and c['level'] == 'ordinary' for c in cards)
    for source in read('sources.json'):
        assert sha(ROOT / source['path']) == source['sha256']
    for region in read('regions.json'):
        assert region['visuallyChecked'] is True
        assert sha(ROOT / region['sourcePath']) == region['sourceSha256']
        assert sha(ROOT / region['imagePath']) == region['imageSha256']
    for page in read('full-pages.json'):
        assert page['actuallyInspected'] is True
        assert sha(ROOT / page['imagePath']) == page['imageSha256']
    before = json.loads(original(MANIFEST))
    assert len(before) == 686
    assert not ({c['id'] for c in before} & {c['id'] for c in cards})
    assert len({c['id'] for c in cards}) == len(cards)
    figures = json.loads(original(FIGURES))
    figure_data = []
    for key, entry in read('figure-inputs.json').items():
        assert key not in figures
        raw = (ROOT / entry['reviewSource']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == entry['sha256']
        assert hashlib.md5(raw).hexdigest() == entry['md5']
        figures[key] = {k: entry[k] for k in ['src', 'md5', 'alt', 'attribution']}
        figure_data.append((ROOT / 'public' / entry['src'].lstrip('/'), raw))
    filings = json.loads(original(FILINGS))
    assert len(filings['asks']) == 686
    for filing in read('author-filings.json'):
        assert filing['id'] not in filings['asks']
        assert 1 <= len(filing['headings']) <= 2
        filings['asks'][filing['id']] = [filing['headings'], 'x']
    refs = {c['questionRef'] for c in cards}
    old_exclusions = json.loads(original(EXCLUSIONS))
    resolved = [e for e in old_exclusions if e['ref'] in refs]
    assert len(resolved) == 11 and {e['ref'] for e in resolved} == refs
    exclusions = [e for e in old_exclusions if e['ref'] not in refs]
    for card in cards:
        assert sum(r['marks'] for r in card['rows']) == card['totalMarks']
        for row in card['rows']:
            allowed = row['permittedMarks']
            assert sorted(set(allowed)) == allowed and min(allowed) == 0 and max(allowed) == row['marks']
            if row.get('parts'):
                assert sum(p['marks'] for p in row['parts']) == row['marks']
                sums = {0}
                for part in row['parts']:
                    sums = {a + b for a in sums for b in part['permittedMarks']}
                assert sums == set(allowed)
    return cards, before, figures, filings, exclusions, resolved, figure_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Write isolated draft canonical inputs; does not accept or release them')
    args = parser.parse_args()
    cards, before, figures, filings, exclusions, resolved, figure_data = prepare()
    afters = [(MANIFEST, before + cards), (FIGURES, figures), (FILINGS, filings), (EXCLUSIONS, exclusions)]
    for path, after in afters:
        permitted = [json.loads(original(path)), after]
        if path == MANIFEST:
            permitted.append(before + read('cards-before-layout-successor.json'))
            permitted.append(before + read('cards-before-q15-filing-successor.json'))
            permitted.append(before + read('cards-before-q9-filing-successor.json'))
        assert json.loads((ROOT / path).read_text()) in permitted, path
    if args.write:
        suffix = json.dumps(cards, ensure_ascii=False, indent=2)[1:-1].strip('\n')
        (ROOT / MANIFEST).write_text(original(MANIFEST).rstrip()[:-1].rstrip() + ',\n' + suffix + '\n]\n')
        for path, after in afters[1:]:
            options = {'separators': (',', ':')} if path == FILINGS else {'indent': 1 if path == EXCLUSIONS else 2}
            (ROOT / path).write_text(json.dumps(after, ensure_ascii=False, **options) + '\n')
        for target, raw in figure_data:
            assert not target.exists() or target.read_bytes() == raw
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        (REVIEW / 'resolved-exclusions.json').write_text(json.dumps(resolved, ensure_ascii=False, indent=2) + '\n')
        for path, after in afters:
            assert json.loads((ROOT / path).read_text()) == after
    print(json.dumps({'draftInputsWritten': args.write, 'oldCardsPreserved': len(before),
                      'newCards': len(cards), 'newMarks': 138, 'newTotal': len(before) + len(cards),
                      'independentReview': 'PENDING', 'approvedDesignReview': 'PENDING', 'releaseAccepted': False}))


if __name__ == '__main__':
    main()
