from pathlib import Path
import hashlib,json,datetime,shutil,subprocess
ext=Path(__file__).parent
lanes=ext.parents[1];repo=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203')
review=repo/'scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203'
source='097bba85fe5e6681edf80f77c230770d0c686029';frame='55f6b224fa56dab23e262a9f09f2f6df939b15aa';session='0906265a5b022a84b25fe75222824c2b20c6ff2d'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
assert git('rev-parse','HEAD').decode().strip()==source
out=ext/'approved-whole-visual-review-20261203.json';assert not out.exists()
peers={
'classical515-e555-ordinary-independent-artifact-binding-20261203.json':'fcf7919b23a9a2787791e73176055224b473a98d62d55df9bb62bf045f517e99',
'classical515-e555-ordinary-independent-approved-review-20261203.json':'a7faac879915830a179254c933e1e8cb8dcb5444c4040b1a17a7fea4ed1aadd3',
'classical-next16-097b-20261203-independent-runtime-delta.json':'5d2b8486b8fcd73c86b229fc2ef0896c1fe482734a33aabdf29e5e1141d8fb6c',
'classical-next16-097b-20261203-independent-commit-binding.json':'406a8f97ded0d043a6f10a5404d4fa726809b840dfdf3b59c94ec687c0274482',
'classical515-097b-independent-local-and-higher-whole-binding-20261203.json':'7a41059824098cce132a97cac56397f80ca1b1fb93177b6dfa8a13cc163b39f0',
'classical515-independent-owner-crop-successor-binding-20261203.json':'80d0b038fb6e6a68990337a5d1cf9a408012f87a807e20ddb82fb1ad710f01d1',
'classical515-11482-higher-independent-artifact-binding-20261203.json':'00559666b0b4106ce7c4fa54cbc87f05b6a17d51a3f7b108a3bfd1974faf1c07',
'classical515-11482-higher-independent-approved-review-20261203.json':'0c40a9c75d5b7bdb7e2bc15e119716bca4a1439235c457a8482b463722f85ae3'
}
for name,digest in peers.items():assert sha(lanes/'serving-review'/name)==digest,name
higher=ext/'higher-whole-visual-review-20261203.json';assert sha(higher)=='e44a4c35b540f189bef21646de28c5ae8e8f14d7c6c0f6692a9aee8c53536d6f'
# Higher source/runtime unchanged by the twelve-card Ordinary rectangle correction.
for p in ['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/SessionScreen.tsx','types/markBank.ts','utils/markBankConditionalMarks.mjs']:
 assert git('show',source+':'+p)==git('show','a56134908076cb4b48c6871d87e925cc4859c90f:'+p)
config={
'ordinary':(ext/'run-47139236973','e555aeb5a1ea11076a199ab4dac4d859fba91268',source,48,1164,518,185,518,0,'0003a1edb178815dc7ffa3aaadb4a31cf34218ee6cc71aaf0063aae8e0f6b24f','d4f00db130827600adf7a8f7fec724c8728d407d1904a03b64e7b4cef8da20c2'),
'higher':(ext/'run-47134114772','11482d5b5b7134a78a9d51872a9cebd4ce454ce2','a56134908076cb4b48c6871d87e925cc4859c90f',32,1182,956,1,2,954,'c2791cc246e90341cf9b2e4eff567a96a226ac67c33cc278344058814f8d9ff4','bc312c2501526eea86c986946539e46093c147f02d30c1a8e1aa3b2656865aaf')}
counts={};allhashes=set();manifests={};hashcache={}
for level,(base,qa,src,cases,raw,distinct,sheetcount,newcount,priorcount,archivehash,resultshash) in config.items():
 p=base/(level+'-visual-manifest.json');m=json.loads(p.read_text());r=json.loads((base/level/'results.json').read_text())
 archive=base/(level+'.zip') if level=='ordinary' else lanes/'serving-review/classical515-11482-approved/higher.zip'
 assert sha(archive)==archivehash and sha(base/level/'results.json')==resultshash
 assert m['sourceHead']==src and m['qaHead']==qa and len(r['results'])==cases and not r['errors'] and not r['writes']
 assert r['integration']['sourceHead']==src and len(r['integration']['frame'])==26 and len(r['integration']['exactSourceOverlays'])==11
 for name,digest in r['integration']['frame'].items():assert hashlib.sha256(git('show',frame+':'+name)).hexdigest()==digest
 for name,digest in r['integration']['exactSourceOverlays'].items():assert hashlib.sha256(git('show',src+':'+name)).hexdigest()==digest
 assert hashlib.sha256(git('show',qa+':components/MarkBank/SessionScreen.tsx')).hexdigest()==hashlib.sha256(git('show',session+':components/MarkBank/SessionScreen.tsx')).hexdigest()
 entries=m['inheritedActuallyViewed']+m['newDistinct']+m['exactDuplicates'];files={x['file']:x['sha256'] for x in entries}
 assert len(entries)==len(files)==m['rawImages']==raw and len(set(files.values()))==m['distinctImages']==distinct
 assert {q.name:sha(q) for q in (base/level).glob('*.png')}==files
 assert {x['file']:x['sha256'] for x in r['images']}==files
 for x in m['exactDuplicates']:assert files[x['identicalTo']]==x['sha256']
 prior={}
 for x in m['inheritedManifests']:
  q=Path(x['file']);assert sha(q)==x['sha256'];prior[str(q)]=json.loads(q.read_text())
 for x in m['inheritedActuallyViewed']:
  pm=prior[x['priorManifest']];q=Path(x['priorSheet']);key=str(q)
  if key not in hashcache:hashcache[key]=sha(q)
  assert hashcache[key]==x['priorSheetSha256']
  sheets=[s for s in pm['sheets'] if s['file']==key]
  assert len(sheets)==1 and sheets[0]['actuallyViewed'] and x['priorFile'] in sheets[0]['images'] and x['actuallyViewedAt']
 represented=[]
 for s in m['sheets']:
  assert s['actuallyViewed'] and s['nativePixelsNoScaling'] and sha(Path(s['file']))==s['sha256'];represented.extend(s['images'])
 assert len(represented)==len(set(represented))==len(m['newDistinct'])==newcount
 assert set(represented)=={x['file'] for x in m['newDistinct']}
 assert len(m['sheets'])==sheetcount and len(m['inheritedActuallyViewed'])==priorcount
 allhashes.update(files.values());manifests[level]=(p,m)
 counts[level]={'sourceHead':src,'qaHead':qa,'run':m['run'],'cases':cases,'raw':raw,'distinct':distinct,'newActuallyViewed':newcount,'inheritedExactPreviouslyActuallyViewed':priorcount,'nativeSheetsActuallyViewed':sheetcount,'exactDuplicates':len(m['exactDuplicates']),'archiveSha256':archivehash,'resultsSha256':resultshash}
