from pathlib import Path
import hashlib,json,subprocess,datetime,shutil
root=Path.cwd();external=Path(__file__).parent
review=root/'scripts/markbank/authoring/reviews/classical-source-approved-next-20261203'
dest=review/'main-7141';dest.mkdir(parents=True,exist_ok=True)
old='4a13cf60d6da762fc8ae25caf826abfe8faf6efa';main='7141d4677abb7ed1f39bde9cc36d6e75e557a1aa';parent='98972c028e4600d82d1c6a8679a00a1f1d22e8f3'
assert subprocess.check_output(['git','rev-parse','MERGE_HEAD'],text=True).strip()==parent
paths=['scripts/markbank/authored/classical-studies.json','components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','data/atlasModel/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','components/MarkBank/figures-classical-studies.json','components/MarkBank/SessionScreen.tsx','types/markBank.ts','utils/markBankConditionalMarks.mjs','scripts/markbank/build-deck.mjs','test/fixtures/classicalConditionalAssessment2023.json','test/classicalSourceApproved2023To2025.test.tsx','test/conditionalAssessment.test.tsx']
proof=[]
for p in paths:
 before=subprocess.check_output(['git','show',f'{old}:{p}']);now=(root/p).read_bytes() if (root/p).is_file() else subprocess.check_output(['git','show',f':{p}']);assert now==before,p
 proof.append({'path':p,'sha256':hashlib.sha256(now).hexdigest(),'exactAcceptedHead':old})
ag=[]
for p in ['components/MarkBank/cards/agricultural-science/higher.ts','scripts/markbank/authored/agricultural-science.json']:
 expected=subprocess.check_output(['git','show',f'{main}:{p}']);index=subprocess.check_output(['git','show',f':{p}']);assert index==expected,p
 if (root/p).is_file():assert(root/p).read_bytes()==expected
 ag.append({'path':p,'sha256':hashlib.sha256(expected).hexdigest(),'indexExactMain':True,'sparseAbsent':not(root/p).is_file()})
exits=[json.loads(line) for line in (external/'union-check-exits.jsonl').read_text().splitlines()]
assert len(exits)==10 and all(x['exitCode']==(120 if x['step']=='baseline' else 0) for x in exits)
assert '770 passed | 1 skipped (771)' in (external/'union-tests.log').read_text()
assert '24 passed (24)' in (external/'union-tests.log').read_text()
m=json.loads((external/'union-measurement.json').read_text());assert (m['cards'],m['covered'],m['excluded'],m['open'])==(718,743,22,1834)
for p in external.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
lanes=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
peers={
 'classical-next20-reference-independent-runtime-delta-20261203.json':'0407659d34b359bb23fabaa7391469365a61888605c9aa8a86d31cc915ab8bf7',
 'classical512-4a13-independent-commit-binding-20261203.json':'a53bb8b6de2920eb700d921f5101c366bb2cc66bc185c084e171553af6b9acf7',
 'classical512-e2a7-independent-artifact-binding-20261203.json':'bfd878dec0b578d8b4af34b9816e4f1199831e9e1e8ed8d4199a37e7f8744845',
 'classical512-e2a7-independent-approved-review-20261203.json':'c96ead6090c06fb2ba31ec387e41bb497e84a67e92ee91eba44d9eb324a04d5e'
}
peerDest=review/'independent-review';peerDest.mkdir(exist_ok=True)
for name,digest in peers.items():
 source=lanes/'serving-review'/name;assert hashlib.sha256(source.read_bytes()).hexdigest()==digest;shutil.copy2(source,peerDest/name)
ordinary=external.parents[1]/'run-47103851408/ordinary-visual-manifest.json'
assert hashlib.sha256(ordinary.read_bytes()).hexdigest()=='b62255f18c6e1cca9c85d53c2f4d0a463755ddb3b3e8d64fb568c56feb5d5883'
visual=review/'approved-visual';visual.mkdir(exist_ok=True);shutil.copy2(ordinary,visual/ordinary.name)
logs=[{'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(dest.glob('*.log'))]
r={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'parentIntegrated':parent,'mainIntegratedOnce':main,'previousAcceptedHead':old,'canonicalCards':718,'dropped':0,'orphans':0,'unparsed':0,'coverage':{'covered':743,'excluded':22,'open':1834,'existingCensusFlags':1072,'staleExclusions':['2025 HL Q2(c)','2025 HL Q3(b)','2025 HL Q5(a)','2025 HL Q5(b)']},'tests':{'passed':770,'suites':24,'skippedInFullRun':1,'atlasPresenceSeparatePassed':1,'atlasPresenceFilteredOut':5},'applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','scopedLint':'PASS','unchangedAcceptedInputs':proof,'incomingAgriculturalProof':ag,'baselineExit120':'Expected existing incomplete subject reconciliation; counts explicit above. No completion claimed.','initialDiskGuardStop':'Retained in disk-guard-initial-stop.json; stopped before fixtures or heavy work. Resumed unchanged runner above 8 GiB after owner disk recovery. No guard relaxation or evidence deletion.','rawLogs':logs,'independentPredecessorReceipts':peers,'visual':{'qaHead':'e2a70e8a2dfee4b9cdb81e427fe7c4edb54af7c8','run':47103851408,'casesPassed':104,'ordinaryWhole':'PASS58_NATIVE_SHEETS_AND410_EXACT_PREVIOUSLY_REVIEWED_IMAGES','ordinaryManifestSha256':'b62255f18c6e1cca9c85d53c2f4d0a463755ddb3b3e8d64fb568c56feb5d5883','higherWhole':'OPEN','independentBoundedPeer':'PASS39_ORIGINAL_CAPTURES_DOES_NOT_REPLACE_OWNER_WHOLE_REVIEW'},'requiredCI':'PENDING_LATEST_HEAD','release':'Wait for 506 live acceptance and 507/509; whole Higher visual and final independent successor binding remain open.'}
(dest/'acceptance.json').write_text(json.dumps(r,indent=2)+'\n')
print('PASS: 13 unchanged accepted inputs; incoming main exact; 770 tests; Ordinary visual complete; Higher open.')
