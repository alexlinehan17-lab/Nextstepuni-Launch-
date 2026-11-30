"""Stage the fully checked batch and its explicit unresolved R3 evidence."""
from pathlib import Path
import json,re,shutil,subprocess,sys
root=Path.cwd();git=lambda *a:subprocess.check_output(['git',*a],text=True).strip();assert git('branch','--show-current')=='codex/lcvp-batch5-20261130'
review=root/'scripts/markbank/authoring/reviews/lcvp-batch5-20261130';source=Path(sys.argv[1]).resolve();assert source.parent==root/'tmp/lcvp-batch5';r=json.loads((source/'results.json').read_text());assert r['head']==git('rev-parse','HEAD');assert all(v['exitCode']==0 for v in r['results']);assert not (root/'dist').exists()
log=(source/'subject-tests.log.txt').read_text();files=int(re.search(r'Test Files\s+(\d+) passed',log)[1]);passed=int(re.search(r'Tests\s+(\d+) passed',log)[1]);assert files==34 and passed==4507
assert set(git('diff','--name-only').splitlines())=={'test/fixtures/studyclixModelTopicDifferences.json'}
projection=json.loads((review/'combined-submitted-source-task-check.json').read_text());assert (projection['sourceAskAudit']['coveredAsks'],projection['sourceAskAudit']['openAsks'])==(885,20)
r3=json.loads((review/'shared-scoring/required-r3-result.json').read_text());assert r3['passed'] is False and len(r3['actual'])==1
out=review/'batch-verification';assert not out.exists();shutil.copytree(source,out)
(out/'README.md').write_text(f'''All {files} files / {passed:,} checks pass. Both type checks and the production build passed before the sole fixture update; original successful logs and hashes are retained as reused evidence, with application/card/filing/model bytes unchanged. Build output is removed. Per-sitting lint and preservation checks passed. The original failed batch and the old comparison fixture are retained.

The official comparison writer added exactly one source-proven entry, 2024 Section B Q1: it asks for enterprising characteristics/skills shown by Sandra and has the approved Enterprise Skills filing. Its former additional generic Case Study label is removed. The writer also removes two resolved Local Voluntary/Community Enterprises comparisons, 2021 C3 and 2024 C3, after the retained earlier filings are applied. The five later reader differences remain pending; a comparison match does not settle them. The initial wrapper expected additions only and stopped after writing; its original output is retained, then the two removals were verified against their source bindings and filings. No other subject's comparison entries changed. No card or filing changed to satisfy the comparison.

The separate required R3 predicate probe FAILS on the existing six-mark 2023 A6 whole-question card. Actual predicate results and source hash are under shared-scoring/. Green source assertions do not establish numeric assessment. Shared code remains unchanged.

The read-only combination of #455, #456, #457 and this branch covers 885/905 source task fields, with 20 open in 2025–2026. It is not merged/live/answer/scoring/navigation/media completion.
''')
plans=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129')
for p in (plans/'lcvp-batch5').glob('*.py'):shutil.copyfile(p,review/'workflow'/p.name)
shutil.copytree(plans/'lcvp-batch6',review/'next-batch-preparation',dirs_exist_ok=False)
subprocess.run(['git','add','test/fixtures/studyclixModelTopicDifferences.json',str(review.relative_to(root))],check=True)
subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)**/*.log.txt'],check=True)
print(json.dumps({'readyToCommit':True,'testFiles':files,'checksPassed':passed,'sourceTaskCoverage':885,'sourceAsks':905,'remaining':20,'r3Passed':False}))
