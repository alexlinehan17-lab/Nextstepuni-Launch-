from pathlib import Path
import hashlib,json,subprocess,datetime,shutil
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Ordinary-20261202')
ext=Path(__file__).parent;review=root/'scripts/markbank/authoring/reviews/classical-source-approved-followup-20261203'
first=ext/'checks/initial';second=ext/'checks/coverage-metadata-successor';final=ext/'checks/question-dom-successor'
exits=[json.loads(line) for line in (final/'union-check-exits.jsonl').read_text().splitlines()]
assert len(exits)==4 and all(e['exitCode']==0 for e in exits)
assert '18 passed (18)' in (final/'union-affected-tests.log').read_text()
assert '3 failed | 816 passed | 1 skipped (820)' in (second/'union-tests.log').read_text()
m=json.loads((second/'union-measurement.json').read_text());assert(m['cards'],m['covered'],m['excluded'],m['open'])==(727,757,15,1827)
assert not m['orphans'] and not m['unparsed']
assert 'dropped 0' in (second/'union-deck.log').read_text().lower() or 'dropped: 0' in (second/'union-deck.log').read_text().lower()
proof=json.loads((review/'preservation-proof.json').read_text());assert proof['exactPriorCompleteObjectsAndOrder']==718 and proof['exactNewSourceCards']==9 and proof['allOtherDecksUnchanged']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
code=[]
for p in ['components/MarkBank/SessionScreen.tsx','utils/markBankConditionalMarks.mjs','test/fixtures/classicalConditionalHigher2023.json']:
 b=(root/p).read_bytes();assert b==subprocess.check_output(['git','show','120698f0b:'+p],cwd=root);code.append({'path':p,'sha256':sha(root/p),'exactAcceptedImplementation':'120698f0b48d584d7bd98103f6dd83d06f9655af'})
for p in ['test/fixtures/classicalConditionalAssessment2024.json','test/conditionalAssessment2024.test.tsx']:
 b=(root/p).read_bytes();assert b==subprocess.check_output(['git','show','e8f0ebc10:'+p],cwd=root);code.append({'path':p,'sha256':sha(root/p),'exactAcceptedImplementation':'e8f0ebc107b34f18f42c906ec5a900eeeafb8c18'})
logs=[]
for folder in [first,second,final]:
 dest=review/'checks'/folder.name;dest.mkdir(parents=True,exist_ok=True)
 for p in folder.iterdir():
  if p.is_file():shutil.copy2(p,dest/p.name)
 for p in dest.glob('*.log'):logs.append({'file':str(p.relative_to(review)),'sha256':sha(p)})
peer=ext.parents[1]/'serving-review/classical512-7c9-evidence-successor-and-owner-whole-binding-20261203.json';assert sha(peer)=='bbb62b274d7eea75c55f86ca788a0b26e9cf90ee8db21320900c6bac281edca1';shutil.copy2(peer,review/peer.name)
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'LOCAL_SOURCE_UNION_CHECKS_PASS_VISUAL_INDEPENDENT_PENDING','base':'7c9baef9b8ef18a6d3829979d134f1dc4b7b43bd','canonicalCards':727,'higher':329,'ordinary':398,'added':9,'previousCompleteObjectsAndOrderUnchanged':718,'previousFilingsUnchanged':718,'otherDecksUnchanged':True,'compilerDrops':0,'orphans':0,'unparsed':0,'coverage':{'covered':757,'excluded':15,'open':1827},'tests':{'distinctPassed':819,'suites':27,'existingSkipped':1,'initialFullPassed':816,'initialFullFailed':3,'affectedSuccessorPassed':18,'reasonForTargetedRerun':'Only jsdom question-layout whitespace assertion changed; all18 affected tests rerun, other26passing suites unchanged.'},'applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','scopedLint':'PASS','baselineExit120':'Expected incomplete subject; no completion claim.','acceptedControls':code,'retainedFailures':['Initial preservation verifier incorrectly treated omitted authored coversAsks3 as runtime1; runtime field explicitly absent, exact authoring count retained and reported.','Three test cases treated jsdom textContent as rendered whitespace at printed part boundaries. Only test normalization fixed; original source bytes exact and real browser innerText/layout still required.'],'rawLogs':logs,'remaining':['Independent full runtime/source union and latest-head binding','Own approved phone/laptop light/dark review for all nine compiled cards','Parent/main integration and required latest-head CI','Serialized production and owner/independent live proof'],'scope':'Nine tasks only; no own-year2024/25/26 unit-count fixture included. No QA/design-system merge or account writes.'}
(review/'local-acceptance.json').write_text(json.dumps(receipt,indent=2)+'\n')
shutil.copy2(Path(__file__),review/'finalize.py');shutil.copy2(ext/'prepare-qa.py',review/'prepare-qa.py')
print(json.dumps({'cards':727,'passed':819,'suites':27,'skipped':1,'rawLogs':len(logs),'receiptSha256':sha(review/'local-acceptance.json')},indent=2))
