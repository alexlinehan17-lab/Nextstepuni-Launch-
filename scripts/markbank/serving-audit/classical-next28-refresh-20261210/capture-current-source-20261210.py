#!/usr/bin/env python3
"""Capture a clean commit, optionally proving #521 preserves current main.

Run via heavy.sh. First capture the footer-containing main commit as the baseline;
then run against the integrated, regenerated #521 commit with that baseline/receipt.
Deck and total counts are derived from current main, never the old 95-deck receipt.
"""
import argparse
import datetime
import hashlib
import json
import pathlib
import shutil
import subprocess

p = argparse.ArgumentParser()
p.add_argument('--checkout', type=pathlib.Path, required=True)
p.add_argument('--head', required=True)
p.add_argument('--output', type=pathlib.Path, required=True)
p.add_argument('--receipt', type=pathlib.Path, required=True)
p.add_argument('--baseline', type=pathlib.Path)
p.add_argument('--baseline-receipt', type=pathlib.Path)
a = p.parse_args()
root = a.checkout.resolve()
assert not a.output.exists() and not a.receipt.exists(), 'Preserve prior captures'
assert bool(a.baseline) == bool(a.baseline_receipt)
assert shutil.disk_usage(root).free >= 8 * 1024**3, 'Local heavy-work disk floor'
git = lambda *args: subprocess.check_output(['git', *args], cwd=root, text=True).strip()
sha = lambda b: hashlib.sha256(b).hexdigest()
paths = git('ls-files', 'components', 'data', 'utils', 'types').splitlines()
paths = [name for name in paths if pathlib.Path(name).suffix in {'.ts', '.tsx', '.js', '.jsx', '.mjs', '.json', '.css'}]

def bindings():
    assert git('rev-parse', 'HEAD') == a.head
    assert not git('status', '--porcelain', '-uno'), 'Capture only a clean committed product'
    return {name: sha((root / name).read_bytes()) for name in paths}

before = bindings()
helper = root / 'scripts/markbank/serving-audit/capture-source.mjs'
helper_sha = sha(helper.read_bytes())
subprocess.run(['node', str(helper), str(a.output.resolve())], cwd=root, check=True)
assert before == bindings()
new = json.loads(a.output.read_text())
keys = lambda deck: (deck['subjectId'], deck['level'])
new_keys = [keys(deck) for deck in new['decks']]
assert len(new_keys) == len(set(new_keys))
for deck in new['decks']:
    assert deck['loadedCount'] == len(deck['cards']) == deck['advertisedCount'], keys(deck)
    assert not deck['missingFromMenu'] and not deck['misroutedMenuTopics'], keys(deck)
    assert not deck['missingFromStudio'], keys(deck)
comparison = None
if a.baseline:
    prior_receipt = json.loads(a.baseline_receipt.read_text())
    assert prior_receipt['sourceSha256'] == sha(a.baseline.read_bytes())
    subprocess.run(['git', 'merge-base', '--is-ancestor', prior_receipt['head'], a.head], cwd=root, check=True)
    old = json.loads(a.baseline.read_text())
    assert [keys(deck) for deck in old['decks']] == new_keys
    source = json.loads((root / 'scripts/markbank/authoring/reviews/classical-2011-higher-next28-20261203/cards.json').read_text())
    ids = {card['id'] for card in source}
    assert len(ids) == 28
    additions = []
    for prior, after in zip(old['decks'], new['decks']):
        if keys(prior) == ('classical-studies', 'higher'):
            assert not (ids & {card['id'] for card in prior['cards']})
            assert [card for card in after['cards'] if card['id'] not in ids] == prior['cards']
            additions = [card for card in after['cards'] if card['id'] in ids]
            assert {card['id'] for card in additions} == ids
            assert after['loadedCount'] == prior['loadedCount'] + len(ids)
        else:
            assert after == prior, keys(prior)
    assert len(additions) == 28
    comparison = {
        'base': prior_receipt['head'], 'baselineSha256': prior_receipt['sourceSha256'],
        'preservedWholeObjects': sum(deck['loadedCount'] for deck in old['decks']),
        'additions': additions, 'unchangedOtherDecks': len(old['decks']) - 1,
    }
receipt = {
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'status': 'PASS_CURRENT_MAIN_PRESERVATION' if comparison else 'PASS_CURRENT_MAIN_BASELINE_CAPTURE',
    'head': a.head, 'sourceSha256': sha(a.output.read_bytes()),
    'helperSha256': helper_sha, 'bindings': before,
    'decks': len(new['decks']), 'subjects': len({deck['subjectId'] for deck in new['decks']}),
    'cards': sum(deck['loadedCount'] for deck in new['decks']), 'comparison': comparison,
    'limits': 'Source capture and whole-object preservation only; visual review, independent review, required CI and live proof remain separate.',
}
a.receipt.write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({key: value for key, value in receipt.items() if key not in {'bindings', 'comparison'}}))
