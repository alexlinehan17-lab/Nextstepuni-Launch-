from pathlib import Path
import json, hashlib, datetime, shutil, subprocess
base=Path(__file__).parent
lanes=base.parents[2]
repo=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Release-20261202')
review=repo/'scripts/markbank/authoring/reviews/classical-source-approved-next-20261203'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()=='c2d65505cf9bacef8f041a35fd35d14b66775bfd'
assert sha(base/'ordinary-visual-manifest.json')=='b62255f18c6e1cca9c85d53c2f4d0a463755ddb3b3e8d64fb568c56feb5d5883'
peers={
'classical512-c2d-independent-runtime-delta-20261203.json':'e98a57690c52fd7f06ac5cfe38d38272a1aa10687b99f1cb5c234ccef02d0f8d',
'classical512-c2d-independent-commit-binding-20261203.json':'b2132154bc62cf1652c7fbe1cabab29412df19b3b26c01d6a2f1ac72e1c4a9fe',
'classical512-e2a7-independent-artifact-binding-20261203.json':'bfd878dec0b578d8b4af34b9816e4f1199831e9e1e8ed8d4199a37e7f8744845',
'classical512-e2a7-independent-approved-review-20261203.json':'c96ead6090c06fb2ba31ec387e41bb497e84a67e92ee91eba44d9eb324a04d5e'}
for name,digest in peers.items():assert sha(lanes/'serving-review'/name)==digest,name
binding=json.loads((lanes/'serving-review/classical512-e2a7-independent-artifact-binding-20261203.json').read_text())
counts={}
for level in ['ordinary','higher']:
 m=json.loads((base/(level+'-visual-manifest.json')).read_text()); r=json.loads((base/level/'results.json').read_text()); b=binding['packs'][level]
 assert sha(base/(level+'.zip'))==b['archiveSha256'];assert sha(base/level/'results.json')==b['resultsSha256']
 assert len(r['results'])==52 and not r['errors'] and not r['writes']
 for name,digest in r['integration']['frame'].items():assert hashlib.sha256(subprocess.check_output(['git','show',binding['approvedFrame']+':'+name],cwd=repo)).hexdigest()==digest
 entries=m['inheritedActuallyViewed']+m['newDistinct']+m['exactDuplicates']; files={x['file']:x['sha256'] for x in entries}
 assert len(entries)==len(files)==m['rawImages']
 actual={p.name:sha(p) for p in (base/level).glob('*.png')};assert actual==files
 for x in m['exactDuplicates']:assert files[x['identicalTo']]==x['sha256']
 represented=[]
 for s in m['sheets']:
  assert s['actuallyViewed'] and s['nativePixelsNoScaling'] and sha(Path(s['file']))==s['sha256'];represented.extend(s['images'])
 assert set(represented)=={x['file'] for x in m['newDistinct']}
 assert len(set(files.values()))==m['distinctImages']
 if level=='higher':
  assert len(m['sheets'])==365 and len(m['newDistinct'])==998 and not m['inheritedActuallyViewed']
  m['acceptance']={'at':now,'status':'PASS_HIGHER_WHOLE_CAPTURE_RECONCILIATION','actualNewSheets':365,'actualNewDistinct':998,'rawImages':1996,'exactDuplicateImages':998,'findings':[
  'All twelve Higher tasks were actually inspected at phone390 and laptop1280, light and dark. Full quotations, all OR alternatives, task wording, original context and 80 marks remain readable.',
  'All four development controls and quality controls, full80 selections and untouched/pending states inspected. All 2023/2024 and distinct2025 marking bands, four paragraph examples and complete H1 through H6–8/zero guidance are readable.',
  '2025Q11(b) also inspected in Study at all four modes. Complete Horace extract and all three Crito alternatives remain available through vertical sweeps.',
  'Original question and guidance readers inspected through all fit and phone200percent vertical/horizontal sweeps; final low-quality and grade endings complete. No confirmed visual defect.'
  ],'limits':['Approved-frame overlay review; no authenticated/native-device/persistence or deployed production UI claim.','Latest main integration, required CI and serialized production/live gates are separate.']}
  (base/(level+'-visual-manifest.json')).write_text(json.dumps(m,indent=2)+'\n')
 counts[level]={'cases':52,'raw':m['rawImages'],'distinct':m['distinctImages'],'newActuallyViewed':len(m['newDistinct']),'inheritedExactPreviouslyActuallyViewed':len(m['inheritedActuallyViewed']),'nativeSheetsActuallyViewed':len(m['sheets']),'duplicates':len(m['exactDuplicates']),'manifestSha256':sha(base/(level+'-visual-manifest.json')),'archiveSha256':b['archiveSha256'],'resultsSha256':b['resultsSha256']}
receipt={'at':now,'status':'PASS_WHOLE_APPROVED_DESIGN_REVIEW','sourceHead':'c2d65505cf9bacef8f041a35fd35d14b66775bfd','qaHead':binding['qa'],'approvedFrame':binding['approvedFrame'],'acceptedSession':binding['acceptedSession'],'run':47103851408,'cards':20,'browserCasesPassed':104,'approvedFrameFilesExact':26,'packs':counts,'totals':{'raw':3004,'distinct':1572,'newActuallyViewed':1162,'inheritedExactPreviouslyActuallyViewed':410,'nativeSheetsActuallyViewed':423,'exactDuplicates':1432},'independentReceipts':peers,'errors':0,'writes':0,'finding':'All20 tasks retain complete source wording, necessary context and published scoring in the approved design. Ordinary conditional15/10, correctedQ10a10 and Q10b6+4, Higher own bands and complete quotations/guidance pass. No confirmed visual defect.','priorOrdinaryReceipt':'Its contemporaneous Higher-open limitation is superseded by this complete whole review, not edited out of historical evidence.','limits':['This accepts approved-frame overlay browser review only. No account/native/persistence or live deployment claim.','Current512 source/controls remain unchanged; later unit-count work excluded.','Required latest-head CI and serialized release/live gates remain separate.']}
out=base.parent/'approved-whole-visual-review-20261203.json';out.write_text(json.dumps(receipt,indent=2)+'\n')
visual=review/'approved-visual';visual.mkdir(exist_ok=True)
for p in [out,base/'ordinary-visual-manifest.json',base/'higher-visual-manifest.json',Path(__file__)]:shutil.copy2(p,visual/p.name)
for level in ['ordinary','higher']:shutil.copy2(base/level/'results.json',visual/(level+'-results.json'))
for name in peers:shutil.copy2(lanes/'serving-review'/name,review/'independent-review'/name)
print(json.dumps({'receipt':str(out),'sha256':sha(out),'counts':counts},indent=2))
