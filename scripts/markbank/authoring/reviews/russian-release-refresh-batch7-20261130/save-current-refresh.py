"""Save verified Russian release refresh evidence; commit and push stay explicit."""
from pathlib import Path
from datetime import datetime, timezone
import json, os, re, shutil, subprocess, sys

root = Path.cwd()
batch = int(sys.argv[1])
remote_checks = len(sys.argv) > 2 and sys.argv[2] == '--draft-remote-checks'
remote_build = remote_checks or (len(sys.argv) > 2 and sys.argv[2] == '--draft-remote-build')
prs = {7: 447, 8: 451, 9: 452}
assert batch in prs
branch = f'codex/russian-batch{batch}-20261129'
def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()
def read(path):
    return json.loads(path.read_text())
assert root.name == 'Nextstepuni-Russian-Release-20261119'
assert git('branch', '--show-current') == branch
review = root / f'scripts/markbank/authoring/reviews/russian-release-refresh-batch{batch}-20261130'
if remote_checks:
    prior = read(review/'generate-results.json')
    assert {x['check'] for x in prior['results']} == {'reviewed-deck','deck','tags','model','showcase','landing','reconcile','known-misses'}
    assert all(x['exitCode'] == 0 for x in prior['results'])
    with (review/'cardlint.log').open('w') as output:
        lint = subprocess.run(['python3','scripts/markbank/authoring/ru_cardlint.py'],stdout=output,stderr=subprocess.STDOUT).returncode
    assert lint == 0
    verified = {'main':prior['main'],'results':prior['results']+[{'check':'cardlint','exitCode':0}],'checkedAt':datetime.now(timezone.utc).isoformat(),'distRemoved':not(root/'dist').exists(),'testFiles':0,'fullChecksPendingGitHub':True,'productionBuildPendingGitHub':True}
    (review/'local-check-status.json').write_text(json.dumps(verified,indent=2)+'\n')
elif remote_build:
    prior = read(review/'verify-results.json')
    checks = {x['check']:x['exitCode'] for x in prior['results']}
    assert all(checks.get(name) == 0 for name in ['cardlint','subject-checks','typecheck','typecheck-test'])
    assert set(checks) <= {'cardlint','subject-checks','typecheck','typecheck-test','build'}
    assert checks.get('build') in [None, 1]
    assert prior.get('productionBuildPendingGitHub') is True or 'ENOSPC' in (review/'build.log').read_text()
    assert not (root/'dist').exists()
    count = int(re.search(r'Test Files\s+(\d+) passed',(review/'subject-checks.log').read_text())[1])
    verified = {'main':prior['main'],'results':prior['results'],'checkedAt':prior['time'],'distRemoved':True,'testFiles':count,'productionBuildPendingGitHub':True}
    (review/'local-check-status.json').write_text(json.dumps(verified,indent=2)+'\n')
else:
    verified = read(review / 'verified.json')
pin = verified['main']
assert git('rev-parse', 'MERGE_HEAD') == pin
assert not git('diff', '--name-only', '--diff-filter=U')
if not remote_build:
    assert {x['check'] for x in verified['results']} == {'cardlint', 'subject-checks', 'typecheck', 'typecheck-test', 'build', 'whitespace'}
    assert all(x['exitCode'] == 0 for x in verified['results'])
assert verified['distRemoved'] and not (root / 'dist').exists()
if remote_checks:
    passed = 0
else:
    log = (review / 'subject-checks.log').read_text()
    passed = int(re.search(r'Tests\s+(\d+) passed', log)[1])
    assert int(re.search(r'Test Files\s+(\d+) passed', log)[1]) == verified['testFiles']
runtime = 'components/MarkBank/cards/russian/reviewed.json'
union = read(review / 'russian-runtime-union.json')
assert union['branchBeforeMerge'] == git('rev-parse', 'HEAD')
def snapshot(ref):
    cards = json.loads(subprocess.check_output(['git', 'show', f'{ref}:{runtime}']))
    assert len(cards) == len({c['id'] for c in cards})
    return {c['id']: c for c in cards}
ancestor, own, incoming = map(snapshot, [union['commonBase'], union['branchBeforeMerge'], pin])
expected = dict(incoming)
for cid, card in own.items():
    if card != ancestor.get(cid):
        assert incoming.get(cid) in [ancestor.get(cid), card, None], cid
        expected[cid] = card
