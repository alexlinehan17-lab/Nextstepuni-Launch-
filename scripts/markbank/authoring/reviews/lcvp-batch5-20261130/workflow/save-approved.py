"""Commit one fully checked, approved correction sitting."""
from pathlib import Path
import json,shutil,subprocess,sys
root=Path.cwd();year=int(sys.argv[1]);assert year in [2021,2022,2023,2024]
git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
assert git('branch','--show-current')=='codex/lcvp-batch5-20261130'
folder=root/f'scripts/markbank/authoring/reviews/lcvp-batch5-20261130/{year}-main'
check=json.loads((folder/'latest-check.json').read_text());head=git('rev-parse','HEAD')
assert check['base']==head and check['year']==year
assert check['coveredAsks']==check['sourceAsks']=={2021:49,2022:49,2023:52,2024:52}[year] and check['sourceAskOpen']==0
assert check['allExistingIdsConceptsPreserved'] and check['approvedGroupTotalMarksPreserved'] and check['otherSubjectFilesByteIdentical']
patch=json.loads((folder/'patch.json').read_text());changes={c['id']:c for c in patch['after']}
before=json.loads(git('show',head+':scripts/markbank/authored/lcvp.json'))
after=json.loads((root/'scripts/markbank/authored/lcvp.json').read_text());by={c['id']:c for c in after}
assert all(by[c['id']]==changes.get(c['id'],c) for c in before)
assert all(by[cid]==c for cid,c in changes.items()) and len(after)-len(before)==check['newCards']
bf=json.loads(git('show',head+':scripts/atlas-model/filings/lcvp.json'))['asks'];af=json.loads((root/'scripts/atlas-model/filings/lcvp.json').read_text())['asks']
filing_only={c['cardId']:c for c in json.loads((folder/'filing-only-changes.json').read_text())}
assert all(af[cid]==v for cid,v in bf.items() if cid not in set(changes)|set(filing_only))
assert all(af[cid]==c['after'] and bf[cid]==c['before'] for cid,c in filing_only.items())
(folder/'README.md').write_text(f'''Link Modules {year}: all {check['coveredAsks']}/{check['sourceAsks']} independently counted asks are covered after the exact approved corrections. This sitting adds {check['newCards']} cards and corrects {check['retainedCorrections']} existing cards. Every existing ID and concept remains. Each approved group's combined marks are unchanged; the complete sitting still offers {json.loads((folder/'source-census.json').read_text())['offeredMarks']} marks. All other runtime cards and other subjects are unchanged.

Original paper/scheme hashes and prior full visual readings were rechecked. Question and answer fields match the reviewed source candidate. Every ask joins its own source booklet question under its recorded heading. Agreed filing-only corrections and any remaining My Own Place reading differences are recorded separately; passing these model joins does not settle those differences. Required application checks, preservation, card lint, source reconciliation and lint pass. The earlier test assertions and any failed wrapper attempt are retained.

Branch source coverage is {check['sourceAskAudit']}/905 asks, with {check['remainingWholeSubjectSourceAsks']} open. #455/#456/#457 are separately submitted from overlapping main baselines; these overlapping totals must not be added. No whole-subject, live, scoring or recording completion claim is made. Shared confidence-only scoring and exact-booklet navigation remain with the coordinator.
''')
helpers=folder.parent/'workflow';source=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129/lcvp-batch5')
helpers.mkdir(parents=True,exist_ok=True)
for p in source.glob('*.py'):shutil.copyfile(p,helpers/p.name)
paths=['components/MarkBank/cards/lcvp/common.ts','components/MarkBank/cards/sizes.json','components/landing/subjectShowcase.json',
    'data/atlasModel/lcvp.json','scripts/atlas-model/filings/lcvp.json','scripts/markbank/authored/lcvp.json','scripts/markbank/coverage-baseline.json',
    'test/fixtures/atlasModelKnownMisses.json','test/fixtures/lcvpBatch5Added.ts','test/markBankCardPreservation.test.ts',
    'test/markBankLcvpBatch5Reviewed.test.ts',f'test/markBankLcvp{year}.test.ts','scripts/markbank/authoring/reviews/lcvp-batch5-20261130']
changed=set(git('diff','--name-only').splitlines());unexpected={n for n in changed if not any(n==p or n.startswith(p+'/') for p in paths)}
assert not unexpected,unexpected
subprocess.run(['git','add',*paths],check=True)
subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)**/*.log.txt'],check=True)
subprocess.run(['git','commit','-q','-m',f'Apply approved Link Modules {year} corrections and cover {check["sourceAsks"]} asks'],check=True)
print(git('rev-parse','HEAD'))
