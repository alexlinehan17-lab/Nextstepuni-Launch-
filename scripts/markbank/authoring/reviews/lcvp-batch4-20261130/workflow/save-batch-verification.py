"""Stage the fully checked batch and its explicit unresolved R3 evidence."""
from pathlib import Path
import json,re,shutil,subprocess,sys
root=Path.cwd();git=lambda *a:subprocess.check_output(['git',*a],text=True).strip();assert git('branch','--show-current')=='codex/lcvp-batch4-20261130'
review=root/'scripts/markbank/authoring/reviews/lcvp-batch4-20261130';source=Path(sys.argv[1]).resolve();assert source.parent==root/'tmp/lcvp-batch4';r=json.loads((source/'results.json').read_text());assert r['head']==git('rev-parse','HEAD');assert all(v['exitCode']==0 for v in r['results']);assert not (root/'dist').exists()
log=(source/'subject-tests.log.txt').read_text();files=int(re.search(r'Test Files\s+(\d+) passed',log)[1]);passed=int(re.search(r'Tests\s+(\d+) passed',log)[1]);assert files==33 and passed==4501
assert set(git('diff','--name-only').splitlines())=={'test/fixtures/studyclixModelTopicDifferences.json'}
projection=json.loads((review/'combined-submitted-source-task-check.json').read_text());assert (projection['sourceAskAudit']['coveredAsks'],projection['sourceAskAudit']['openAsks'])==(839,66)
r3=json.loads((review/'shared-scoring/required-r3-result.json').read_text());assert r3['passed'] is False and len(r3['actual'])==4
out=review/'batch-verification';assert not out.exists();shutil.copytree(source,out)
(out/'README.md').write_text(f'''All {files} files / {passed:,} checks pass. Both type checks and the production build passed before the sole fixture update; original successful logs and hashes are retained as reused evidence, with application/card/filing/model bytes unchanged. Build output is removed. Per-sitting lint and preservation checks passed. The original failed batch and the old comparison fixture are retained.

The official comparison writer added exactly one source-proven entry, 2018 Section B Q2: its three volunteering asks are under the settled Local Voluntary/Community Enterprises heading. No other subject's comparison entries changed. No card or filing changed to satisfy the comparison.

The separate required R3 predicate probe FAILS on four existing whole-question cards across 2018–2020. Actual predicate results and source hash are under shared-scoring/. Green source assertions do not establish numeric assessment. Shared code remains unchanged.

The read-only combination of #455, #456 and this branch covers 839/905 source task fields, with 66 open in 2021–2026. It is not merged/live/answer/scoring/navigation/media completion.
''')
plans=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129')
for p in (plans/'lcvp-batch4').glob('*.py'):shutil.copyfile(p,review/'workflow'/p.name)
shutil.copytree(plans/'lcvp-batch5',review/'next-batch-preparation',dirs_exist_ok=False)
subprocess.run(['git','add','test/fixtures/studyclixModelTopicDifferences.json',str(review.relative_to(root))],check=True)
subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)**/*.log.txt'],check=True)
print(json.dumps({'readyToCommit':True,'testFiles':files,'checksPassed':passed,'sourceTaskCoverage':839,'sourceAsks':905,'remaining':66,'r3Passed':False}))
