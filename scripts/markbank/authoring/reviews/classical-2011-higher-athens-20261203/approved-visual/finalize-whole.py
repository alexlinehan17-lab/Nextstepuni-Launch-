from pathlib import Path
import json,hashlib,subprocess,datetime,shutil
ext=Path(__file__).parent
repo=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Source-Contracts-20261203')
review=repo/'scripts/markbank/authoring/reviews/classical-2011-higher-athens-20261203'
source='4717ffb877617a077a12c1b315e02462af0077c2';qa='de32e1621492f23e57984eda695ec60dfb8d2fa1';frame='55f6b224fa56dab23e262a9f09f2f6df939b15aa';session='0906265a5b022a84b25fe75222824c2b20c6ff2d'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
assert git('rev-parse','HEAD').decode().strip()==source
base=ext/'run-47158094166';mp=base/'higher-visual-manifest.json';m=json.loads(mp.read_text());rp=base/'higher/results.json';r=json.loads(rp.read_text())
assert sha(mp)=='8268dfd938e2cf136c340aa36df484c500d62db9175ad1344bd58c3f34f5c032'
assert sha(base/'higher.zip')=='02579cb52ce4d73965dc4334ea0b7b456034e2ee0e22f07edc8d75c80ffea10a'
assert m['acceptance'].startswith('PASS') and m['sourceHead']==source and m['qaHead']==qa
assert len(r['results'])==16 and not r['errors'] and not r['writes']
assert r['integration']['sourceHead']==source and len(r['integration']['frame'])==26 and len(r['integration']['exactSourceOverlays'])==10
for name,digest in r['integration']['frame'].items():assert hashlib.sha256(git('show',frame+':'+name)).hexdigest()==digest
for name,digest in r['integration']['exactSourceOverlays'].items():assert hashlib.sha256(git('show',source+':'+name)).hexdigest()==digest
assert git('show',qa+':components/MarkBank/SessionScreen.tsx')==git('show',session+':components/MarkBank/SessionScreen.tsx')
assert hashlib.sha256(git('show',qa+':classical-athens2011-review-inputs/cards.json')).hexdigest()==r['integration']['cardsSha256']
files={x['file']:x['sha256'] for x in m['newDistinct']+m['exactDuplicates']};assert len(files)==276 and len(set(files.values()))==159
assert {p.name:sha(p) for p in (base/'higher').glob('*.png')}==files=={x['file']:x['sha256'] for x in r['images']}
assert not m['inheritedActuallyViewed']
for x in m['exactDuplicates']:assert files[x['identicalTo']]==x['sha256']
represented=[]
for s in m['sheets']:
 assert s['actuallyViewed'] and s['nativePixelsNoScaling'] and s['finding'] and sha(Path(s['file']))==s['sha256'];represented.extend(s['images'])
assert len(m['sheets'])==55 and len(represented)==len(set(represented))==159
assert set(represented)=={x['file'] for x in m['newDistinct']}
peer=ext/'independent-runtime/classical518-4717-independent-source-local-binding-20261203.json';assert sha(peer)=='17daad407813690b03ec2d19621e2765f4c86bbf191f26c51426390455d398d1'
out=ext/'approved-whole-visual-review-20261203.json';assert not out.exists()
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_OWNER_WHOLE_APPROVED_DESIGN_REVIEW','sourceHead':source,'qaHead':qa,'approvedFrame':frame,'acceptedSession':session,'sourceOverlaysExact':10,'frameFilesExact':26,'cards':2,'cases':16,'run':47158094166,'officialArtifact':15751154892,'officialArchiveSha256':sha(base/'higher.zip'),'resultsSha256':sha(rp),'manifestSha256':sha(mp),'rawImages':276,'distinctActuallyViewed':159,'nativeSheetsActuallyViewed':55,'exactDuplicates':117,'inheritedImages':0,'rawJobSha256':sha(base/'full-job.log'),'browserComponentTests':10,'errors':0,'writes':0,'findings':['Both Mantinea40 and Agis10 inspected in normal and Study flows,390/1280 light/dark. Whole questions, necessary context, all own guidance and complete original source readers are visible.','Mantinea10/20/10 supports incomplete placement,25partial,40full and explicit zero; final controls and selected outlines remain visible in complete scroll sequence. Study and normal callback values are asserted. Agis stays unpriced whole-response guidance with no invented answer-level awards.','Full original Mantinea guidance across PDF3/4 and the general allowance are present. Phone fit and200percent left/right pan captures include all text ends and reader navigation. No confirmed visual defect.'],'independentRuntimeLocalBinding':{'file':peer.name,'sha256':sha(peer)},'failedPredecessor':{'run':47156894395,'qaHead':'20042d99e5daf173c68e2f1db35799b7af50da45','reason':'Untouched normal copy expectation corrected in QA harness only; original24captures and failure evidence retained. No production/source/control change.'},'limits':['Owner whole visual review only. Independent QA binding/review remains pending; independent source/runtime/local acceptance is separately bound.','Approved-frame overlay review only: no production UI, native-device, account or persistence acceptance. Final-main integration, latest-head CI and serialized owner/independent live proof remain required. No QA/design branch merge. Four unsupported2011 allocation tasks remain absent.']}
out.write_text(json.dumps(receipt,indent=2)+'\n')
dest=review/'approved-visual';dest.mkdir(exist_ok=False)
for p in [out,Path(__file__),ext/'prepare-sheets.py',mp]:shutil.copy2(p,dest/p.name)
shutil.copy2(rp,dest/'higher-results.json');shutil.copy2(base/'full-job.log',dest/'full-job.log')
(dest/'untouched-copy-harness-correction.json').write_bytes(git('show',qa+':classical-athens2011-review-inputs/untouched-copy-harness-correction.json'))
prior=ext/'run-47156894395';shutil.copy2(prior/'higher/results.json',dest/'failed-results.json')
for p in prior.glob('*.log'):shutil.copy2(p,dest/('failed-'+p.name))
peerout=review/'independent-review';peerout.mkdir(exist_ok=True)
for p in (ext/'independent-runtime').glob('*.json'):shutil.copy2(p,peerout/p.name)
print('Owner whole receipt',sha(out),'55 native sheets;159 distinct;276 raw')
