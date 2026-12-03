import hashlib, json, subprocess, zipfile
from datetime import datetime, timezone
from pathlib import Path

lane=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
root=lane/'REVIEW/published-allocations-2011-20261203/success-d087'
repo=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Numeric-Assessment-20261203')
qa=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Embedded-Solution-Design-QA-20261203')
src='31472fa911ddff66b4f76e8c5f96884cc948c650'
head='d087747320e45c020759a496e2ad38faa4116b2d'
prefix='scripts/markbank/audit-20261130/published-allocations-2011-20261203'
out=repo/prefix/'approved-design-d087'
out.mkdir(exist_ok=True)
def sha(b): return hashlib.sha256(b).hexdigest()
def git(ref,path): return subprocess.check_output(['git','show',f'{ref}:{path}'],cwd=repo)
def write(p,d): p.write_text(json.dumps(d,indent=2)+'\n')
def copy_checked(p,expected,dest):
 b=p.read_bytes();assert sha(b)==expected,(str(p),sha(b));dest.write_bytes(b)
 return {'file':str(dest.relative_to(repo)),'sha256':expected}

r=json.loads((root/'artifact/results.json').read_text())
m=json.loads((root/'native-image-manifest.json').read_text())
i=r['integration']
assert len(r['results'])==40 and not r['errors'] and not r['writes']
assert sha((root/'official.zip').read_bytes())=='dda7174a46dac4304ddf8bbd6fa0500ac6188c0b02ec9a8a473d94a90eb72f28'
assert sha((root/'artifact/results.json').read_bytes())=='e1e382a39b9cd2dbf1739bb1923fd411601bc5ccd99f2887351215a59449e19e'
with zipfile.ZipFile(root/'official.zip') as z:
 files=[n for n in z.namelist() if not n.endswith('/')]
 assert len(files)==1436
 for n in files: assert z.read(n)==(root/'artifact'/n).read_bytes(),n
raw={v['file']:v['sha256'] for v in r['images']}
assert len(raw)==1434
for file,h in raw.items(): assert sha((root/'artifact'/file).read_bytes())==h,file
unique={v['file']:v['sha256'] for v in m['unique']}
assert len(unique)==540 and len(set(unique.values()))==540 and len(m['exactDuplicates'])==894
for d in m['exactDuplicates']: assert raw[d['file']]==d['sha256']==unique[d['identicalTo']]
sheetfiles=[]
assert len(m['sheets'])==190
for s in m['sheets']:
 assert s['actuallyViewed'] is True and sha(Path(s['file']).read_bytes())==s['sha256']
 sheetfiles.extend(s['images'])
assert len(sheetfiles)==540 and set(sheetfiles)==set(unique)
for group in ['frame','application']:
 for path,h in i[group].items():
  assert sha(git(head,path))==h,(group,path)
  assert sha((qa/path).read_bytes())==h,('current-qa',path)
for path,h in i['source'].items():
 assert sha(git(src,path))==h,('source',path)
 assert sha((repo/path).read_bytes())==h,('current-source',path)
assert i['implementationCommit']==src
overlay=json.loads(git(head,'conditional-review-inputs/published-allocation-overlay.json'))
assert sha(git(head,'conditional-review-inputs/published-allocation-overlay.json'))==i['overlaySha256']
assert len(overlay['hunks'])==6
patched={p:git(overlay['baseline'],p).decode() for p in {h['file'] for h in overlay['hunks']}}
for h in overlay['hunks']:
 assert patched[h['file']].count(h['old'])==1
 patched[h['file']]=patched[h['file']].replace(h['old'],h['new'])
for p,text in patched.items(): assert text.encode()==git(head,p)
assert git(head,'utils/markBankPublishedAllocations.mjs')==git(src,'utils/markBankPublishedAllocations.mjs')
for p,h in i['frame'].items(): assert sha(git(i['qaBaseline'],p))==h
assert sha(git(head,'conditional-review-inputs/cards.json'))==i['cardsSha256']
cards=json.loads(git(head,'conditional-review-inputs/cards.json'))
canonical=json.loads(git(src,prefix+'/canonical-fixtures.json'))
assert cards==canonical
assert sha(git(src,prefix+'/compiler-preservation.json'))==i['compilerReceiptSha256']
fixture=json.loads(git(src,'test/fixtures/classicalPublishedAllocations2011.json'))
byid={c['id']:c for c in cards}
for f in fixture:
 for k,v in f.items():
  if k!='coversAsks': assert byid[f['id']][k]==v,(f['id'],k)
baseline=json.loads(git(i['qaBaseline'],'conditional-review-inputs/cards.json'))
# The earlier fixture set need not contain the regression control; its full object
# is frozen by the canonical compiler proof and independent artifact binding.
expected={(c['id'],w,t,f) for c in cards for w in [390,1280] for t in ['light','dark'] for f in ['normal','study']}
assert {(c['card'],c['width'],c['theme'],c['flow']) for c in r['results']}==expected
for c in r['results']:
 assert c['geometry']['unobscured'] and not c['geometry']['overflow']
 assert c['expected']=={'cardId':c['card'],'grade':'got','marksClaimed':byid[c['card']]['totalMarks'],'marksAvailable':byid[c['card']]['totalMarks']}
 for kind in ['hidden','untouched']:
  for pane in c[kind]:
   assert not pane['dimensions']['overflow']
   last=pane['positions'][-1];assert last['top']+last['height']>=last['total']-1

