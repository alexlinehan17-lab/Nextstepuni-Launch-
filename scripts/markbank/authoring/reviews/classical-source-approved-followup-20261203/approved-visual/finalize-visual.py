from pathlib import Path
import json,hashlib,datetime,shutil,subprocess
base=Path(__file__).parent
lanes=base.parents[2]
repo=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Ordinary-20261202')
review=repo/'scripts/markbank/authoring/reviews/classical-source-approved-followup-20261203'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
source='815b8d71bc0eab013194af9a273b6a3b8d2db814'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()==source
assert sha(base/'ordinary-visual-manifest.json')=='43936264fe49b4558a8c96fb407e26e71448132e6c4b36866c8bb41d149ab9f4'
peers={
 'classical513-815b-independent-runtime-delta-20261203.json':'b6106ccc8f2e81f81b3b8922ca4357d5356ea74da08b722bd21fdbaa799c01e5',
 'classical513-815b-independent-commit-binding-20261203.json':'1e63cdedd1afdb3f8c8049ae7a172ff057e0ceceea275c81717f48672f1cbb20',
 'classical513-f003-independent-artifact-binding-20261203.json':'50c04339ee69235c5603e229636c4ed613ee81b558e57372ccd23021523c1a04',
 'classical513-f003-independent-approved-review-20261203.json':'56cbbe7ebca1caf9c0115c4c16dba7bd20f63b562b88dee5e7dc5e12edb53bb9'
}
for name,digest in peers.items():assert sha(lanes/'serving-review'/name)==digest,name
binding=json.loads((lanes/'serving-review/classical513-f003-independent-artifact-binding-20261203.json').read_text())
counts={}
for level in ['ordinary','higher']:
 p=base/(level+'-visual-manifest.json');m=json.loads(p.read_text());r=json.loads((base/level/'results.json').read_text());b=binding['packs'][level]
 assert sha(base/(level+'.zip'))==b['archiveSha256'] and sha(base/level/'results.json')==b['resultsSha256']
 assert len(r['results'])==b['cases'] and not r['errors'] and not r['writes']
 assert r['integration']['sourceHead']==source and len(r['integration']['frame'])==26
 for name,digest in r['integration']['frame'].items():
  assert hashlib.sha256(subprocess.check_output(['git','show',binding['approvedFrame']+':'+name],cwd=repo)).hexdigest()==digest
 entries=m['inheritedActuallyViewed']+m['newDistinct']+m['exactDuplicates'];files={x['file']:x['sha256'] for x in entries}
 assert len(entries)==len(files)==m['rawImages']
 actual={p.name:sha(p) for p in (base/level).glob('*.png')};assert actual==files
 assert {x['file']:x['sha256'] for x in r['images']}==files
 for x in m['exactDuplicates']:assert files[x['identicalTo']]==x['sha256']
 prior={}
 for x in m['inheritedManifests']:
  q=Path(x['file']);assert sha(q)==x['sha256'];prior[str(q)]=json.loads(q.read_text())
 for x in m['inheritedActuallyViewed']:
  pm=prior[x['priorManifest']];assert sha(Path(x['priorSheet']))==x['priorSheetSha256']
  sheets=[s for s in pm['sheets'] if s['file']==x['priorSheet']]
  assert len(sheets)==1 and sheets[0]['actuallyViewed'] and x['priorFile'] in sheets[0]['images']
  assert x['actuallyViewedAt']
 represented=[]
 for s in m['sheets']:
  assert s['actuallyViewed'] and s['nativePixelsNoScaling'] and sha(Path(s['file']))==s['sha256'];represented.extend(s['images'])
 assert len(represented)==len(set(represented))==len(m['newDistinct'])
 assert set(represented)=={x['file'] for x in m['newDistinct']}
 assert len(set(files.values()))==m['distinctImages']
 if level=='higher':
  assert (len(m['sheets']),len(m['newDistinct']),len(m['inheritedActuallyViewed']))==(146,399,633)
  m['acceptance']={'at':now,'status':'PASS_HIGHER_WHOLE_CAPTURE_RECONCILIATION','actualNewSheets':146,'actualNewDistinct':399,'inheritedExactPreviouslyActuallyViewed':633,'rawImages':1734,'exactDuplicateImages':702,'findings':[
   'All eight Higher tasks represented by native phone390 and laptop1280 light/dark review. Full quotations, all choices, own source context, final question endings and fixed80 marks remain readable.',
   'Three2023 conditional tasks: maximum three positive development units plus quality10 when incomplete, zero frees reassignment, full80 after both confirmations and changed confirmations reset awards; pending and explicit zero distinct. Normal and Study states inspected.',
   'Five2026 unconditional tasks: complete Zeus choices, Horace at least two poems, Chorus alternatives, Alexander/Caesar comparison and full Juvenal quotation. Four15 development units, own quality bands, all H1-H6-8 descriptors and zero guidance complete.',
   'Original readers inspected through fit and phone200percent vertical/horizontal sweeps. Blank right-side space at the narrow zero annotation is source whitespace, not claimed as visible text. No confirmed visual defect.'
  ],'limits':['Approved-frame overlay browser review only; no authenticated/native-device/persistence or deployed-production UI claim.','Required latest-head CI and serialized production/live gates are separate.']}
  p.write_text(json.dumps(m,indent=2)+'\n')
 counts[level]={'cases':b['cases'],'raw':m['rawImages'],'distinct':m['distinctImages'],'newActuallyViewed':len(m['newDistinct']),'inheritedExactPreviouslyActuallyViewed':len(m['inheritedActuallyViewed']),'nativeSheetsActuallyViewed':len(m['sheets']),'duplicates':len(m['exactDuplicates']),'manifestSha256':sha(p),'archiveSha256':b['archiveSha256'],'resultsSha256':b['resultsSha256']}
