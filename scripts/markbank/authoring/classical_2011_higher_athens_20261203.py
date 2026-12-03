#!/usr/bin/env python3
"""Import only two independently source-approved 2011 Athens tasks."""
import argparse
import copy
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BASE = '8b4e075be6359d1dea6a24157b0956c31d063fc6'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-2011-higher-athens-20261203'
PATHS = ['scripts/markbank/authored/classical-studies.json', 'scripts/atlas-model/filings/classical-studies.json']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def original(path):
    return json.loads(subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    selection = json.loads((REVIEW / 'selection.json').read_text())
    for name, key in [('cards.json', 'cardsSha256'), ('filings.json', 'filingsSha256'),
                      ('source/cards-source-proposal.json', 'sourceProposalSha256'),
                      ('source/independent-review/context-successor-acceptance-20261203.json', 'sourceAcceptanceSha256')]:
        assert sha(REVIEW / name) == selection[key], name
    for item in json.loads((REVIEW / 'source-manifest.json').read_text()):
        assert sha(REVIEW / item['file']) == item['sha256'], item['file']
    proposals = {c['id']: c for c in json.loads((REVIEW / 'source/cards-source-proposal.json').read_text())}
    cards = json.loads((REVIEW / 'cards.json').read_text())
    filings = json.loads((REVIEW / 'filings.json').read_text())
    assert [c['id'] for c in cards] == ['clas-2011-hl-t1iia', 'clas-2011-hl-t1iib']
    assert all(c == proposals[c['id']] for c in cards)
    assert [r['marks'] for r in cards[0]['rows']] == [10, 20, 10]
    assert cards[1]['totalMarks'] == 10 and cards[1]['answerPresentation'] == 'reference'
    assert all(r['marks'] is None for r in cards[1]['rows'])
    before = original(PATHS[0])
    assert len(before) == 731 and not ({c['id'] for c in before} & {c['id'] for c in cards})
    after = before + cards
    previous_filings = original(PATHS[1])
    updated_filings = copy.deepcopy(previous_filings)
    assert len(previous_filings['asks']) == 731
    for card, filing in zip(cards, filings):
        assert card['id'] == filing['id'] and card['topicId'] == filing['topicId']
        updated_filings['asks'][card['id']] = [filing['headings'], 'x']
    assert len(updated_filings['asks']) == 733
    assert all(updated_filings['asks'][key] == value for key, value in previous_filings['asks'].items())
    for path, data in zip(PATHS, [after, updated_filings]):
        assert json.loads((ROOT / path).read_text()) in [original(path), data], path
    if args.write:
        for path, data in zip(PATHS, [after, updated_filings]):
            options = {'separators': (',', ':')} if path == PATHS[1] else {'indent': 2}
            (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, **options) + '\n')
    proof = {'base': BASE, 'authoredBefore': 731, 'authoredAfter': 733,
             'allPreviousCompleteObjectsAndOrderExact': after[:731] == before,
             'previousFilingsPreserved': 731, 'exactSourceAdditions': 2,
             'unselectedFourPublishedAllocationTasksAbsent': True,
             'sourceManifestFilesVerified': len(json.loads((REVIEW / 'source-manifest.json').read_text())),
             'written': args.write, 'runtimeAccepted': False, 'visualAccepted': False, 'liveAccepted': False}
    (REVIEW / 'authoring-proof.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof))


if __name__ == '__main__':
    main()
