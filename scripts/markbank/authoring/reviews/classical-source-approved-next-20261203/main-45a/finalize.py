from pathlib import Path
import hashlib,json,subprocess,datetime,shutil
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Release-20261202')
external=Path(__file__).parent
review=root/'scripts/markbank/authoring/reviews/classical-source-approved-next-20261203'
dest=review/'main-45a';dest.mkdir(parents=True,exist_ok=True)
old='7c9baef9b8ef18a6d3829979d134f1dc4b7b43bd'
main='45a02ac0b7a8582c634f29b77caca1f41e4da86e'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
assert git('rev-parse','HEAD').decode().strip()==old
assert git('rev-parse','MERGE_HEAD').decode().strip()==main
assert not git('diff','--name-only','--diff-filter=U').strip()
paths=['scripts/markbank/authored/classical-studies.json','components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','data/atlasModel/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','components/MarkBank/figures-classical-studies.json','components/MarkBank/SessionScreen.tsx','types/markBank.ts','utils/markBankConditionalMarks.mjs','scripts/markbank/build-deck.mjs','test/fixtures/classicalConditionalAssessment2023.json','test/classicalSourceApproved2023To2025.test.tsx','test/conditionalAssessment.test.tsx']
proof=[]
for p in paths:
 expected=git('show',f'{old}:{p}');now=(root/p).read_bytes() if (root/p).is_file() else git('show',f':{p}')
 assert now==expected,p
 proof.append({'path':p,'sha256':hashlib.sha256(now).hexdigest(),'exactAcceptedHead':old})
changed=git('diff','HEAD','--name-only').decode().splitlines()
nonEvidence=[]
for p in changed:
 if p.startswith('scripts/markbank/authoring/reviews/'):continue
 now=(root/p).read_bytes() if (root/p).is_file() else git('show',f':{p}')
 assert now==git('show',f'{old}:{p}'),p
 nonEvidence.append(p)
assert not nonEvidence,'Canonical rebuilding should leave no non-evidence difference from accepted 7c9'
exits=[json.loads(line) for line in (external/'union-check-exits.jsonl').read_text().splitlines()]
assert len(exits)==10 and all(x['exitCode']==(120 if x['step']=='baseline' else 0) for x in exits)
log=(external/'union-tests.log').read_text()
assert '770 passed | 1 skipped (771)' in log and '24 passed (24)' in log
m=json.loads((external/'union-measurement.json').read_text())
assert (m['cards'],m['covered'],m['excluded'],m['open'])==(718,743,22,1834)
whole=external.parents[1]/'approved-whole-visual-review-20261203.json'
assert sha(whole)=='1c5c8bdffe6918f94b1fb8c45a11f78ee5660b4284ed42d01d6cfc6dbc723b68'
assert json.loads(whole.read_text())['status']=='PASS_WHOLE_APPROVED_DESIGN_REVIEW'
assert sha(review/'approved-visual'/whole.name)==sha(whole)
lanes=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
peer=lanes/'serving-review/classical512-7c9-evidence-successor-and-owner-whole-binding-20261203.json'
assert sha(peer)=='bbb62b274d7eea75c55f86ca788a0b26e9cf90ee8db21320900c6bac281edca1'
shutil.copy2(peer,review/'independent-review'/peer.name)
for p in external.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
logs=[{'file':p.name,'sha256':sha(p)} for p in sorted(dest.glob('*.log'))]
assert len(logs)==10
r={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'LOCAL_FINAL_MAIN_INTEGRATION_PASS','previousAcceptedHead':old,'mainIntegratedOnce':main,'incomingChanges':'21 evidence-only paths relative to prior integrated 98972; historical squash conflicts resolved with source bytes preserved and all generated files rebuilt by canonical commands.','nonEvidenceDifferencesFromAcceptedHead':[],'canonicalCards':718,'dropped':0,'orphans':0,'unparsed':0,'coverage':{'covered':743,'excluded':22,'open':1834},'tests':{'passed':770,'suites':24,'skippedInFullRun':1,'atlasPresenceSeparatePassed':1,'atlasPresenceFilteredOut':5},'applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','scopedLint':'PASS','unchangedAcceptedInputs':proof,'baselineExit120':'Expected existing incomplete subject reconciliation; no completion claim.','rawLogs':logs,'wholeVisual':{'status':'PASS','sha256':sha(whole),'nativeSheetsActuallyViewed':423,'rawHashesVerified':3004,'distinctImagesRepresented':1572,'browserCasesPassed':104},'independentPredecessorBinding':{'file':peer.name,'sha256':sha(peer)},'requiredCI':'PENDING_LATEST_HEAD','release':'Wait for 509 owner and independent actual live acceptance, latest-head required CI and independent evidence-successor binding. No QA/design merge.'}
(dest/'acceptance.json').write_text(json.dumps(r,indent=2)+'\n')
print('PASS: all non-evidence bytes exact 7c9 after canonical rebuild; 770 tests; 423-sheet whole visual accepted; final-main evidence prepared.')
