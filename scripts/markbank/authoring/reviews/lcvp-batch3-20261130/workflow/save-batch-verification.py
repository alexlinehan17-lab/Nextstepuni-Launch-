"""Stage the checked batch evidence; committing and pushing stay explicit."""
from pathlib import Path
import json,re,shutil,subprocess
root=Path.cwd();git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
assert git('branch','--show-current')=='codex/lcvp-batch3-20261130'
review=root/'scripts/markbank/authoring/reviews/lcvp-batch3-20261130';out=review/'batch-verification'
r=json.loads((out/'results.json').read_text());assert r['head']==git('rev-parse','HEAD')
assert {x['check'] for x in r['results']}=={'subject-tests','lint','typecheck','typecheck-test','build'}
assert all(x['exitCode']==0 for x in r['results']) and not (root/'dist').exists()
passed=int(re.search(r'Tests\s+(\d+) passed',(out/'subject-tests.log.txt').read_text())[1])
assert r['testFiles']==34 and passed==4503
assert set(git('diff','--name-only').splitlines())=={'test/linkModulesExamTopics.test.ts','test/markBankLcvpSourceLinks.test.tsx'}
projection=json.loads((review/'combined-submitted-source-task-check.json').read_text())
assert projection['sourceAskAudit']['coveredAsks']==803 and projection['sourceAskAudit']['sourceAsks']==905
assert projection['sourceAskAudit']['openAsks']==102
(out/'README.md').write_text(f'''All {r['testFiles']} focused files / {passed:,} checks and lint pass. Both type checks and the production build passed on the same application/card/model files before the final two integer expectations changed; their original logs and hashes are recorded as reused evidence. dist is removed. The failed original run and both original test files are retained.

The only assertion changes are Atlas questions 295→331 (18 questions from each deferred paper) and 2016 cards 39→44 (the approved splits). No card, application code, heading or generated file changed for these assertions. The source/heading checks and actual 2016 two/four-mark screen checks passed in the sitting commits.

The separate combined-submitted-source-task-check.json covers 803/905 source task fields in the read-only combination of #455 and #456, with 102 open. It checks exact committed runtime exports, not a merged/live deck or the answers, scoring, navigation or recordings. Shared R3 scoring and exact deferred navigation remain unresolved; 2022 recording identity and 2023 hosting/playback are also open.
''')
helpers=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129/lcvp-batch3')
for p in helpers.glob('*.py'):shutil.copyfile(p,review/'workflow'/p.name)
subprocess.run(['git','add','test/linkModulesExamTopics.test.ts','test/markBankLcvpSourceLinks.test.tsx',str(review.relative_to(root))],check=True)
subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)**/*.log.txt'],check=True)
print(json.dumps({'readyToCommit':True,'testFiles':r['testFiles'],'checksPassed':passed,'sourceTaskProjection':{'covered':803,'total':905,'open':102}}))
