from pathlib import Path
import hashlib,json,subprocess,datetime,shutil
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203')
ext=Path(__file__).parent;review=root/'scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203'
first=ext/'checks/initial';final=ext/'checks/count-successor';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
exits=[json.loads(line) for line in (final/'union-check-exits.jsonl').read_text().splitlines()]
assert len(exits)==4 and all(e['exitCode']==0 for e in exits)
assert '138 passed (138)' in (final/'union-affected-tests.log').read_text()
assert '1 failed | 870 passed (871)' in (first/'union-tests.log').read_text()
m=json.loads((first/'union-measurement.json').read_text());assert(m['cards'],m['covered'],m['excluded'],m['open'])==(731,765,9,1825)
assert not m['orphans'] and not m['unparsed']
assert 'dropped 0' in (first/'union-deck.log').read_text().lower() or 'dropped: 0' in (first/'union-deck.log').read_text().lower()
proof=json.loads((review/'preservation-proof.json').read_text());assert proof['exactUnrelatedPriorCompleteObjectsAndOrder']==715 and proof['exactNewSourceCards']==4 and proof['exactRepairedSourceCards']==12 and proof['all727PriorIdsConceptIdsAndOrderPreserved'] and proof['allOtherDecksUnchanged']
code=[]
for p in ['components/MarkBank/SessionScreen.tsx','types/markBank.ts','utils/markBankConditionalMarks.mjs']:
 assert (root/p).read_bytes()==subprocess.check_output(['git','show','ee39064:'+p],cwd=root)
 code.append({'path':p,'sha256':sha(root/p),'exactPrecedingAcceptedSource':'ee39064c3d1cc1e2bc0841f72b9af92cb242f92a'})
for p in ['test/fixtures/classicalConditionalHigher2024to2026.json','test/conditionalUnitCountYears.test.tsx']:
 assert (root/p).read_bytes()==subprocess.check_output(['git','show','07cc25fe:'+p],cwd=root)
 code.append({'path':p,'sha256':sha(root/p),'exactAcceptedFixtureCommit':'07cc25fe5e03e042eb6e55ba656f96e9fcf12f94'})
logs=[]
for folder in [first,final]:
 dest=review/'checks'/folder.name;dest.mkdir(parents=True,exist_ok=True)
 for p in folder.iterdir():
  if p.is_file():shutil.copy2(p,dest/p.name)
 for p in dest.glob('*.log'):logs.append({'file':str(p.relative_to(review)),'sha256':sha(p)})
peer=ext.parents[1]/'serving-review/classical-next16-independent-owner-packet-binding-20261203.json';assert sha(peer)=='73c79eb694edb14eb52aec56297e56913e43f2c251cf276ffa228b01e59ab760';shutil.copy2(peer,review/'independent-review'/peer.name)
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'LOCAL_SOURCE_UNION_CHECKS_PASS_VISUAL_INDEPENDENT_PENDING','base':'ee39064c3d1cc1e2bc0841f72b9af92cb242f92a','canonicalCards':731,'higher':333,'ordinary':398,'added':4,'repaired':12,'all727PreviousIdsConceptIdsAndOrderPreserved':True,'otherPreviousCompleteObjectsAndOrderUnchanged':715,'otherPreviousFilingsUnchanged':715,'otherDecksUnchanged':True,'compilerDrops':0,'orphans':0,'unparsed':0,'coverage':{'covered':765,'excluded':9,'open':1825},'tests':{'distinctPassed':871,'suites':30,'skipped':0,'initialFullPassed':870,'initialFullFailed':1,'affectedSuccessorPassed':138,'reasonForTargetedRerun':'Only explicit final Higher count assertion updated329to333 after independent complete-record and original686-ID preservation passed. All138 affected tests rerun; other29passing suites unchanged.'},'applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','scopedLint':'PASS','baselineExit120':'Expected incomplete subject; no completion claim.','acceptedControls':code,'retainedFailures':['Initial addition-only authoring guard stopped before data writes on twelve existing Ordinary IDs. Historical source packet retained; exactly twelve existing concept IDs restored, all other accepted source fields exact.','Initial test assertion retained previous329 Higher count instead of reviewed333. Original686-ID baseline and715 other full-record preservation remain unchanged.'],'rawLogs':logs,'remaining':['Independent full runtime/source union and latest-head binding','Own approved phone/laptop light/dark review for all sixteen compiled tasks','Parent/main integration and required latest-head CI','Serialized production and owner/independent live proof'],'scope':'Four Higher additions and twelve stable-ID Ordinary repairs only. No product/control change, QA/design-system merge or account writes.'}
(review/'local-acceptance.json').write_text(json.dumps(receipt,indent=2)+'\n')
shutil.copy2(Path(__file__),review/'finalize.py');shutil.copy2(ext/'prepare-qa.py',review/'prepare-qa.py')
print(json.dumps({'cards':731,'added':4,'repaired':12,'passed':871,'suites':30,'rawLogs':len(logs),'receiptSha256':sha(review/'local-acceptance.json')},indent=2))
