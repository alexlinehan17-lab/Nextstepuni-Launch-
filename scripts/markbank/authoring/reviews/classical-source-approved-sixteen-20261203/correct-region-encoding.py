from pathlib import Path
import json, hashlib, datetime, copy, subprocess, fitz
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203')
external=Path(__file__).parent
review=root/'scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
head='a56134908076cb4b48c6871d87e925cc4859c90f'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()==head
assert subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=root)==b''
old=json.loads((review/'cards.json').read_text());cards=copy.deepcopy(old)
assert sha(review/'cards.json')=='41d30b1f1197984bd84518123958f60c02a0d9d8ddf1d9ecbb79e3c949273c87'
out=review/'source-region-correction';out.mkdir(exist_ok=False)
for name in ['cards.json','selection.json','authoring-proof.json','preservation-proof.json']:
 (out/('before-'+name)).write_bytes((review/name).read_bytes())
rectangles=[];changes=[]
for year,folder in [(2025,'classical-2025-ordinary-next-20261203'),(2026,'classical-2026-ordinary-extended-next-20261203')]:
 manifest=external.parent/folder/'regions.json';rows=json.loads(manifest.read_text())
 for row in rows:
  p=Path(row['sourcePath']);assert sha(p)==row['sourceSha256'];assert row['actuallyInspected']
  assert sha(Path(row['imagePath']))==row['imageSha256']
  doc=fitz.open(p);page=doc[row['pdfPage']-1];rect=fitz.Rect(row['pdfRect'])
  wrong=[round(rect.x0/page.rect.width,6),round(rect.y0/page.rect.height,6),round(rect.width/page.rect.width,6),round(rect.height/page.rect.height,6)]
  assert wrong==row['region']
  correct=[round(rect.x0/page.rect.width,6),round(rect.y0/page.rect.height,6),round(rect.x1/page.rect.width,6),round(rect.y1/page.rect.height,6)]
  assert 0<=correct[0]<correct[2]<=1 and 0<=correct[1]<correct[3]<=1
  reconstructed=fitz.Rect(correct[0]*page.rect.width,correct[1]*page.rect.height,correct[2]*page.rect.width,correct[3]*page.rect.height)
  assert max(abs(a-b) for a,b in zip(rect,reconstructed))<0.001
  assert page.get_text(clip=reconstructed)==row['text']
  item={'year':year,'key':row['key'],'kind':row['kind'],'pdfPage':row['pdfPage'],'pdfRect':row['pdfRect'],'pageSize':[page.rect.width,page.rect.height],'before':wrong,'after':correct,'originalPdfSha256':row['sourceSha256'],'previouslyInspectedNativeImageSha256':row['imageSha256'],'originalManifestSha256':sha(manifest),'reconstructedTextExact':True,'maximumPointRoundingError':max(abs(a-b) for a,b in zip(rect,reconstructed))}
  rectangles.append(item)
 for card in cards:
  if card['year']!=year or card['level']!='ordinary':continue
  for field,materials in [('sourceMaterial',[card['sourceMaterial']]),('additionalSourceMaterials',card['additionalSourceMaterials'])]:
   for mi,material in enumerate(materials):
    kind='scheme' if material.get('documentKind')=='scheme' else 'paper'
    for ri,region in enumerate(material['regions']):
     matches=[x for x in rectangles if x['year']==year and x['kind']==kind and x['pdfPage']==region['p'] and x['before']==region['r']]
     assert len(matches)==1,(card['id'],region)
     item=matches[0];region['r']=item['after']
     changes.append({'id':card['id'],'field':field,'materialIndex':mi,'regionIndex':ri,'sourceKey':item['key'],'before':item['before'],'after':item['after']})
assert len(rectangles)==27 and len({c['id'] for c in changes})==12
for a,b in zip(old,cards):
 aa=copy.deepcopy(a);bb=copy.deepcopy(b)
 for field in ['sourceMaterial','additionalSourceMaterials']:
  aa.pop(field,None);bb.pop(field,None)
 assert aa==bb
 if a['level']=='higher':assert a==b
contract={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'predecessorHead':head,'predecessorCardsSha256':sha(review/'cards.json'),'cause':'Both Ordinary source builders serialized x,y,width,height; approved CropView requires x0,y0,x1,y1. Original native images and extracted text were rendered from the correct absolute PDF rectangle.','scope':'Only region.r coordinates for all twelve Ordinary cards; complete question wording, scheme wording, score controls, identities, filenames, pages and filing metadata are unchanged. Four Higher objects remain exact.','coordinateContract':'Normalized x0,y0,x1,y1','rectangles':rectangles,'changes':changes,'nativeSourceTextReconstructedExactly':True,'failedQA':{'head':'11482d5b5b7134a78a9d51872a9cebd4ce454ce2','run':47134114772,'ordinaryArchiveSha256':'44d8468b08f903b8bf1dbc464746039a0be79397c6f118e1f4e04b5d07d924d0','completedOrdinaryCases':0},'independentReview':'PENDING','approvedVisual':'PENDING'}
(review/'cards.json').write_text(json.dumps(cards,indent=2,ensure_ascii=False)+'\n')
contract['correctedCardsSha256']=sha(review/'cards.json')
(out/'coordinate-contract.json').write_text(json.dumps(contract,indent=2,ensure_ascii=False)+'\n')
selection=json.loads((review/'selection.json').read_text());selection['cardsSha256']=sha(review/'cards.json');selection['sourceRegionCorrectionSha256']=sha(out/'coordinate-contract.json')
selection['scope']+=' Coordinate successor corrects only the twelve Ordinary crop endpoints from the original absolute PDF rectangles; historical source proposals and failed browser evidence retained.'
(review/'selection.json').write_text(json.dumps(selection,indent=2,ensure_ascii=False)+'\n')
for name in ['cards.json','selection.json']:(external/name).write_bytes((review/name).read_bytes())
(external/'source-region-correction').mkdir(exist_ok=False)
for p in out.iterdir():(external/'source-region-correction'/p.name).write_bytes(p.read_bytes())
print(json.dumps({'rectangles':len(rectangles),'regionOccurrences':len(changes),'cardsSha256':sha(review/'cards.json'),'contractSha256':sha(out/'coordinate-contract.json')},indent=2))