actual = read(root / runtime)
assert len(actual) == len({c['id'] for c in actual})
assert {c['id']: c for c in actual} == expected
def old(path):
    return json.loads(subprocess.check_output(['git', 'show', f'{pin}:{path}']))
for path in ['components/MarkBank/cards/sizes.json', 'scripts/markbank/coverage-baseline.json']:
    assert {k:v for k,v in read(root/path).items() if k != 'russian'} == {k:v for k,v in old(path).items() if k != 'russian'}
for path,key in [('components/landing/subjectShowcase.json','id'),('data/paperTrail/paperTopicTags.json','subjectId')]:
    assert [v for v in read(root/path) if v[key]!='russian'] == [v for v in old(path) if v[key]!='russian']
runtime_tags = 'data/paperTrail/paperTopicTags-runtime.json'
compact, compact_before = read(root/runtime_tags), old(runtime_tags)
assert {k:v for k,v in compact.items() if k!='papers'} == {k:v for k,v in compact_before.items() if k!='papers'}
russian_index = compact['subjects'].index('russian')
assert [row for row in compact['papers'] if row[0]!=russian_index] == [row for row in compact_before['papers'] if row[0]!=russian_index]
ts_path = 'data/paperTrail/topicTags.ts'
before_ts = subprocess.check_output(['git','show',f'{pin}:{ts_path}'],text=True)
without_counts = lambda text: re.sub(r' — \d+ papers, \d+ questions\.', '', text)
assert without_counts((root/ts_path).read_text()) == without_counts(before_ts)
known_path = 'test/fixtures/atlasModelKnownMisses.json'
known, before = read(root/known_path), old(known_path)
for key in ['cards','questions']:
    assert {k:v for k,v in known[key].items() if k!='russian'} == {k:v for k,v in before[key].items() if k!='russian'}
    assert set(known[key]['russian']) <= set(before[key]['russian'])