totals={key:sum(c[field] for c in counts.values()) for key,field in [('raw','raw'),('distinct','distinct'),('newActuallyViewed','newActuallyViewed'),('inheritedExactPreviouslyActuallyViewed','inheritedExactPreviouslyActuallyViewed'),('nativeSheetsActuallyViewed','nativeSheetsActuallyViewed'),('exactDuplicates','duplicates')]}
assert totals=={'raw':1912,'distinct':1172,'newActuallyViewed':406,'inheritedExactPreviouslyActuallyViewed':766,'nativeSheetsActuallyViewed':149,'exactDuplicates':740}
receipt={'at':now,'status':'PASS_WHOLE_APPROVED_DESIGN_REVIEW','sourceHead':source,'qaHead':binding['qa'],'approvedFrame':binding['approvedFrame'],'acceptedSession':binding['acceptedSession'],'run':47120755565,'cards':9,'browserCasesPassed':52,'approvedFrameFilesExact':26,'packs':counts,'totals':totals,'independentReceipts':peers,'errors':0,'writes':0,'finding':'All nine tasks retain complete source wording, necessary context and published scoring in the approved design. 2023 Higher three-positive-unit/quality10 controls, 2024 Ordinary one-unit/quality14 29-of50 control, and five2026 unconditional own-year80-mark tasks pass. No confirmed visual defect.','priorOrdinaryReceipt':'Its contemporaneous Higher-open limitation is superseded by this complete whole review, not edited out of historical evidence.','limits':['This accepts approved-frame overlay browser review only. No account/native/persistence or live deployment claim.','Source815b remains unchanged. Four later Higher own-year conditional fixtures are outside this batch.','Final-main integration, required latest-head CI and serialized release/live gates remain separate.']}
out=base.parent/'approved-whole-visual-review-20261203.json';assert not out.exists();out.write_text(json.dumps(receipt,indent=2)+'\n')
visual=review/'approved-visual';visual.mkdir(exist_ok=True)
for p in [out,base/'ordinary-visual-manifest.json',base/'higher-visual-manifest.json',Path(__file__)]:shutil.copy2(p,visual/p.name)
for level in ['ordinary','higher']:shutil.copy2(base/level/'results.json',visual/(level+'-results.json'))
for name in peers:shutil.copy2(lanes/'serving-review'/name,review/'independent-review'/name)
print(json.dumps({'receipt':str(out),'sha256':sha(out),'counts':counts,'totals':totals},indent=2))
