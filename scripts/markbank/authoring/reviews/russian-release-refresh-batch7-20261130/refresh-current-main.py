"""Regenerate one Codex subject after the coordinator's 30 November late release.

Run through tools/heavy.sh. Does not merge, commit, push or deploy.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, os, re, shutil, subprocess

ap = argparse.ArgumentParser()
ap.add_argument('subject', choices=['lcvp', 'russian'])
ap.add_argument('phase', choices=['generate', 'verify', 'finish'])
ap.add_argument('--main', required=True)
args = ap.parse_args()
root = Path.cwd()
subject = args.subject
atlas = 'link-modules' if subject == 'lcvp' else subject
pin = args.main
assert re.fullmatch(r'[0-9a-f]{40}', pin)
branch = subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip()
assert branch in ['codex/russian-batch7-20261129']
assert subject == 'russian'
review = root / 'scripts/markbank/authoring/reviews/russian-release-refresh-batch7-20261130'
review.mkdir(parents=True, exist_ok=True)
assert root.name == {'lcvp': 'Nextstepuni-LCVP-Release-20261119', 'russian': 'Nextstepuni-Russian-Release-20261119'}[subject]
def git(*a):
    return subprocess.check_output(['git', *a], text=True).strip()
assert git('rev-parse', 'MERGE_HEAD') == pin
holder = int(Path('/private/tmp/claude-501/nsu-heavy.lock/pid').read_text())
pid = os.getpid()
ancestors = []
while pid > 1:
    ancestors.append(pid)
    pid = int(subprocess.check_output(['ps', '-o', 'ppid=', '-p', str(pid)]))
assert holder in ancestors, 'Run through tools/heavy.sh'
results = []
def run(name, command, accepted=(0,), env=None):
    power = subprocess.check_output(['pmset', '-g', 'batt'], text=True)
    charge = re.search(r'(\d+)%', power)
    assert 'AC Power' in power or (charge and int(charge[1]) > 25), power
    with (review / f'{name}.log').open('w') as f:
        code = subprocess.run(command, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}).returncode
    results.append({'check': name, 'exitCode': code})
    (review / f'{args.phase}-results.json').write_text(json.dumps({'main': pin, 'subject': subject, 'time': datetime.now(timezone.utc).isoformat(), 'results': results}, indent=2)+'\n')
    print(name, code, flush=True)
    if code not in accepted:
        print((review / f'{name}.log').read_text()[-6000:], flush=True)
        raise SystemExit(code or 1)
    return code
def read(p): return json.loads((root / p).read_text())
def old(p): return json.loads(subprocess.check_output(['git', 'show', f'{pin}:{p}']))
vitest = ['node', 'node_modules/vitest/vitest.mjs', 'run']
workers = ['--maxWorkers=1', '--pool=threads']
if args.phase == 'generate':
    for source_kind in ['papers', 'schemes']:
        assert list((root / 'examiner-reports/russian' / source_kind).glob('*.pdf')), ('Missing saved PDF aliases', source_kind)
    branch_tip = git('rev-parse', 'ORIG_HEAD')
    common_base = git('merge-base', branch_tip, pin)
    runtime_path = 'components/MarkBank/cards/russian/reviewed.json'
    def snapshot(ref):
        cards = json.loads(subprocess.check_output(['git', 'show', ref + ':' + runtime_path]))
        assert len(cards) == len({c['id'] for c in cards})
        return {c['id']: c for c in cards}
    ancestor, branch_cards, main_cards = map(snapshot, [common_base, branch_tip, pin])
    assert ancestor.keys() <= branch_cards.keys() and ancestor.keys() <= main_cards.keys()
    expected_cards = dict(main_cards)
    for cid, card in branch_cards.items():
        if card != ancestor.get(cid):
            assert main_cards.get(cid) in [ancestor.get(cid), card, None], ('Overlapping Russian card changes need inspection', cid)
            expected_cards[cid] = card
    generated = ['components/MarkBank/cards/sizes.json', 'components/landing/subjectShowcase.json',
        'data/paperTrail/paperTopicTags.json', 'data/paperTrail/paperTopicTags-runtime.json',
        'data/paperTrail/topicLabels.json', 'data/paperTrail/topicTags.ts',
        'scripts/markbank/coverage-baseline.json', 'test/fixtures/atlasModelKnownMisses.json',
        'test/fixtures/studyclixModelTopicDifferences.json', f'data/atlasModel/{subject}.json',
        'data/atlasModel/headings.json', 'public/assets/landing/ask/topics.json']
    # Replace entire generated files with incoming main before their generators run.
    subprocess.run(['git', 'checkout', pin, '--', *generated], check=True)
    if subject == 'russian':
        run('reviewed-deck', ['node', 'scripts/markbank/build-russian-reviewed.mjs'])
    else:
        run('original-source', ['python3', 'scripts/markbank/authoring/lcvp_validate_2014_source.py'])
    run('deck', ['node', 'scripts/markbank/build-deck.mjs', f'scripts/markbank/authored/{subject}.json'])
    run('tags', ['node', 'scripts/paper-trail/topic-tags/build-tags.mjs', '--subject', atlas])
    run('model', ['node', 'scripts/atlas-model/build-ask-topics.mjs', subject])
    run('showcase', ['node', 'scripts/build-subject-showcase.mjs'])
    run('landing', ['node', 'scripts/landing/ask-topics.mjs'])
    run('reconcile', ['python3', 'scripts/markbank/authoring/reconcile.py', subject, '--baseline', 'write', '--json', str(review/'ledger.json')], tuple(range(121)))
    ledger = read(str((review/'ledger.json').relative_to(root)))
    expected = min(ledger['open']+len(ledger['orphans'])+len(ledger['unparsed'])+len(ledger['staleExclusions']), 120)
    assert results[-1]['exitCode'] == expected
    if subject == 'lcvp':
        sitting = [p for p in ledger['papers'] if p['year'] == 2014]
        assert len(sitting) == 1 and sitting[0]['covered'] == sitting[0]['leaves'] == 39 and not sitting[0]['open'] and sitting[0]['excluded'] == 0
        asks = read('scripts/atlas-model/filings/lcvp.json')['asks']
        assert len([c for c in asks if c.startswith('lcvp-2014-')]) == 45
    else:
        assert ledger['open'] == 0 and not ledger['excluded'] and not ledger['orphans'] and not ledger['unparsed'] and not ledger['staleExclusions']
    run('known-misses', vitest+['test/atlasModelChecks.test.ts', '-t', 'runs both checks across every subject']+workers, env={'ATLAS_MISSES_WRITE':'1'})
    if subject == 'lcvp':
        # This writer checks its startup snapshot after writing; the next verify run reads the regenerated file.
        run('study-heading-list', vitest+['test/studyclixQuestionParity.test.ts']+workers, accepted=(0,1), env={'STUDYCLIX_MODEL_DIFFERENCES_WRITE':'1','STUDYCLIX_MODEL_REFILED':'link-modules'})
    for path in ['components/MarkBank/cards/sizes.json', 'scripts/markbank/coverage-baseline.json']:
        assert {k:v for k,v in read(path).items() if k!=subject} == {k:v for k,v in old(path).items() if k!=subject}, path
    for path, key in [('components/landing/subjectShowcase.json','id'), ('data/paperTrail/paperTopicTags.json','subjectId')]:
        assert [v for v in read(path) if v[key]!=atlas] == [v for v in old(path) if v[key]!=atlas], path
    known=read('test/fixtures/atlasModelKnownMisses.json'); before=old('test/fixtures/atlasModelKnownMisses.json')
    for key, own in [('cards',subject),('questions',atlas)]:
        assert {k:v for k,v in known[key].items() if k!=own} == {k:v for k,v in before[key].items() if k!=own}
    if subject=='russian':
        for key in ['cards','questions']:
            assert set(known[key][subject]) <= set(before[key][subject]), ('Russian known misses grew',key)
        assert len(known['cards'][subject]) == 0
        assert len(known['questions'][subject]) == (0 if 'batch8' in branch else 3)
    changed=git('diff',pin,'--name-only','--','components/MarkBank/cards','scripts/markbank/authored').splitlines()
    assert all(p=='components/MarkBank/cards/sizes.json' or p.startswith(f'components/MarkBank/cards/{subject}/') or p in [f'scripts/markbank/authored/{subject}.json',f'scripts/markbank/authored/{subject}-reviewed.json'] for p in changed), changed
    actual_cards = {c['id']: c for c in read(runtime_path)}
    assert actual_cards == expected_cards, 'Regeneration differs from the exact union of main and subject changes'
    (review/'russian-runtime-union.json').write_text(json.dumps({'main':pin, 'branchBeforeMerge':branch_tip, 'commonBase':common_base, 'expectedCards':len(expected_cards), 'exactUnionPreserved':True},indent=2)+'\n')
    (review/'preservation.json').write_text(json.dumps({'main':pin,'otherSubjectCardFilesByteIdentical':True,'otherSubjectBaselineSizesShowcaseTagsIdentical':True,'otherSubjectKnownMissesIdentical':True,'runtimeFilesChangedFromMain':changed,'subjectKnownCardMisses':len(known['cards'][subject]),'subjectKnownQuestionMisses':len(known['questions'][atlas])},indent=2)+'\n')
else:
    if subject=='lcvp':
        if args.phase=='verify': run('cardlint', ['python3','scripts/markbank/authoring/cardlint.py','lcvp'])
        tests=['test/markBankLcvp2014.test.ts','test/markBankLcvpDeferredSources.test.ts','test/markBankVideoMaterial.test.tsx','test/markBankHostedAudio.test.tsx','test/topicTagIntegrity.test.ts']
    else:
        if args.phase=='verify': run('cardlint',['python3','scripts/markbank/authoring/ru_cardlint.py'])
        tests=sorted(str(p) for p in Path('test').glob('russian*.test.*'))
    tests+=['test/atlasModelChecks.test.ts','test/atlasModelLink.test.ts','test/studyclixQuestionParity.test.ts','test/markBankCardPreservation.test.ts','test/markBankDeck.test.ts','test/markBankCoverage.test.ts','test/curriculumRegistry.test.ts','test/paperTrailAnswers.test.ts','test/paperTrailTopics.test.ts','test/subjectShowcase.test.ts','test/askThePapers.test.tsx']
    assert all(Path(t).is_file() for t in tests), tests
    if args.phase=='verify':
        run('subject-checks',vitest+tests+workers)
    else:
        prior=read(str((review/'verify-results.json').relative_to(root)))
        assert any(x['check']=='subject-checks' and x['exitCode']==0 for x in prior['results']), 'Prior focused suite must have passed'
        results.extend(x for x in prior['results'] if x['check'] in ['cardlint','subject-checks'])
    run('typecheck',['npm','run','typecheck'])
    run('typecheck-test',['npm','run','typecheck:test'])
    try: run('build',['npm','run','build'])
    finally: shutil.rmtree(root/'dist',ignore_errors=True)
    run('whitespace',['git','diff','--check'])
    (review/'verified.json').write_text(json.dumps({'main':pin,'subject':subject,'checkedAt':datetime.now(timezone.utc).isoformat(),'results':results,'distRemoved':not(root/'dist').exists(),'testFiles':len(tests),'mergedOrDeployed':False},indent=2)+'\n')
