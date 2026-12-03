from pathlib import Path
import json,hashlib,subprocess,datetime,shutil
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203');ext=Path(__file__).parent
review=root/'scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203';checks=ext/'checks/coordinate-successor';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
exits=[json.loads(x) for x in (checks/'union-check-exits.jsonl').read_text().splitlines()]
assert len(exits)==10 and all(x['exitCode']==(120 if x['step']=='baseline' else 0) for x in exits)
assert '306 passed (306)' in (checks/'union-tests.log').read_text()
assert 'dropped 0' in (checks/'union-deck.log').read_text().lower() or 'dropped: 0' in (checks/'union-deck.log').read_text().lower()
m=json.loads((checks/'union-measurement.json').read_text());assert(m['cards'],m['covered'],m['excluded'],m['open'])==(731,765,9,1825);assert not m['orphans'] and not m['unparsed']
old=json.loads((review/'source-region-correction/before-cards.json').read_text());new=json.loads((review/'cards.json').read_text());contract=json.loads((review/'source-region-correction/coordinate-contract.json').read_text())
assert sha(review/'cards.json')==contract['correctedCardsSha256']
for before,after in zip(old,new):
 for change in contract['changes']:
  if change['id']!=before['id']:continue
  material=before['sourceMaterial'] if change['field']=='sourceMaterial' else before['additionalSourceMaterials'][change['materialIndex']]
  region=material['regions'][change['regionIndex']];assert region['r']==change['before'];region['r']=change['after']
 assert before==after
for p in ['components/MarkBank/cards/classical-studies/higher.ts','data/atlasModel/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','components/MarkBank/SessionScreen.tsx','types/markBank.ts','utils/markBankConditionalMarks.mjs']:
 assert (root/p).read_bytes()==subprocess.check_output(['git','show','a561349:'+p],cwd=root)
dest=review/'checks/coordinate-successor';dest.mkdir(parents=True,exist_ok=False)
for p in checks.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
logs=[{'file':str(p.relative_to(review)),'sha256':sha(p)} for p in dest.glob('*.log')];assert len(logs)==10
historical=review/'source-region-correction/failed-browser';historical.mkdir(exist_ok=False)
run=ext/'run-47134114772'
for source,name in [(run/'ordinary-job.log','ordinary-job.log'),(run/'ordinary-failed/results.json','results.json'),(run/'ordinary-failed/failure.png','failure.png')]:shutil.copy2(source,historical/name)
peers={}
for name in ['classical-next16-a561-20261203-independent-runtime-delta.json','classical-next16-a561-20261203-independent-commit-binding.json','classical515-a561-independent-local-evidence-binding-20261203.json','classical515-11482-higher-independent-artifact-binding-20261203.json','classical515-11482-higher-independent-approved-review-20261203.json']:
 p=ext.parents[1]/'serving-review'/name;shutil.copy2(p,review/'independent-review'/name);peers[name]=sha(p)
visual=review/'higher-visual';visual.mkdir(exist_ok=False)
for p in [ext/'higher-whole-visual-review-20261203.json',run/'higher-visual-manifest.json',run/'higher/results.json',run/'higher-sheets/1280-card-001.png']:shutil.copy2(p,visual/p.name)
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_COORDINATE_ONLY_LOCAL_CHECKS_ORDINARY_VISUAL_AND_INDEPENDENT_SUCCESSOR_OPEN','predecessorHead':'a56134908076cb4b48c6871d87e925cc4859c90f','cardsSha256':sha(review/'cards.json'),'coordinateContractSha256':sha(review/'source-region-correction/coordinate-contract.json'),'rectangles':27,'regionOccurrences':65,'affectedCards':12,'allOtherSourceFieldsExact':True,'fourHigherCompleteObjectsAndControlsExact':True,'canonicalCards':731,'previousIdsAndOrderPreserved':727,'otherPriorCompleteObjectsAndFilingsUnchanged':715,'otherDecksUnchanged':True,'coverage':{'covered':765,'excluded':9,'open':1825,'orphans':0,'unparsed':0,'dropped':0},'checks':{'affectedTestsPassed':306,'affectedSuites':4,'distinctCurrentTestsPassed':883,'totalSuites':30,'skipped':0,'basis':'Previous871 distinct tests passed, with all four affected suites rerun (306 including twelve new positive crop-extent checks); other26 suites and all application controls unchanged.','applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','lint':'PASS_changed_test','baseline120':'Expected incomplete subject, no completion claim.'},'rawLogs':logs,'retainedFailures':['Original first Ordinary scheme reader empty because width/height were serialized instead of right/bottom endpoints; source packet/failed artifact/results and blank capture retained.','Free disk guard stopped before lint after all306 tests and both type checks passed; APFS copy-on-write cloning of identical owned review images preserved every path and byte, regained0.66GiB, then lint passed.'],'higherOwnerReceiptSha256':sha(ext/'higher-whole-visual-review-20261203.json'),'historicalAndHigherIndependentReceipts':peers,'remaining':['Independent coordinate and final runtime binding','Own48 Ordinary cases and complete actual visual review','Latest-main/requiredCI and serialized owner/independent live proof']}
(review/'coordinate-local-acceptance.json').write_text(json.dumps(receipt,indent=2)+'\n')
for p in [Path(__file__),ext/'correct-region-encoding.py',ext/'prepare-coordinate-qa.py']:shutil.copy2(p,review/p.name)
print(json.dumps({'receiptSha256':sha(review/'coordinate-local-acceptance.json'),'cardsSha256':sha(review/'cards.json'),'tests':306,'distinctTests':883,'rawLogs':len(logs)},indent=2))
