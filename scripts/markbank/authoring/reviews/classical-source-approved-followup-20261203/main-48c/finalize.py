from pathlib import Path
import hashlib,json,subprocess,datetime,shutil
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Ordinary-20261202')
ext=Path(__file__).parent
review=root/'scripts/markbank/authoring/reviews/classical-source-approved-followup-20261203'
old='ee39064c3d1cc1e2bc0841f72b9af92cb242f92a';main='48c8807541fb08cb4c2bb79bf85227f2082681e9'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
def now(p):return (root/p).read_bytes() if (root/p).is_file() else git('show',':'+p)
assert git('rev-parse','HEAD').decode().strip()==old
assert git('rev-parse','MERGE_HEAD').decode().strip()==main
assert not git('diff','--name-only','--diff-filter=U').strip()
changed=git('diff','HEAD','--name-only').decode().splitlines()
nonEvidence=[p for p in changed if not p.startswith('scripts/markbank/authoring/reviews/')]
assert set(nonEvidence)=={'test/classical2024OrdinaryGuidance.test.ts','test/fixtures/studyclixModelTopicDifferences.json'}
for p in nonEvidence:assert now(p)==git('show',main+':'+p),p
paths=['scripts/markbank/authored/classical-studies.json','components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','data/atlasModel/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','components/MarkBank/figures-classical-studies.json','components/MarkBank/SessionScreen.tsx','types/markBank.ts','utils/markBankConditionalMarks.mjs','scripts/markbank/build-deck.mjs','test/markBankCardPreservation.test.ts']
proof=[]
for p in paths:
 b=now(p);assert b==git('show',old+':'+p),p
 proof.append({'path':p,'sha256':hashlib.sha256(b).hexdigest(),'exactAcceptedHead':old})
exits=[json.loads(s) for s in (ext/'union-check-exits.jsonl').read_text().splitlines()]
assert len(exits)==11 and all(x['exitCode']==(120 if x['step']=='baseline' else 0) for x in exits)
log=(ext/'union-tests.log').read_text();assert '1116 passed | 1 skipped (1117)' in log and '51 passed (51)' in log
m=json.loads((ext/'union-measurement.json').read_text());assert(m['cards'],m['covered'],m['excluded'],m['open'])==(727,757,15,1827)
assert not m['orphans'] and not m['unparsed']
whole=review/'approved-visual/approved-whole-visual-review-20261203.json'
assert sha(whole)=='dcf6dc74dd860b4c5cce4783943f0b706bc226aeee436eecd0ca8f5dc50c79ae'
peer=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/serving-review/classical513-ee390-independent-owner-whole-successor-binding-20261203.json')
assert sha(peer)=='535a550d97bd405ac9ed9176bccc92d79e49d66bafe4ff5e614b0336606a502b'
for d in json.loads(peer.read_text())['dependencies']:assert sha(Path(d['file']))==d['sha256']
shutil.copy2(peer,review/'independent-review'/peer.name)
dest=review/'main-48c';dest.mkdir(exist_ok=False)
for p in ext.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
logs=[{'file':p.name,'sha256':sha(p)} for p in sorted(dest.glob('*.log'))];assert len(logs)==11
r={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'LOCAL_FINAL_MAIN_INTEGRATION_PASS','previousAcceptedHead':old,'mainIntegratedOnce':main,'incomingChanges':'Main includes the accepted512 test expectation correction and regenerated parity fixture. Both incoming test files remain byte-exact main. All source, runtime, control and design bytes are exact accepted ee390 after canonical regeneration. Sixteen historical squash conflicts resolved explicitly; generated files rebuilt, never manually merged.','nonEvidenceDifferencesFromAcceptedHead':[{'path':p,'sha256':hashlib.sha256(now(p)).hexdigest(),'exactMain':main} for p in nonEvidence],'canonicalCards':727,'dropped':0,'orphans':0,'unparsed':0,'coverage':{'covered':757,'excluded':15,'open':1827},'tests':{'passed':1116,'suites':51,'skipped':1,'atlasPresenceSeparatePassed':1,'atlasPresenceFilteredOut':5,'parityRegenerationPassed':3},'applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','scopedLint':'PASS','unchangedAcceptedInputs':proof,'baselineExit120':'Expected incomplete subject; no completion claim.','rawLogs':logs,'wholeVisual':{'sha256':sha(whole),'nativeSheetsActuallyViewed':149,'rawCaptures':1912,'distinctImagesRepresented':1172,'browserCasesPassed':52},'independentPredecessorBinding':{'file':peer.name,'sha256':sha(peer)},'requiredCI':'PENDING_LATEST_HEAD','release':'Wait for512 owner and independent live acceptance; latest-head required CI and independent integration binding. No QA/design merge.'}
(dest/'acceptance.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'acceptanceSha256':sha(dest/'acceptance.json'),'rawLogs':len(logs),'tests':1116,'suites':51,'runtimeExact':old},indent=2))
