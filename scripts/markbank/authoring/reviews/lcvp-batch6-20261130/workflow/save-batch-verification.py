"""Save the final sitting checks and whole-subject evidence without claiming live completion."""
from pathlib import Path
import json,re,shutil,subprocess,sys
root=Path.cwd();git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
assert git('branch','--show-current')=='codex/lcvp-batch6-20261130'
review=root/'scripts/markbank/authoring/reviews/lcvp-batch6-20261130'
source=Path(sys.argv[1]).resolve();assert source.parent==root/'tmp/lcvp-batch6'
r=json.loads((source/'results.json').read_text());assert r['head']==git('rev-parse','HEAD')
assert all(v['exitCode']==0 for v in r['results']) and not (root/'dist').exists()
log=(source/'subject-tests.log.txt').read_text();files=int(re.search(r'Test Files\s+(\d+) passed',log)[1]);passed=int(re.search(r'Tests\s+(\d+) passed',log)[1]);assert (files,passed)==(34,4503)
assert git('diff','--name-only')=='test/fixtures/studyclixModelTopicDifferences.json'
projection=json.loads((review/'combined-submitted-source-task-check.json').read_text());audit=projection['sourceAskAudit']
assert (audit['coveredAsks'],audit['sourceAsks'],audit['openAsks'])==(905,905,0)
assert not any(audit[k] for k in ['orphans','duplicateIdentities','unreadSourceRecords','excluded'])
comparison=projection['approvedCandidateComparison'];assert comparison['cardsCompared']==905 and not comparison['unexplainedDifferences']
assert len(comparison['documentedMediaMetadataChanges'])==8
r3=json.loads((review/'shared-scoring/whole-subject-r3-result.json').read_text());assert r3['cardsChecked']==905 and r3['passed'] is False and len(r3['failures'])==12
out=review/'batch-verification';assert not out.exists();shutil.copytree(source,out)
(out/'README.md').write_text(f'''All {files} focused files / {passed:,} checks pass. Both type checks and the production build passed before the comparison-only update; original successful logs and hashes are retained, with application/card/filing/model bytes unchanged. Build output is removed. Per-sitting lint and preservation checks pass. The official shrink-only writer removes exactly two resolved 2025 C1 comparison entries; no other subject changes. The original failed run is retained.

The exact read-only combination of #455, #456, #457, #458 and this branch contains 905 cards covering all 905 independently counted source asks, with zero open task forms, exclusions, orphan cards, duplicate identities or unread source records. All questions, answers and marking rows match the reviewed approved candidate. Eight video objects differ only in their documented title and viewing-note text; their recording addresses/file IDs are unchanged. This does not prove hosting or playback.

The separate required R3 probe FAILS on three cards in this batch. The broader check executes the actual shared predicate on all 905 submitted runtime cards and finds 12 confidence-only holds. Their exact IDs, marks, questions, source hash and input commits are in shared-scoring/whole-subject-r3-result.json. The initial whole-subject helper had a JavaScript newline-escaping error before predicate execution; its original source and failure are retained. The corrected helper produces the genuine failing result. Shared code is untouched.

This is not merged/live completion. Shared scoring and visible same-heading/exact-booklet navigation, recordings, five My Own Place reading differences, two live wording proposals and final main/live verification remain open. No merge or deployment has been performed by Codex.
''')
plans=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
for p in (plans/'codex-resume-20261129/lcvp-batch6').glob('*.py'):shutil.copyfile(p,review/'workflow'/p.name)
shutil.copyfile(plans/'codex-resume-20261129/checkpoint.json',out/'resume-checkpoint.json')
subprocess.run(['git','add','test/fixtures/studyclixModelTopicDifferences.json',str(review.relative_to(root))],check=True)
subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)**/*.log.txt'],check=True)
print(json.dumps({'readyToCommit':True,'testFiles':files,'checksPassed':passed,'sourceTaskCoverage':905,'sourceAsks':905,'remainingSourceTasks':0,'remainingSharedConfidenceHolds':12}))