assert len(allhashes)==1474
now=datetime.datetime.now(datetime.timezone.utc).isoformat();p,m=manifests['ordinary']
m['acceptance']={'at':now,'status':'PASS_ORDINARY_WHOLE_APPROVED_CAPTURE_REVIEW','nativeSheetsActuallyViewed':185,'rawImages':1164,'distinctImagesActuallyViewed':518,'exactDuplicates':646,'findings':['All twelve Ordinary cards reviewed in phone390 and laptop1280, light and dark. Complete three-choice Q11b wording and examples, all Q12-16 asks and permissions, pending and full30/full50 scoring states inspected.','Own2025 two10-unit and quality10 Q11b rubric, development30/quality20 Q12-16 with complete combined50 table; own2026 unit qualifiers and development30/quality20 guidance without invented combined table or conditional caps.','Original question and marking-scheme readers inspected through fit and phone200percent pan/scroll sweeps. Corrected endpoint rectangles render complete text, all OR alternatives, lists, final lines and zero annotations. The initial malformed-coordinate blank reader failure remains retained.','No confirmed visual defect.'],'limits':['Approved-frame overlay browser review only; Ordinary normal mode, no Ordinary Study claim. No account/native-device/persistence or deployed-production UI claim.','Required latest-head CI and serialized production/live verification remain separate.']}
p.write_text(json.dumps(m,indent=2)+'\n')
for level,(p,m) in manifests.items():counts[level]['manifestSha256']=sha(p)
totals={k:sum(v[k] for v in counts.values()) for k in ['cases','raw','distinct','newActuallyViewed','inheritedExactPreviouslyActuallyViewed','nativeSheetsActuallyViewed','exactDuplicates']}
assert totals=={'cases':80,'raw':2346,'distinct':1474,'newActuallyViewed':520,'inheritedExactPreviouslyActuallyViewed':954,'nativeSheetsActuallyViewed':186,'exactDuplicates':872}
r={'at':now,'status':'PASS_WHOLE_APPROVED_DESIGN_REVIEW','sourceHead':source,'cards':16,'additions':4,'repairs':12,'cardsSha256':sha(review/'cards.json'),'approvedFrame':frame,'acceptedSession':session,'approvedFrameFilesExact':26,'packs':counts,'totals':totals,'coordinateContractSha256':sha(review/'source-region-correction/coordinate-contract.json'),'higherHistoricalWholeReceiptSha256':sha(higher),'independentReceipts':peers,'errors':0,'writes':0,'finding':'All sixteen source-reviewed tasks retain complete necessary context, exact assessed wording and own-year published scoring in the approved design. Four Higher conditional tasks retain maximum-three-positive-unit and own quality10/12 caps until both requirements are addressed, fixed80, explicit zero/reassignment and resets. Twelve Ordinary repairs retain own30/50 rubrics and complete original readers. No confirmed visual defect.','historicalLimitations':'Earlier Higher-only Ordinary-open acceptance is superseded by this complete whole review, not edited out. Failed initial Ordinary blank reader and all pre-correction source/evidence remain retained and rejected for runtime use.','limits':['This accepts approved-frame overlay browser review: Higher normal/Study and Ordinary normal across phone/laptop light/dark. No native/account/persistence or production UI claim.','Final-main integration, required latest-head CI and serialized owner/independent live proof remain separate. No QA/design branch merge.']}
out.write_text(json.dumps(r,indent=2)+'\n')
visual=review/'approved-visual';visual.mkdir(exist_ok=False)
for p in [out,Path(__file__),ext/'run-47139236973/record-sheets.py',ext/'run-47139236973/ordinary-visual-manifest.json',ext/'run-47134114772/higher-visual-manifest.json']:shutil.copy2(p,visual/p.name)
for level,(base,*_) in config.items():shutil.copy2(base/level/'results.json',visual/(level+'-results.json'))
for name in peers:shutil.copy2(lanes/'serving-review'/name,review/'independent-review'/name)
print(json.dumps({'receiptSha256':sha(out),'totals':totals,'ordinaryManifestSha256':counts['ordinary']['manifestSha256']},indent=2))
