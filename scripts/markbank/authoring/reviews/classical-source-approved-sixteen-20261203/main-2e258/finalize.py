from pathlib import Path
import hashlib,json,subprocess,datetime,shutil
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203')
ext=Path(__file__).parent
review=root/'scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203'
old='8b4e075be6359d1dea6a24157b0956c31d063fc6';main='2e2583e0380c43573fccb0b82b3e88f8df1947e0'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
def now(p):return (root/p).read_bytes() if (root/p).is_file() else git('show',':'+p)
assert git('rev-parse','HEAD').decode().strip()==old
assert git('rev-parse','MERGE_HEAD').decode().strip()==main
assert not git('diff','--name-only','--diff-filter=U').strip()
changed=git('diff','HEAD','--name-only').decode().splitlines()
nonEvidence=[p for p in changed if not p.startswith('scripts/markbank/authoring/reviews/')]
assert set(nonEvidence)=={'test/classical2024OrdinaryGuidance.test.ts','test/classical2025OrdinaryGuidance.test.ts','test/classical2026OrdinaryExtended.test.ts','test/fixtures/studyclixModelTopicDifferences.json'}
assert now('test/classical2024OrdinaryGuidance.test.ts')==git('show',main+':test/classical2024OrdinaryGuidance.test.ts')
paths=['scripts/markbank/authored/classical-studies.json','components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','data/atlasModel/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','components/MarkBank/figures-classical-studies.json','components/MarkBank/SessionScreen.tsx','types/markBank.ts','utils/markBankConditionalMarks.mjs','utils/markBankPublishedAllocations.mjs','scripts/markbank/build-deck.mjs','test/markBankCardPreservation.test.ts']
proof=[]
for p in paths:
 b=now(p);assert b==git('show',old+':'+p),p
 proof.append({'path':p,'sha256':hashlib.sha256(b).hexdigest(),'exactAcceptedHead':old})
parity='test/fixtures/studyclixModelTopicDifferences.json'
before=json.loads(git('show',main+':'+parity));after=json.loads(now(parity))
assert before['note']==after['note'] and before['subjects'].keys()==after['subjects'].keys()
for subject in before['subjects']:
 if subject!='classical-studies':assert before['subjects'][subject]==after['subjects'][subject],subject
added=sorted(set(after['subjects']['classical-studies'])-set(before['subjects']['classical-studies']))
removed=sorted(set(before['subjects']['classical-studies'])-set(after['subjects']['classical-studies']))
assert len(added)==11 and not removed
assert all(('2024 - Section B - Question 14' in x and 'higher-' in x) or ('2025 - Section B - Question 13' in x and 'ordinary-' in x) for x in added)
exits=[json.loads(s) for s in (ext/'union-check-exits.jsonl').read_text().splitlines()]
assert len(exits)==8 and [x['exitCode'] for x in exits]==[0,0,0,0,120,0,1,1]
success=[json.loads(s) for s in (ext/'test-successor/union-check-exits.jsonl').read_text().splitlines()]
assert len(success)==4 and all(x['exitCode']==0 for x in success)
assert '8 failed | 1171 passed (1179)' in (ext/'union-tests.log').read_text()
assert '71 passed (71)' in (ext/'test-successor/union-tests.log').read_text()
m=json.loads((ext/'union-measurement.json').read_text());assert(m['cards'],m['covered'],m['excluded'],m['open'])==(731,765,9,1825)
assert not m['orphans'] and not m['unparsed']
whole=review/'approved-visual/approved-whole-visual-review-20261203.json'
assert sha(whole)=='be8cd24a4e1d19fea938e835adefdb60f278fe954aee7defd7cec960b486e415'
serving=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/serving-review')
peer=serving/'classical515-8b4e-independent-owner-whole-binding-20261203.json'
assert sha(peer)=='780022df4d7f010721c3f665a40379ada7a4147bb0a90089a07cc8dc8f810039'
for name,h in json.loads(peer.read_text())['peerReceiptsRehashed'].items():assert sha(serving/name)==h
shutil.copy2(peer,review/'independent-review'/peer.name)
dest=review/'main-2e258';dest.mkdir(exist_ok=False)
for p in ext.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
shutil.copytree(ext/'test-successor',dest/'test-successor')
logs=[{'file':str(p.relative_to(dest)),'sha256':sha(p)} for p in sorted(dest.rglob('*.log'))]
assert len(logs)==13
r={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'LOCAL_FINAL_MAIN_INTEGRATION_PASS','previousAcceptedHead':old,'mainIntegratedOnce':main,'incomingChanges':'Fifteen conflicts resolved explicitly; generated files seeded from incoming main then rebuilt canonically. Source/runtime/scoring/design bytes remain exact reviewed8b4e. Incoming2024 test retained exact main; two obsolete2025/2026 test expectations aligned to independently accepted original text, separate P1/P2 awards, source coordinates and Odyssey/Aeneid filings. No production changes for test failures. Exact510 coordinate-supersession evidence imported; historical405 files remain exact.','nonEvidenceDifferencesFromAcceptedHead':[{'path':p,'sha256':hashlib.sha256(now(p)).hexdigest()} for p in nonEvidence],'parityRegeneration':{'added':added,'removed':removed,'allOtherSubjectsUnchanged':True,'reason':'Accepted2024 HigherQ14 mythology/philosophy and2025 OrdinaryQ13 mythology filings replace discovery headings; no discovery-row edits.'},'canonicalCards':731,'dropped':0,'orphans':0,'unparsed':0,'coverage':{'covered':765,'excluded':9,'open':1825},'tests':{'distinctPassed':1179,'suites':53,'initialPassed':1171,'initialFailed':8,'correctedAffectedRerunPassed':71,'affectedSuites':4,'skipped':0,'atlasPresenceSeparatePassed':1},'applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','scopedLint':'PASS','unchangedAcceptedInputs':proof,'baselineExit120':'Expected incomplete subject; no completion claim.','rawLogs':logs,'wholeVisual':{'sha256':sha(whole),'nativeSheetsActuallyViewed':186,'rawCaptures':2346,'distinctImagesRepresented':1474,'browserCasesPassed':80},'independentPredecessorBinding':{'file':peer.name,'sha256':sha(peer)},'requiredCI':'PENDING_LATEST_HEAD','release':'Wait for513 owner and independent live acceptance; latest-head required CI and independent integration binding. No QA/design merge.'}
(dest/'acceptance.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'acceptanceSha256':sha(dest/'acceptance.json'),'rawLogs':len(logs),'tests':1179,'suites':53,'runtimeExact':old},indent=2))
