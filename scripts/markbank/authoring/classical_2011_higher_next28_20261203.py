#!/usr/bin/env python3
"""Import only the 28 exact source and control-eligible 2011 Higher tasks."""
from pathlib import Path
import argparse, copy, hashlib, json, subprocess

root = Path(__file__).resolve().parents[3]
review = root / 'scripts/markbank/authoring/reviews/classical-2011-higher-next28-20261203'
selection = json.loads((review / 'selection.json').read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--write', action='store_true')
args = parser.parse_args()
source = root / selection['sourceReview']
assert sha(source / 'source-manifest.json') == selection['sourceManifestSha256']
for entry in json.loads((source / 'source-manifest.json').read_text()):
    assert sha(source / entry['file']) == entry['sha256'], entry['file']
assert sha(review / 'cards.json') == selection['cardsSha256']
assert sha(review / 'filings.json') == selection['filingsSha256']
assert sha(review / 'audit-control-eligibility.json') == selection['sharedEligibilitySha256']
cards = json.loads((review / 'cards.json').read_text())
filings = json.loads((review / 'filings.json').read_text())
assert len(cards) == len(filings) == len(selection['addedCardIds']) == 28
assert [c['id'] for c in cards] == [f['id'] for f in filings] == selection['addedCardIds']
proposals = {}
frozen_filings = {}
for topic in selection['sourceTopics']:
    for c in json.loads((source / topic / 'cards-source-proposal.json').read_text()):
        assert c['id'] not in proposals
        proposals[c['id']] = c
    for f in json.loads((source / topic / 'author-filings-frozen.json').read_text())['filings']:
        frozen_filings[f['id']] = f
assert all(c == proposals[c['id']] for c in cards)
assert all(f == frozen_filings[f['id']] and f['headings'] for f in filings)
assert sum(c.get('answerPresentation') == 'reference' for c in cards) == 3
eligibility = json.loads((review / 'audit-control-eligibility.json').read_text())
assert [x['id'] for x in eligibility['rows']] == selection['addedCardIds']
assert all(x['eligibility'] == 'FITS_EXISTING_CONTROL_FAMILY' for x in eligibility['rows'])
for path in ['scripts/markbank/authored/classical-studies.json', 'scripts/atlas-model/filings/classical-studies.json']:
    before = json.loads(subprocess.check_output(['git', 'show', selection['base'] + ':' + path], cwd=root))
    after = copy.deepcopy(before)
    if '/authored/' in path:
        assert len(before) == selection['previousClassical'] == 737
        assert not set(selection['addedCardIds']) & {c['id'] for c in before}
        after += cards
        assert len(after) == selection['expectedClassical'] == 765
    else:
        assert len(before['asks']) == selection['previousClassical']
        assert not set(selection['addedCardIds']) & set(before['asks'])
        for filing in filings:
            after['asks'][filing['id']] = [filing['headings'], 'x']
        assert len(after['asks']) == selection['expectedClassical']
    assert json.loads((root / path).read_text()) in [before, after]
    if args.write:
        options = {'indent': 2} if '/authored/' in path else {'separators': (',', ':')}
        (root / path).write_text(json.dumps(after, ensure_ascii=False, **options) + '\n')
print('Verified exactly28 additions; all737 previous whole objects/order/filings retained. Own runtime/UI/live acceptance remains required.')
