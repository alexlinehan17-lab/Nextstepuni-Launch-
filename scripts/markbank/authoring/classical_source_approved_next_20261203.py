#!/usr/bin/env python3
"""Import twenty independently source-reviewed tasks with accepted source-bound conditional assessment."""
import argparse
import copy
import hashlib
import json
import re
import subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
BASE = '9d6ca3e388e2891b746f3235080bbf6471f83f53'
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/classical-source-approved-next-20261203'
MANIFEST = 'scripts/markbank/authored/classical-studies.json'
FILINGS = 'scripts/atlas-model/filings/classical-studies.json'
EXCLUSIONS = 'scripts/markbank/authoring/exclusions/classical-studies.json'
REPAIR = 'clas-2024-ol-q10a'
def original(path):
    return json.loads(subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True))
def read(name):
    return json.loads((REVIEW / name).read_text())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    selection = read('source-selection.json')
    cards = read('cards.json')
    assert sha(REVIEW / 'cards.json') == selection['cardsSha256']
    accepted = []
    for bundle in selection['sourceBundles']:
        proposal = ROOT / bundle['proposalPath']
        receipt = ROOT / bundle['independentReceiptPath']
        assert sha(proposal) == bundle['proposalSha256']
        assert sha(receipt) == bundle['independentReceiptSha256']
        peer = json.loads(receipt.read_text())
        accepted_sha = next((check['successorSha256'] for check in peer.get('checks', []) if check.get('year') == bundle.get('receiptCheckYear')), None) if 'receiptCheckYear' in bundle else peer.get('proposalSha256', peer.get('successorProposalSha256', peer.get('successorSha256')))
        assert accepted_sha == bundle['proposalSha256']
        assert 'PASS' in peer['status']
        accepted.extend(c for c in json.loads(proposal.read_text()) if c['id'] in bundle['selectedIDs'])
    fixture_spec = selection['conditionalFixture']
    fixture_path = ROOT / fixture_spec['path']
    assert sha(fixture_path) == fixture_spec['sha256']
    fixture = json.loads(fixture_path.read_text())
    originals = {c['id']: c for c in accepted}
    for c in fixture:
        assert {k: v for k, v in c.items() if k != 'conditionalMarks'} == originals[c['id']]
    fixtures = {c['id']: c for c in fixture}
    accepted = [fixtures.get(c['id'], c) for c in accepted]
    assert cards == accepted and len(cards) == 20
    before = original(MANIFEST)
    old = {c['id']: c for c in before}
    chosen = {c['id']: c for c in cards}
    assert len(before) == 699 and set(old) & set(chosen) == {REPAIR}
    repair = chosen[REPAIR]
    for field in ['id', 'conceptId', 'questionText', 'stem', 'year', 'level', 'section', 'questionRef']:
        assert repair[field] == old[REPAIR][field], field
    assert old[REPAIR]['totalMarks'] == 20 and repair['totalMarks'] == 10
    assert repair['topicId'] == 'classical-studies-0-0'
    assert repair['additionalTopicIds'] == ['classical-studies-1-2']
    assert repair['rows'][0]['permittedMarks'] == list(range(11))
    for c in cards:
        assert ('conditionalMarks' in c) == (c['id'] in {'clas-2023-ol-q12', 'clas-2023-ol-q13', 'clas-2023-ol-q14', 'clas-2023-ol-q16'})
        assert c['tariffModel']['kind'] == 'fixed'
        assert sum(row['marks'] for row in c['rows']) == c['totalMarks']
    additions = [c for c in cards if c['id'] not in old]
    after = [copy.deepcopy(chosen.get(c['id'], c)) for c in before] + additions
    assert len(after) == 718 and len(additions) == 19
    assert [c for c in after if c['id'] in old and c['id'] != REPAIR] == [c for c in before if c['id'] != REPAIR]
    assert [c['id'] for c in after[:len(before)]] == [c['id'] for c in before]
    filings = original(FILINGS)
    prior_filings = copy.deepcopy(filings)
    assert len(filings['asks']) == 699
    for f in read('filings.json'):
        filings['asks'][f['id']] = [f['headings'], 'x']
    assert len(filings['asks']) == 718
    assert all(filings['asks'][id] == value for id, value in prior_filings['asks'].items() if id != REPAIR)
    refs = set()
    for c in additions:
        match = re.fullmatch(r'clas-(\d{4})-(hl|ol)-q(\d+)([a-z]?)(?:-[a-z]+)?', c['id'])
        assert match, c['id']
        year, level, number, part = match.groups()
        refs.add(f'{year} {level.upper()} Q{number}' + (f'({part})' if part else ''))
    exclusions = original(EXCLUSIONS)
    resolved = [e for e in exclusions if any(e['ref'] == ref or e['ref'].startswith(ref + '(') for ref in refs)]
    assert len(resolved) == 30, [e['ref'] for e in resolved]
    remaining = [e for e in exclusions if e not in resolved]
    outputs = [(MANIFEST, after), (FILINGS, filings), (EXCLUSIONS, remaining)]
    for path, data in outputs:
        assert json.loads((ROOT / path).read_text()) in [original(path), data], path
    if args.write:
        for path, data in outputs:
            options = {'separators': (',', ':')} if path == FILINGS else {'indent': 1 if path == EXCLUSIONS else 2}
            (ROOT / path).write_text(json.dumps(data, ensure_ascii=False, **options) + '\n')
        (REVIEW / 'resolved-exclusions.json').write_text(json.dumps(resolved, indent=2) + '\n')
        (REVIEW / 'authorized-repair-predecessor.json').write_text(json.dumps(old[REPAIR], indent=2, ensure_ascii=False) + '\n')
    proof = dict(base=BASE, sourceSelectionSha256=sha(REVIEW / 'source-selection.json'),
                 authoredBefore=699, authoredAfter=718, exactPriorObjectsAndOrder=698,
                 authorizedRepairIDs=[REPAIR], exactAcceptedNewObjects=19,
                 previousFilingsPreserved=698, excludedSourceAsksResolved=30,
                 runtimeAccepted=False, approvedVisualAccepted=False, liveAccepted=False,
                 written=args.write)
    (REVIEW / 'authoring-proof.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof))
if __name__ == '__main__':
    main()
