from pathlib import Path
import subprocess,json,hashlib,datetime,shutil
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Source-Contracts-20261203');ext=Path(__file__).parent;packet=ext.parents[1];review=root/'scripts/markbank/authoring/reviews/classical-2011-higher-athens-20261203';old='806e48af53ce8a71aa71f104e3754315b4eada25';main='fc47f4713c5728a380a7872a43e59a0f5a048636';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=root)
def current(p):return (root/p).read_bytes() if (root/p).is_file() else git('show',':'+p)
assert git('rev-parse','HEAD').decode().strip()==old and git('rev-parse','MERGE_HEAD').decode().strip()==main
assert not git('diff','--name-only','--diff-filter=U').strip()
changes=git('diff','HEAD','--name-only').decode().splitlines();non=[p for p in changes if not p.startswith('scripts/markbank/authoring/reviews/')]
expected={'test/classical2024OrdinaryGuidance.test.ts','test/classical2025OrdinaryGuidance.test.ts','test/classical2026OrdinaryExtended.test.ts','test/fixtures/studyclixModelTopicDifferences.json'};assert set(non)==expected
for p in non:assert current(p)==git('show',main+':'+p),p
exits=[json.loads(line) for line in (ext/'union-check-exits.jsonl').read_text().splitlines()];assert len(exits)==11 and [x['exitCode'] for x in exits]==[0,0,0,0,120,0,0,0,0,0,0]
assert '1188 passed | 1 skipped (1189)' in (ext/'union-tests.log').read_text() and '54 passed (54)' in (ext/'union-tests.log').read_text()
m=json.loads((ext/'union-measurement.json').read_text());assert(m['cards'],m['covered'],m['excluded'],m['open'])==(733,767,9,1823);assert not m['orphans'] and not m['unparsed']
for entry in json.loads((review/'source-manifest.json').read_text()):assert sha(review/entry['file'])==entry['sha256']
generated=['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','components/MarkBank/cards/sizes.json','components/landing/subjectShowcase.json','data/atlasModel/classical-studies.json','scripts/markbank/coverage-baseline.json','test/fixtures/atlasModelKnownMisses.json']
fixed=['scripts/markbank/authored/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','test/markBankCardPreservation.test.ts','components/MarkBank/SessionScreen.tsx','types/markBank.ts','utils/markBankPublishedAllocations.mjs','utils/markBankConditionalMarks.mjs','scripts/markbank/build-deck.mjs','components/MarkBank/figures-classical-studies.json']
proof=[]
for p in generated+fixed:
 b=current(p);assert b==git('show',old+':'+p),p;proof.append({'path':p,'sha256':hashlib.sha256(b).hexdigest(),'exactAcceptedHead':old})
peer=packet/'independent-review/classical518-806e-independent-owner-whole-binding-20261203.json';assert sha(peer)=='c020814e1bf970e8baf9fbe18c512db0db595e9543bb12d626d67cdc1bb06960'
for p in (packet/'independent-review').glob('*.json'):shutil.copy2(p,review/'independent-review'/p.name)
assert all(not Path(a['local']).is_symlink() for a in json.loads((ext/'runtime-fixtures-union.json').read_text())['aliases'])
dest=review/'main-fc47';dest.mkdir(exist_ok=False)
for p in ext.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
logs=[{'file':p.name,'sha256':sha(p)} for p in sorted(dest.glob('*.log'))];assert len(logs)==12
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'LOCAL_FINAL_MAIN_INTEGRATION_PASS','previousAcceptedHead':old,'mainIntegratedOnce':main,'conflictsResolved':14,'generatedFilesSeededFromMainAndCanonicallyRebuilt':generated,'canonicalCards':733,'higher':335,'ordinary':398,'all731PreviousFullObjectsOrderAndFilingsExact':True,'allOtherDecksUnchanged':True,'fourUnsupportedAthensTasksRemainAbsent':True,'dropped':0,'orphans':0,'unparsed':0,'coverage':{'covered':767,'excluded':9,'open':1823},'tests':{'passed':1188,'suites':54,'existingSkipped':1,'atlasPresenceSeparatePassed':1},'applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','scopedLint':'PASS','baselineExit120':'Incomplete subject, expected; no completion claim.','nonEvidenceDifferencesFromAcceptedHead':[{'path':p,'sha256':hashlib.sha256(current(p)).hexdigest(),'exactMain':main} for p in non],'unchangedAcceptedInputs':proof,'rawLogs':logs,'wholeVisualSha256':'fc22ae951e02e98df0054521de374414d9a5814692d69b2599f66568a31f289f','independentWholeBindingSha256':sha(peer),'remaining':'Stage every generated file explicitly; verify index and immutable commit. Independent final-main binding, latest-head CI and serialized production/owner/independent live required.'}
(dest/'acceptance.json').write_text(json.dumps(receipt,indent=2)+'\n')
# Explicitly stage every rebuilt output, even when disk bytes equal previous HEAD.
subprocess.run(['git','add','--sparse','--',*generated,*changes,str(review.relative_to(root))],cwd=root,check=True)
for p in dest.glob('*.log'):subprocess.run(['git','add','--sparse','-f','--',str(p.relative_to(root))],cwd=root,check=True)
for p in generated+fixed:assert git('show',':'+p)==git('show',old+':'+p),p+' index differs'
staged=git('diff','--cached','--name-only',old).decode().splitlines();assert {p for p in staged if not p.startswith('scripts/markbank/authoring/reviews/')}==expected
(ext/'index-verification.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'ALL_GENERATED_AND_SOURCE_CONTROL_INDEX_BYTES_EXACT_ACCEPTED_806e','paths':proof,'acceptanceSha256':sha(dest/'acceptance.json')},indent=2)+'\n')
print(json.dumps({'acceptanceSha256':sha(dest/'acceptance.json'),'logs':len(logs),'indexVerified':len(proof),'nonEvidencePaths':non},indent=2))
