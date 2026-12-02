"""Save a completed branch refresh; commit and push remain explicit steps."""
from pathlib import Path
from datetime import datetime, timezone
import json, re, shutil, subprocess, sys

root = Path.cwd()
plans = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
batch = int(sys.argv[1])
assert batch in (6, 7)
branch = f'codex/russian-batch{batch}-20261129'
def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()
assert root.name == 'Nextstepuni-Russian-Release-20261119'
assert git('branch', '--show-current') == branch
review = root / f'scripts/markbank/authoring/reviews/russian-evening-refresh-batch{batch}-20261129'
read = lambda path: json.loads(path.read_text())
verified = read(review / 'verified.json')
pin = verified['main']
assert git('rev-parse', 'MERGE_HEAD') == pin
assert not git('diff', '--name-only', '--diff-filter=U')
assert {x['check'] for x in verified['results']} == {'cardlint', 'subject-checks', 'typecheck', 'typecheck-test', 'build', 'whitespace'}
assert all(x['exitCode'] == 0 for x in verified['results'])
assert verified['distRemoved'] and not (root / 'dist').exists()
passed = int(re.search(r'Tests\s+(\d+) passed', (review / 'subject-checks.log').read_text())[1])
runtime = 'components/MarkBank/cards/russian/reviewed.json'
union = read(review / 'russian-runtime-union.json')
assert union['branchBeforeMerge'] == git('rev-parse', 'HEAD')
def snapshot(ref):
    return {c['id']: c for c in json.loads(subprocess.check_output(['git', 'show', f'{ref}:{runtime}']))}
ancestor, own, incoming = map(snapshot, [union['commonBase'], union['branchBeforeMerge'], pin])
expected = dict(incoming)
for cid, card in own.items():
    if card != ancestor.get(cid):
        assert incoming.get(cid) in [ancestor.get(cid), card, None], cid
        expected[cid] = card
assert {c['id']: c for c in read(root / runtime)} == expected
old = lambda path: json.loads(subprocess.check_output(['git', 'show', f'{pin}:{path}']))
for path in ['components/MarkBank/cards/sizes.json', 'scripts/markbank/coverage-baseline.json']:
    assert {k:v for k,v in read(root/path).items() if k != 'russian'} == {k:v for k,v in old(path).items() if k != 'russian'}
for path,key in [('components/landing/subjectShowcase.json','id'),('data/paperTrail/paperTopicTags.json','subjectId')]:
    assert [v for v in read(root/path) if v[key]!='russian'] == [v for v in old(path) if v[key]!='russian']
known_path = 'test/fixtures/atlasModelKnownMisses.json'
assert read(root/known_path) == old(known_path)
changed = git('diff',pin,'--name-only','--','components/MarkBank/cards','scripts/markbank/authored').splitlines()
assert set(changed) <= {'components/MarkBank/cards/russian/reviewed.json','scripts/markbank/authored/russian-reviewed.json','components/MarkBank/cards/sizes.json'}
for name in ['refresh-evening-main.py','save-evening-refresh.py']:
    shutil.copy2(plans/'codex-resume-20261129'/name, review/name)
(review/'README.md').write_text(f'''The coordinator's released main `{pin}` was merged once into `{branch}` and the generated files were rebuilt with their generators. No generated file was resolved by hand.

All {verified['testFiles']} test files / {passed:,} tests pass, both type checks pass, card checks pass, and the production build passes. This worktree's dist directory is removed. Raw results and logs are retained here. These checks supersede the earlier pre-refresh test results, whose original failures remain in the batch's evidence.

After the build, the Russian runtime again matches the exact union of incoming main and the submitted subject changes. Every other subject's card files are byte-identical to incoming main; other-subject counts, showcase entries, tags and known-miss lists are preserved. Russian still has 9 card-to-Atlas gaps and 215 Atlas-to-card gaps. This is branch verification, not whole-subject completion or a deployment.
''')
resume_path = root/'scripts/markbank/authoring/reviews/russian-resume-20261129/resume.json'
resume = read(resume_path)
resume['eveningMainRefresh'] = {'main':pin,'preMergeHead':union['branchBeforeMerge'],'checksPassed':passed,'testFiles':verified['testFiles'],'verifiedAt':verified['checkedAt'],'reviewPath':str(review.relative_to(root))}
resume['updatedAt'] = datetime.now(timezone.utc).isoformat()
resume['pullRequest'] = {'number':440+batch,'url':f'https://github.com/alexlinehan17-lab/Nextstepuni-Launch-/pull/{440+batch}','status':'Refreshed on evening main; local verification complete, commit/push next.'}
resume_path.write_text(json.dumps(resume,ensure_ascii=False,indent=2)+'\n')
subprocess.run(['git','add','-u'],check=True)
subprocess.run(['git','add',str(review.relative_to(root))],check=True)
logs = [str(p.relative_to(root)) for p in sorted(review.glob('*.log'))]
subprocess.run(['git','add','-f',*logs],check=True)
subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)**/*.log'],check=True)
print(json.dumps({'batch':batch,'main':pin,'testsPassed':passed,'testFiles':verified['testFiles'],'review':str(review.relative_to(root)),'readyToCommit':True}))
