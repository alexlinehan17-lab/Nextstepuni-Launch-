#!/usr/bin/env python3
"""Remote-only current-main merge/rebuild for Classical #521.

Produces a bounded, reviewable Git bundle; never pushes, deploys or edits shared
code. The harness lives outside the app checkout and is never part of its tree.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--checkout', type=pathlib.Path, required=True)
parser.add_argument('--config', type=pathlib.Path, required=True)
parser.add_argument('--helpers', type=pathlib.Path, required=True)
parser.add_argument('--output', type=pathlib.Path, required=True)
a = parser.parse_args()
assert os.environ.get('GITHUB_ACTIONS') == 'true', 'Do not run heavy refresh on the Mac'
root, helpers, out = a.checkout.resolve(), a.helpers.resolve(), a.output.resolve()
assert not out.exists(), 'Preserve prior run output'
out.mkdir(parents=True)
cfg = json.loads(a.config.read_text())
repo = 'alexlinehan17-lab/Nextstepuni-Launch-'
canonical = cfg['canonicalHead']
main, footer, base = cfg['main'], cfg['footerMerge'], cfg['mergeBase']
known_main = cfg['locallyAvailableMain']
assert canonical == 'ac3e50e0d95dff9828e0a9ae44c3eda8fc85b867'
assert base == 'b303024a12345a8244d1d40bf96eee719386dbc8'
assert all(re.fullmatch(r'[0-9a-f]{40}', value) for value in [main, footer, base, canonical, known_main])
assert re.fullmatch(r'[0-9a-f]{64}', cfg['mergedStatusNoticeSha256'])
sha = lambda body: hashlib.sha256(body).hexdigest()
assert sha((helpers / 'merged-status-notice.txt').read_bytes()) == cfg['mergedStatusNoticeSha256']
steps = []

def git(*args):
    return subprocess.check_output(['git', *args], cwd=root, text=True).strip()

def api(path):
    return json.loads(subprocess.check_output(['gh', 'api', f'repos/{repo}/{path}'], text=True))

def run(name, command, allowed=(0,), env=None):
    path = out / (name + '.log')
    with path.open('w') as stream:
        result = subprocess.run(command, cwd=root, stdout=stream, stderr=subprocess.STDOUT,
                                env={**os.environ, **(env or {})})
    steps.append({'name': name, 'exitCode': result.returncode, 'logSha256': sha(path.read_bytes())})
    (out / 'steps.json').write_text(json.dumps(steps, indent=2) + '\n')
    print(name, result.returncode, flush=True)
    assert result.returncode in allowed, f'{name} failed; see retained log'
    return result.returncode

pr = api('pulls/571')
assert pr['merged'] is True and pr['merge_commit_sha'] == footer
test_fix = api('pulls/572')
assert test_fix['merged'] is True and test_fix['merge_commit_sha'] == cfg['footerTestMerge']
hebrew = api('pulls/569')
assert hebrew['merged'] is True and hebrew['merge_commit_sha'] == cfg['hebrewMerge']
picture_gate = api('pulls/573')
assert picture_gate['merged'] is True and picture_gate['merge_commit_sha'] == cfg['pictureGateMerge']
picture_dupes = api('pulls/574')
assert picture_dupes['merged'] is True and picture_dupes['merge_commit_sha'] == cfg['pictureDuplicateMerge']
assert api('git/ref/heads/main')['object']['sha'] == main, 'Refresh inputs to the new current main'
assert api('pulls/521')['head']['sha'] == canonical, 'Do not replace an advanced owner branch'
assert api(f'compare/{footer}...{main}')['status'] in ['ahead', 'identical']
comparison = api(f'compare/{canonical}...{main}')
assert comparison['merge_base_commit']['sha'] == base, 'Review a changed merge base'
assert git('rev-parse', 'HEAD') == canonical
assert not git('status', '--porcelain', '-uno')
# These fetches are confined to the ephemeral runner. No full history is needed:
# merge-tree takes the independently verified common base explicitly.
run('fetch-reviewed-main-and-base', ['git', '-c', 'gc.auto=0', 'fetch', '--no-tags',
                                    '--depth=50', '--filter=blob:none', 'origin', main, base, known_main])
subprocess.run(['git', 'merge-base', '--is-ancestor', known_main, main], cwd=root, check=True)
run('checkout-main-baseline', ['git', 'checkout', '--detach', main])
# The census's 66 original PDFs are ignored app inputs. Reproduce the complete
# existing corpus on the runner; never replace it with a smaller denominator.
inventory = json.loads((helpers / 'census-papers.json').read_text())
papers = root / 'examiner-reports/classical-studies/papers'
papers.mkdir(parents=True, exist_ok=True)
assert not list(papers.iterdir())
for item in inventory['files']:
    source = (helpers if item['source'] == 'harness' else root) / item['path']
    assert source.stat().st_size == item['bytes']
    assert sha(source.read_bytes()) == item['sha256']
    shutil.copyfile(source, papers / item['name'])
actual_inventory = sorted(f'{p.name}:{p.stat().st_size}' for p in papers.iterdir())
paper_binding = {'count': len(actual_inventory),
                 'hash': sha('\n'.join(actual_inventory).encode())[:16]}
assert paper_binding == inventory['baselineBinding']
assert paper_binding == json.loads((root / 'scripts/markbank/coverage-baseline.json').read_text())['classical-studies']['papers']
(out / 'census-inputs-receipt.json').write_text(json.dumps({
    'files': inventory['files'], 'baselineBinding': paper_binding,
    'allOriginalBytesVerified': True, 'source': 'Existing owner corpus; no network paper fetch or source substitution'}, indent=2) + '\n')
run('dependencies', ['npm', 'ci'])
run('callable-test-dependencies', ['npm', 'ci', '--prefix', 'functions'])
assert not git('status', '--porcelain', '-uno')
run('capture-current-main', ['python3', str(helpers / 'capture-current-source-20261210.py'),
    '--checkout', str(root), '--head', main, '--output', str(out / 'main-source.json'),
    '--receipt', str(out / 'main-source-receipt.json')])

result = subprocess.run(['git', '-c', 'gc.auto=0', 'merge-tree', '--write-tree', '--name-only',
                         '-z', '--merge-base=' + base, canonical, main], cwd=root, capture_output=True)
(out / 'merge-tree.stdout').write_bytes(result.stdout)
(out / 'merge-tree.stderr').write_bytes(result.stderr)
assert result.returncode in [0, 1]
fields = result.stdout.decode().split('\0')
tree = fields[0]
assert re.fullmatch(r'[0-9a-f]{40}', tree)
conflicts = fields[1:fields.index('', 1)] if result.returncode else []
generated = [
    'components/MarkBank/cards/classical-studies/higher.ts',
    'components/MarkBank/cards/sizes.json',
    'components/landing/subjectShowcase.json',
    'data/atlasModel/classical-studies.json',
    'scripts/markbank/coverage-baseline.json',
    'test/fixtures/atlasModelKnownMisses.json',
    'components/MarkBank/cards/pictures/classical-studies.json',
    'scripts/markbank/pictures/verify-receipt.json',
]
assert set(conflicts) <= set(generated), f'Unreviewed non-generated conflict: {conflicts}'
run('materialize-native-merge-tree', ['git', 'read-tree', '--reset', '-u', tree])
# Generated conflicts are never manually combined. Start from the exact current
# main versions, then rebuild from the merged authored inputs.
run('restore-generated-inputs-from-main', ['git', 'restore', '--source=' + main,
                                          '--staged', '--worktree', '--', *generated])
review = root / 'scripts/markbank/authoring/reviews/classical-2011-higher-next28-20261203'
assert sha((review / 'cards.json').read_bytes()) == 'e201d9aa01e722c20bce14837bfa8f5f50962ff009f48eb18342d795a4d84808'
assert sha((review / 'filings.json').read_bytes()) == 'e6055b630e399df10877afeae51e39322ba2204bc915ae2422b3d0b4b8d724ca'
cards = json.loads((review / 'cards.json').read_text())
filings = json.loads((review / 'filings.json').read_text())
ids = {card['id'] for card in cards}
assert len(ids) == len(cards) == len(filings) == 28
old_cards = json.loads(git('show', main + ':scripts/markbank/authored/classical-studies.json'))
new_cards = json.loads((root / 'scripts/markbank/authored/classical-studies.json').read_text())
assert not ids & {card['id'] for card in old_cards}
assert new_cards == old_cards + cards, 'Preserve all current authored objects and their order'
old_filings = json.loads(git('show', main + ':scripts/atlas-model/filings/classical-studies.json'))
new_filings = json.loads((root / 'scripts/atlas-model/filings/classical-studies.json').read_text())
expected_filings = json.loads(json.dumps(old_filings))
for filing in filings:
    assert filing['id'] not in expected_filings['asks']
    expected_filings['asks'][filing['id']] = [filing['headings'], 'x']
assert new_filings == expected_filings

run('regenerate-classical-deck', ['node', 'scripts/markbank/build-deck.mjs', 'scripts/markbank/authored/classical-studies.json'])
assert re.search(r'dropped[^\n]*\b0\b', (out / 'regenerate-classical-deck.log').read_text(), re.I)
run('regenerate-classical-atlas', ['node', 'scripts/atlas-model/build-ask-topics.mjs', 'classical-studies'])
run('regenerate-subject-showcase', ['node', 'scripts/build-subject-showcase.mjs'])
# Classical authoring is incomplete. Exit120 reports that known corpus state;
# it is not acceptance of a new source issue or a claim that the subject is done.
run('regenerate-classical-coverage', ['python3', 'scripts/markbank/authoring/reconcile.py',
    'classical-studies', '--baseline', 'write', '--json', str(out / 'classical-reconciliation.json')], allowed=(0, 120))
run('regenerate-atlas-presence', ['npx', '--no-install', 'vitest', 'run',
    'test/atlasModelChecks.test.ts', '-t', 'runs both checks across every subject', '--maxWorkers=1'],
    env={'ATLAS_MISSES_WRITE': '1'})

# All supplementary source downloads stay on this ephemeral runner, never the Mac.
import urllib.request, urllib.parse
extra = out.parent / 'classical574-picture-extra'
extra.mkdir(exist_ok=False)
extra_receipt = []
for item in cfg['extraPapers']:
    assert item['bytes'] < 24 * 1024**2
    target = extra / item['path']
    target.parent.mkdir(parents=True, exist_ok=True)
    url = 'https://firebasestorage.googleapis.com/v0/b/nextstepuni-app.firebasestorage.app/o/' + urllib.parse.quote(item['storagePath'], safe='') + '?alt=media'
    with urllib.request.urlopen(url, timeout=90) as response:
        assert response.status == 200
        body = response.read(item['bytes'] + 1)
    assert len(body) == item['bytes'] and sha(body) == item['sha256'], item['path']
    target.write_bytes(body)
    extra_receipt.append(item)
(out / 'picture-extra-source-receipt.json').write_text(json.dumps(extra_receipt, indent=2) + '\n')
picture_env = {'MARKBANK_PICTURES_EXTRA': str(extra), 'MARKBANK_PICTURES_CACHE': str(out.parent / 'classical574-layout-cache')}
run('regenerate-classical-pictures', ['python3', 'scripts/markbank/pictures/build.py', '--subject', 'classical-studies', '--jobs', '2'], env=picture_env)
# No new task in the reviewed28 needs a picture: rebuilding must retain exactly main's corrected214 entries.
picture_path = 'components/MarkBank/cards/pictures/classical-studies.json'
assert json.loads((root / picture_path).read_text()) == json.loads(git('show', main + ':' + picture_path))
run('verify-whole-bank-pictures', ['python3', 'scripts/markbank/pictures/verify.py'], env=picture_env)
verification_path = 'scripts/markbank/pictures/verify-receipt.json'
verification = json.loads((root / verification_path).read_text())
old_verification = json.loads(git('show', main + ':' + verification_path))
assert not verification['attached']['missing'] and not verification['unreadable']
for key in ['furniture', 'lead_ins', 'neighbours', 'wrong_page_repaired', 'files', 'cuts']:
    assert verification[key] == old_verification[key], ('Unexpected picture verification change', key)
(out / 'picture-verification.json').write_text(json.dumps(verification, indent=2) + '\n')

owned = set(git('diff', '--name-only', base, canonical).splitlines())
owned.add('scripts/markbank/pictures/verify-receipt.json')
# The generated delta must remain inside the original #521 scope.
changed = set(git('diff', '--name-only', main).splitlines())
assert changed <= owned, f'Unexpected generated/product changes: {sorted(changed - owned)}'
assert 'components/MarkBank/SessionScreen.tsx' not in changed
run('stage-only-regenerated-files', ['git', 'add', '--', *generated])
assert not git('diff', '--name-only'), 'Any unstaged generated change must be reviewed'
merged_tree = git('write-tree')
commit_env = {**os.environ, 'GIT_AUTHOR_NAME': 'Alex Linehan',
              'GIT_AUTHOR_EMAIL': '235176620+alexlinehan17-lab@users.noreply.github.com',
              'GIT_COMMITTER_NAME': 'Alex Linehan',
              'GIT_COMMITTER_EMAIL': '235176620+alexlinehan17-lab@users.noreply.github.com'}
merged = subprocess.check_output(['git', 'commit-tree', merged_tree, '-p', canonical, '-p', main,
    '-m', 'Merge current main and regenerate the reviewed Classical 2011 next28'],
    cwd=root, env=commit_env, text=True).strip()
subprocess.run(['git', 'update-ref', 'HEAD', merged, main], cwd=root, check=True)
assert not git('status', '--porcelain', '-uno')
assert git('rev-list', '--parents', '-n', '1', merged).split() == [merged, canonical, main]
(out / 'candidate-merge-receipt.json').write_text(json.dumps({
    'canonical': canonical, 'main': main, 'mergedHead': merged, 'mergedTree': merged_tree,
    'status': 'UNACCEPTED_CANDIDATE_BEFORE_REQUIRED_CHECKS'}, indent=2) + '\n')

run('required-targeted-tests', ['npx', '--no-install', 'vitest', 'run',
    'test/classical2011HigherNextBatch.test.tsx', 'test/markBankCardPreservation.test.ts',
    'test/curriculumRegistry.test.ts', 'test/markBankDeck.test.ts',
    'test/markBankPublishedAllocationFooter.test.tsx', 'test/markBankPublishedAllocations2011.test.tsx',
    'test/classicalStudiesExamTopics.test.ts', 'test/studyclixQuestionParity.test.ts',
    'test/classicalNumericAssessmentCompleteness.test.tsx',
    'test/markBankPicturesOnCard.test.ts', 'test/markBankPicturesOwnFigures.test.ts', '--maxWorkers=1'])
run('application-types', ['npm', 'run', 'typecheck'], env={'NODE_OPTIONS': '--max-old-space-size=6144'})
run('test-types', ['npm', 'run', 'typecheck:test'], env={'NODE_OPTIONS': '--max-old-space-size=6144'})
run('own-tests-lint', ['npx', '--no-install', 'eslint', 'test/classical2011HigherNextBatch.test.tsx',
                     'test/markBankCardPreservation.test.ts'])
run('capture-integrated-preservation', ['python3', str(helpers / 'capture-current-source-20261210.py'),
    '--checkout', str(root), '--head', merged, '--output', str(out / 'integrated-source.json'),
    '--receipt', str(out / 'integrated-source-receipt.json'), '--baseline', str(out / 'main-source.json'),
    '--baseline-receipt', str(out / 'main-source-receipt.json')])
run('export-current-runtime28', ['node', str(helpers / 'export-runtime-cards.mjs'), merged,
    str(out / 'runtime-cards.json'), str(out / 'runtime-receipt.json')])
assert not git('status', '--porcelain', '-uno')
subprocess.run(['git', 'update-ref', 'refs/heads/classical-reviewed-refresh', merged], cwd=root, check=True)
bundle = out / 'classical521-refresh.bundle'
run('create-bounded-bundle', ['git', '-c', 'gc.auto=0', 'bundle', 'create', str(bundle),
                            'refs/heads/classical-reviewed-refresh', '^' + canonical, '^' + known_main])
assert bundle.stat().st_size <= 32 * 1024**2, 'Never download an unexpectedly large bundle'
run('verify-bundle', ['git', 'bundle', 'verify', str(bundle)])
assert sum(p.stat().st_size for p in out.iterdir() if p.is_file()) < 256 * 1024**2
receipt = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'status': 'REMOTE_MERGE_REBUILD_AND_PRESERVATION_PASS_NOT_UI_OR_RELEASE_ACCEPTANCE',
    'footerTestMerge': cfg['footerTestMerge'], 'hebrewMerge': cfg['hebrewMerge'],
    'pictureGateMerge': cfg['pictureGateMerge'], 'pictureDuplicateMerge': cfg['pictureDuplicateMerge'],
    'canonical': canonical, 'main': main, 'locallyAvailableMain': known_main, 'footerMerge': footer, 'mergeBase': base,
    'mergedHead': merged, 'mergedTree': merged_tree, 'conflictsRegenerated': conflicts,
    'productPathsChangedFromMain': sorted(changed), 'authoredCardsPreserved': len(old_cards),
    'authoredCardsAdded': 28, 'mainAtCompletion': api('git/ref/heads/main')['object']['sha'],
    'bundleBytes': bundle.stat().st_size, 'bundleSha256': sha(bundle.read_bytes()),
    'files': {p.name: {'bytes': p.stat().st_size, 'sha256': sha(p.read_bytes())}
              for p in sorted(out.iterdir()) if p.is_file()},
    'requiredNext': 'Inspect all changes; verify bounded bundle prerequisites and sparse-checkout size before local import. Run fresh current-main224-case visual QA, independent acceptance, latest-head required checks, serialized merge and live verification. Never merge the harness branch.'}
(out / 'refresh-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({key: receipt[key] for key in ['status', 'mergedHead', 'bundleBytes', 'bundleSha256']}))