peers={
 'published-allocations314-independent-implementation-review-20261203.json':'b657effbd3e1c428783552cfdd6629ce23bf700da2a9efb2277c512e4ea767c1',
 'published-allocations872-independent-harness-successor-review-20261203.json':'1e27e4c052a8369b35e9290040dcd11ac767924670d37bb83c385fc2e69d4a32',
 'published-allocationsd087-independent-harness-successor-review-20261203.json':'0c40e546e477190258772e6d04ec97fb50f470dd4d09de1eb2347aec4bb80c01',
 'published-allocationsd087-independent-artifact-binding-20261203.json':'a313b75f4dd7c28cef78657ece0c22d23f377c551f4ebd188c3821831f4dce9c',
 'published-allocationsd087-peer-actual-visual-20261203.json':'2e4b39a009b67457a6bc9c69a9432dfb74c235e2b3dca9fc4d2a45c31eeaaf26'
}
evidence=[]
for name,h in peers.items(): evidence.append(copy_checked(lane/'serving-review'/name,h,out/name))
peer=json.loads((out/'published-allocationsd087-peer-actual-visual-20261203.json').read_text())
for p in peer['actualImages']: assert sha(Path(p['file']).read_bytes())==p['sha256'] and p['sha256'] in raw.values()
for name in ['native-image-manifest.json','official-job.log']:
 evidence.append(copy_checked(root/name,sha((root/name).read_bytes()),out/name))
evidence.append(copy_checked(root/'artifact/results.json',sha((root/'artifact/results.json').read_bytes()),out/'results.json'))
for c in i['approvedLocalChecks']: assert sha(git(head,c['log']))==c['sha256']
receipt={
 'at':datetime.now(timezone.utc).isoformat(),
 'status':'PASS_SOURCE_IMPLEMENTATION_COMPILER_AND_WHOLE_APPROVED_DESIGN_NOT_LIVE',
 'implementation':src,'qa':head,'approvedFrame':i['approvedFrame'],'approvedReaderBaseline':i['qaBaseline'],
 'run':47163242970,'job':144456213750,'artifact':15753574814,
 'archiveSha256':m['archiveSha256'],'resultsSha256':m['resultsSha256'],
 'actualVisualReview':{'sheets':190,'distinctImages':540,'rawImages':1434,'exactDuplicates':894,'imageTreatment':m['imageTreatment'],'coverage':'All five cards in normal/Study, phone390 and laptop1280, light/dark. Complete original paper and scheme readers, phone fit/200% both pan edges and all vertical sweeps. Whole question/guidance/control sweeps; untouched, last allocation pending, explicit zero, partial and full marks.'},
 'findings':['No new visible defect in the whole captured run. All guidance and scoring controls accessible; selected values clear; zero distinguished from unfinished.','2010 all-events/combined-treatment instruction retained. Four2011 neutral instructions preserve each original contract; allocations are not invented prices for individual examples.','Both reported geometry failures were harness-only: transparent approved hit-area and intentional source-title ellipsis. Exact bounded fixes independently reviewed; deliberately overflowing content still rejected. Original failures retained.'],
 'binding':{'archiveFiles':1436,'frameFiles':24,'sourceFiles':4,'applicationFiles':3,'exactOverlayHunks':6,'fullCanonicalCards':5,'caseTuples':40,'rawImageHashes':1434,'allCurrentSourceAndQaFilesMatchImmutableCommits':True,'allApprovedLocalLogsRehashed':True},
 'sourceAndCompiler':'Source31472 tests355/8suites and app8/test12 types/lint passed; isolated canonical700 to704, all700 previous whole objects/order unchanged, three malformed contracts rejected. Committed local/compiler/source receipts retained.',
 'readerProvenance':i['readerProvenance'],
 'independentReview':'Implementation b657, both harness successors1e27/0c40, official artifact a313 and actual32-image peer2e4b read and hash verified. Independent whole closure may now bind this owner receipt; no new independent full-browser run claimed.',
 'evidence':evidence,
 'next':'Classical may integrate source31472 (or its evidence-only successor) for these four exact2011 fixtures; preserve approved frame. Final current-main canonical/runtime preservation, required latest-head CI and owner/independent live proof remain required. Do not merge QA/design branch. Later descriptors/five-allocation contracts are outside this acceptance.',
 'limitations':'Local/CI browser evidence, not authenticated production or native-device proof. No source cards imported into production by this implementation commit. Whole acceptance is limited to the exact five canonical fixtures and shared two-to-four allocation implementation.'
}
write(out/'acceptance.json',receipt)
write(root/'owner-whole-acceptance.json',receipt)
print(json.dumps({'receipt':str(out/'acceptance.json'),'sha256':sha((out/'acceptance.json').read_bytes()),'manifestSha256':sha((out/'native-image-manifest.json').read_bytes()),'verified':receipt['binding']}))
