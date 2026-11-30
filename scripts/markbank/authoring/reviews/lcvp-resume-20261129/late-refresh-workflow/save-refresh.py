"""Stage a fully checked late-main merge; commit and push remain explicit."""
from pathlib import Path
import datetime,json,re,shutil,subprocess,sys
root=Path.cwd();git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
assert git('branch','--show-current')=='codex/lcvp-batch2-20261129'
review=root/'scripts/markbank/authoring/reviews/lcvp-batch2-20261129'
refresh=review/'late-main-refresh'
result=json.loads((refresh/'results.json').read_text());pin=result['main']
assert git('rev-parse','MERGE_HEAD')==pin
assert not git('diff','--name-only','--diff-filter=U')
assert result['exactPreRefreshRuntimePreserved'] and result['otherSubjectCardsAndGeneratedEntriesPreserved']
checks=Path(sys.argv[1]).resolve();assert checks.parent==root/'tmp/lcvp-batch2'
verified=json.loads((checks/'results.json').read_text())
assert verified['head']==git('rev-parse','HEAD')
assert {r['check'] for r in verified['results']}=={'subject-tests','typecheck','typecheck-test','build'}
assert all(r['exitCode']==0 for r in verified['results'])
assert verified['distRemoved'] and not (root/'dist').exists()
passed=int(re.search(r'Tests\s+(\d+) passed',(checks/'subject-tests.log.txt').read_text())[1])
assert json.loads((refresh/'runtime.json').read_text())==json.loads((review/'2013'/json.loads((review/'2013/latest-check.json').read_text())['directory']/'runtime-after.json').read_text())
target=refresh/checks.name
if not target.exists():shutil.copytree(checks,target)
else:
    assert (target/'results.json').read_bytes()==(checks/'results.json').read_bytes()
helpers=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129/lcvp-batch2')
for f in helpers.glob('*.py'):shutil.copyfile(f,review/'workflow'/f.name)
(refresh/'README.md').write_text(f'''Released main `{pin}` was merged into this branch once. Generated files were replaced with incoming main and rebuilt through their generators; no generated conflict was merged by hand.

All 744 runtime cards match the four checked sitting commits exactly. Each of the 181 new asks has its source binding and filing. Source coverage is 686/905, with 219 remaining asks. Other subjects' card files and generated entries are preserved.

All {len(verified['tests'])} focused check files / {passed:,} checks, both type checks and the production build pass. dist is removed. The raw logs and results are in {checks.name}/. This is branch verification, not a whole-subject or live-completion claim. The earlier failures remain in the individual sitting evidence. Shared whole-question scoring, the canonical same-heading route and recordings remain separately tracked.
''')
result.update(fullBatchChecksPending=False,checkedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),testFiles=len(verified['tests']),checksPassed=passed,distRemoved=True)
(refresh/'results.json').write_text(json.dumps(result,indent=2)+'\n')
subprocess.run(['git','add','-u'],check=True)
subprocess.run(['git','add',str(review.relative_to(root))],check=True)
subprocess.run(['git','diff','--cached','--check',pin,'--','.',':(exclude)**/*.log.txt'],check=True)
print(json.dumps({'main':pin,'checksPassed':passed,'testFiles':len(verified['tests']),'readyToCommit':True}))
