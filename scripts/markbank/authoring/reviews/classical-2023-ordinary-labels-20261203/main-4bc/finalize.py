from pathlib import Path
import hashlib,json,subprocess,datetime,shutil
root=Path.cwd();external=Path(__file__).parent;dest=root/'scripts/markbank/authoring/reviews/classical-2023-ordinary-labels-20261203/main-4bc';dest.mkdir(parents=True,exist_ok=True)
old='98972c028e4600d82d1c6a8679a00a1f1d22e8f3';main='4bc56464c4bdc6c0106223c3160c7ee177181a96';parent=main
assert subprocess.check_output(['git','rev-parse','MERGE_HEAD'],text=True).strip()==parent
paths=['scripts/markbank/authored/classical-studies.json','components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','data/atlasModel/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','components/MarkBank/figures-classical-studies.json']
proof=[]
for p in paths:
 before=subprocess.check_output(['git','show',f'{old}:{p}']);now=(root/p).read_bytes() if (root/p).is_file() else subprocess.check_output(['git','show',f':{p}']);assert now==before,p;proof.append({'path':p,'sha256':hashlib.sha256(now).hexdigest(),'exactAcceptedHead':old})
ag=[]
for p in ['components/MarkBank/cards/agricultural-science/higher.ts','scripts/markbank/authored/agricultural-science.json']:
 expected=subprocess.check_output(['git','show',f'{main}:{p}']);index=subprocess.check_output(['git','show',f':{p}']);assert index==expected,p
 if (root/p).is_file():assert(root/p).read_bytes()==expected
 ag.append({'path':p,'sha256':hashlib.sha256(expected).hexdigest(),'indexExactMain':True,'sparseAbsent':not(root/p).is_file()})
for p in external.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
logs=[{'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(dest.glob('*.log'))]
assert '707 passed (707)' in (dest/'union-tests.log').read_text()
r={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'parentIntegrated':parent,'mainIntegratedOnce':main,'previousAcceptedHead':old,'canonicalCards':699,'dropped':0,'orphans':0,'unparsed':0,'coverage':{'covered':713,'excluded':52,'open':1834,'existingCensusFlags':1072,'staleExclusions':['2025 HL Q2(c)','2025 HL Q3(b)','2025 HL Q5(a)','2025 HL Q5(b)']},'tests':{'passed':707,'suites':22,'skippedInFullRun':0,'atlasPresenceSeparatePassed':1,'atlasPresenceFilteredOut':5},'applicationTypes':'PASS8GiB','testTypes':'PASS12GiB','scopedLint':'PASS','unchangedAcceptedClassicalInputs':proof,'incomingAgriculturalProof':ag,'baselineExit120':'Expected existing incomplete subject reconciliation; counts explicit above. No completion claimed.','mergeResolution':'Main4bc squash tree equals prior19925; original historical merge conflicts resolved with exact accepted source98972 and complete canonical regeneration, never hand merging generated files. All current source/runtime inputs remain exact98972.', 'initialDiskGuardStop':'Stopped before fixtures/heavy work below8GiB. Resumed unchanged runner only after actualfree recovered to12.56GiB; no deletion or guard relaxation.','rawLogs':logs,'visual':'Exact accepted source remains bound to approved51ef/run47086444719','requiredCI':'PENDING_LATEST_HEAD','release':'Wait for507 owner and peer deployed live acceptance; latest-head CI runs after retargetmain.'}
(dest/'acceptance.json').write_text(json.dumps(r,indent=2)+'\n')