assert not known['cards']['russian']
assert len(known['questions']['russian']) == (0 if batch==8 else 3)
changed = git('diff',pin,'--name-only','--','components/MarkBank/cards','scripts/markbank/authored').splitlines()
assert set(changed) <= {'components/MarkBank/cards/russian/reviewed.json','scripts/markbank/authored/russian-reviewed.json','components/MarkBank/cards/sizes.json'}
application = git('diff',pin,'--name-only','--','components','data','types','src','App.tsx','pages').splitlines()
assert set(application) <= {'components/MarkBank/cards/russian/reviewed.json','components/MarkBank/cards/sizes.json','components/landing/subjectShowcase.json','data/atlasModel/russian.json','data/paperTrail/paperTopicTags-runtime.json','data/paperTrail/paperTopicTags.json','data/paperTrail/topicTags.ts'}, application
(review/'final-preservation.json').write_text(json.dumps({'main':pin,'checkedAt':datetime.now(timezone.utc).isoformat(),'runtimeExactApprovedUnion':True,'otherSubjectCardFilesByteIdentical':True,'otherSubjectGeneratedEntriesIdentical':True,'compactTagDictionariesIdentical':True,'compactOtherSubjectPapersIdentical':True,'generatedTypeScriptChangesOnlyCounts':True,'sharedApplicationCodeIdentical':True,'runtimeCards':len(actual)},indent=2)+'\n')
shutil.copy2(Path(__file__).resolve(), review/'save-current-refresh.py')
build_statement = ('The local production build failed with ENOSPC, or was deferred after that failure was reproduced on the other refreshed branches. The original available failure logs are retained. The PR remains draft pending a successful production build on its exact head in the existing GitHub workflow; no local build pass is claimed.' if remote_build else 'The production build passes.')
checks_statement = ('Card checks, regeneration, reconciliation, model checks and exact card preservation pass. The full regression suite and both type checks on this refreshed head are pending in the GitHub workflow.' if remote_checks else f'All {verified["testFiles"]} test files / {passed:,} tests pass, both type checks pass, and card checks pass.')
(review/'README.md').write_text(f'''Main `{pin}`, including Russian #446, was merged once into `{branch}`. Source conflicts were resolved by preserving the exact disjoint combination of approved card changes and notice records. Generated files were rebuilt with their generators; none was resolved by hand.

{checks_statement} {build_statement} The worktree's dist directory is removed. Raw results and logs are retained here, including previous failures where present.

The Russian runtime again matches the exact union of incoming main and the submitted subject changes: {len(actual):,} cards on this branch. Every other subject's card files are byte-identical to incoming main; other-subject counts, showcase entries, tags and known-miss lists are preserved. Shared application code matches incoming main. Russian has {len(known['cards']['russian'])} card-to-Atlas gaps and {len(known['questions']['russian'])} Atlas-to-card gaps on this branch. Three remaining question gaps, where present, are the 2011 Higher summary sections supplied by #451.

All seventeen previously outstanding paper rechecks have been submitted across the Russian PRs. This branch is not the complete combined subject: #447, #451 and #452 remain separate submissions. The full source-task audit separately covers 1,496 asks across the 33 saved sittings. Shared scoring faults, the student-visible same-heading route, recording playback and current archive verification remain open. These passing checks do not establish those requirements or production completion. Codex has not merged to main or deployed.
''')
resume_path = root/'scripts/markbank/authoring/reviews/russian-resume-20261129/resume.json'
resume = read(resume_path)
resume['releaseRefresh'] = {'main':pin,'preMergeHead':union['branchBeforeMerge'],'checksPassed':passed,'testFiles':verified['testFiles'],'verifiedAt':verified['checkedAt'],'reviewPath':str(review.relative_to(root)),'phase':'Local source checks complete; push draft for exact-head GitHub checks' if remote_build else 'Local verification complete; commit and push next','productionBuildPendingGitHub':remote_build,'fullChecksPendingGitHub':remote_checks}
resume['updatedAt'] = datetime.now(timezone.utc).isoformat()
resume['pullRequest'] = {'number':prs[batch],'url':f'https://github.com/alexlinehan17-lab/Nextstepuni-Launch-/pull/{prs[batch]}','status':'Draft pending GitHub production build after local ENOSPC; source checks passed.' if remote_build else 'Refreshed against main including #446; local verification complete, commit/push next.'}
pending = resume.get('submittedPendingMainBatches', [])
inherited = [b for b in pending if b['number'] == 446]
for record in inherited:
    record['state'] = f'Merged into incoming main {pin}; inherited by this refresh.'
if inherited:
    resume['mergedDuringReleaseRefresh'] = inherited
    resume['submittedPendingMainBatches'] = [b for b in pending if b['number'] != 446]
resume['otherActiveWork'] = 'LCVP #455–#459 submitted: 905 paper-counted asks in the combined source candidate; shared repairs and coordinator release remain. Classical Studies measurement is ongoing in #460.'
resume['next'] = 'Commit/push this verified refresh and post its head for the coordinator. Keep all Russian/LCVP release, scoring, visible navigation, archive and recording requirements open; continue Classical Studies paper measurement.'
resume['verification'] = os.path.relpath(review/('local-check-status.json' if remote_build else 'verified.json'), resume_path.parent)
resume_path.write_text(json.dumps(resume,ensure_ascii=False,indent=2)+'\n')
subprocess.run(['git','add','-u'],check=True)
subprocess.run(['git','add',str(review.relative_to(root))],check=True)
logs = [str(p.relative_to(root)) for p in sorted(review.rglob('*.log'))]
if logs: subprocess.run(['git','add','-f',*logs],check=True)
whitespace_paths = ['.',':(exclude)**/*.log',':(exclude)**/*.log.txt']
# This raw merge-conflict patch preserves the original whitespace as evidence.
if (review/'initial-helper-conflicts.diff').exists():
    whitespace_paths.append(f':(exclude){review.relative_to(root)}/initial-helper-conflicts.diff')
subprocess.run(['git','diff','--cached','--check',pin,'--',*whitespace_paths],check=True)
print(json.dumps({'batch':batch,'pr':prs[batch],'main':pin,'testsPassed':passed,'testFiles':verified['testFiles'],'review':str(review.relative_to(root)),'readyToCommit':True,'productionBuildPendingGitHub':remote_build,'fullChecksPendingGitHub':remote_checks}))
