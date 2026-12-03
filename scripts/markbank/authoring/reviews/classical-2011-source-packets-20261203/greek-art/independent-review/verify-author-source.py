import json, hashlib, re, datetime
from pathlib import Path
import fitz
from PIL import Image

B = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
R = Path(__file__).parent
A = B / 'REVIEW/classical-2011-higher-greek-art-next-20261203'
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
read = lambda p: json.loads(Path(p).read_text())
norm = lambda t: ' '.join(t.split())
pins = {
 'cards-source-proposal.json': '797f8905dc7fb7fb7e2b36e57d7c53eabddd47071361d705a4176356226b039f',
 'assessment-contracts.json': 'ee72f6b84fcf4fd66cfa62e307748c5227f2d5feb0a6d6c8f7c4a5c6bd250a3f',
 'regions.json': '6aba09bd425c3b31032db87de2fff596b77f8ee03de81b87c9a7fc6cf04c952e',
}
for n,h in pins.items(): assert sha(A/n)==h,n
own = read(R/'original-boundaries-frozen.json')
assert sha(R/'original-boundaries-frozen.json')=='570ab40f0188c33b564fbead52c99bedbae08db25d42887466148b740d785299'
assert sha(R/'independent-filings-categories-frozen.json')=='650dab0614e289fb312145810f617e35721883485c656ba0dbb8fc17398d15b6'
cards=read(A/'cards-source-proposal.json'); contracts=read(A/'assessment-contracts.json'); regs=read(A/'regions.json'); byreg={x['key']:x for x in regs}
assert len(cards)==len(contracts)==len(own['tasks'])==17 and len(regs)==42
originals={}; region_reports=[]
for x in regs:
 p=Path(x['sourcePath']); originals[str(p)]=sha(p); assert originals[str(p)]==x['sourceSha256']
 assert sha(x['imagePath'])==x['imageSha256']
 with fitz.open(p) as doc:
  page=doc[x['pdfPage']-1]; box=fitz.Rect(x['pdfRect']); assert page.rect.contains(box)
  assert [page.rect.width,page.rect.height]==x['pageSize']
  assert page.get_text(clip=box)==x['text']
  u=x['region']; q=fitz.Rect(u[0]*page.rect.width,u[1]*page.rect.height,u[2]*page.rect.width,u[3]*page.rect.height)
  assert page.get_text(clip=q)==x['text']
  if x['kind']!='paper-x':assert norm(page.get_text(clip=fitz.Rect(0,box.y0,page.rect.width,box.y1)))==norm(x['text'])
  else:
   contained=[i for i in page.get_image_info() if box.contains(fitz.Rect(i['bbox']))]
   assert len(contained)==(2 if x['key']=='photograph-D' else 1)
   assert x['text'].strip()==x['key'][-1]+'.'
  pix=page.get_pixmap(matrix=fitz.Matrix(2.2,2.2),clip=box,alpha=False)
  im=Image.open(x['imagePath']).convert('RGB'); assert im.size==(pix.width,pix.height) and im.tobytes()==pix.samples
 region_reports.append({'key':x['key'],'imageSha256':x['imageSha256'],'sourceSha256':x['sourceSha256'],'normalizedTextExact':True,'freshOriginalPixelsExact':True})
sheet_reports=[];seen=[]
for s in read(A/'native-review/manifest.json'):
 p=Path(s['file']);assert sha(p)==s['sha256'];sheet=Image.open(p).convert('RGB');sb=sheet.tobytes();sw,sh=sheet.size;placed=[]
 for key in s['regions']:
  im=Image.open(byreg[key]['imagePath']).convert('RGB');iw,ih=im.size;ib=im.tobytes(); row=max(range(ih),key=lambda j:len(set(ib[j*iw*3:(j+1)*iw*3])));needle=ib[row*iw*3:(row+1)*iw*3]
  at=sb.find(needle);found=False
  while at>=0:
   if at%3==0:
    yy,xx=divmod(at//3,sw); yy-=row
    if 0<=xx<=sw-iw and 0<=yy<=sh-ih and sheet.crop((xx,yy,xx+iw,yy+ih)).tobytes()==ib:
     placed.append({'key':key,'x':xx,'y':yy,'width':iw,'height':ih});found=True;break
   at=sb.find(needle,at+1)
  assert found,(p.name,key);seen.append(key)
 sheet_reports.append({'file':str(p),'sha256':s['sha256'],'actuallyViewedByPeer':True,'allOriginalCropPixelsPresentUnscaled':True,'placements':placed})
assert len(seen)==42 and set(seen)==set(byreg)
of=read(R/'independent-filings-categories-frozen.json')['filings'];af=read(A/'author-filings-frozen.json')['filings'];mismatches=[];task_reports=[]
for c,co,o,ff,fa in zip(cards,contracts,own['tasks'],of,af):
 assert c['id']==co['id']==o['id']==ff['id']==fa['id'];assert c['totalMarks']==co['totalMarks']==o['maxMarks'];assert c['topicId']==ff['canonicalTopicId']==fa['topicId']=='classical-studies-legacy-8';assert ff['discoveryHeadings']==fa['headings']
 qt=norm(' '.join(byreg[k]['text']for k in co['questionRegions'] if k not in ['theatre-stem','stele-stem']));qt=re.sub(r'^\([ivx]+\)\s*','',qt);qt=re.sub(r'\s*\(\d+\)\s*$','',qt)
 assert qt==norm(c['questionText']),c['id']
 st=norm(' '.join(byreg[k]['text']for k in co['schemeRegions'] if k!='general-valid-points'));st=re.sub(r'^(?:\([ivx]+\)\s*)?\([a-e]\)\s*','',st)
 rt=norm(' '.join(x['verbatim']for x in c['rows']))
 if c['id'].endswith('t8ia'):st=re.sub(r'\s*\(10 marks\)$','',st)
 if c['id'].endswith('t8iic'):st=re.sub(r'^\(4 x 5 marks\)\s*','',st)
 if st!=rt:mismatches.append({'id':c['id'],'original':st,'proposal':rt})
 assert c['rows'][0]['contextNote']==norm(byreg['general-valid-points']['text'])
 if o['assessmentKind']=='flexibleAllocation':assert [p['marks']for p in c['rows'][0]['parts']]==o['publishedValues'] and sum(o['publishedValues'])==c['totalMarks']
 if o['assessmentKind'].startswith('printedTier'):assert c['rows'][0]['permittedMarks']==o['publishedValues']
 if o['assessmentKind']=='fixedParts':assert [p['marks']for p in c['rows']]==o['publishedValues']
 materials=[c['sourceMaterial']]+c.get('additionalSourceMaterials',[]); refs=[]
 for m in materials:
  kind='scheme' if m.get('documentKind')=='scheme' else 'paper-x' if m['sourceFileid']=='LC008ALP004EV' else 'paper'
  for region in m['regions']:
   matches=[x['key']for x in regs if x['kind']==kind and x['pdfPage']==region['p'] and x['region']==region['r']];assert len(matches)==1,(c['id'],m['label'],region);refs.extend(matches)
 rendered_context=[k for k in co['contextEvidenceRegions'] if k in ['theatre-stem','stele-stem']]
 expected=list(dict.fromkeys(co['questionRegions']+rendered_context+co['schemeRegions']+co['photographRegions']));assert sorted(refs)==sorted(expected),(c['id'],refs,expected)
 if rendered_context:
  raw=norm(' '.join(byreg[k]['text']for k in rendered_context));raw=re.sub(r'^\([ivx]+\)\s*','',raw);assert norm(c['stem'])==raw
 elif co['contextEvidenceRegions']:
  assert c['stem']==('Context: The vase is shown in Photograph A on Paper X.' if co['photograph']=='A' else 'Context: The statue is shown in Photograph D on Paper X.')
 task_reports.append({'id':c['id'],'marks':c['totalMarks'],'exactQuestionText':True,'originalRegionReferences':refs,'sourceScoringKind':o['assessmentKind'],'sourceValues':o['publishedValues'],'canonicalTopic':c['topicId'],'discoveryHeadings':ff['discoveryHeadings']})
out={'status':'SOURCE_PROVENANCE_AND_NATIVE_PIXELS_CHECKED_PENDING_FINAL_RECONCILIATION','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pins':pins,'originals':originals,'regions':region_reports,'actualNativeSheets':sheet_reports,'tasks':task_reports,'schemeTextMismatches':mismatches,'practiceMarks':sum(c['totalMarks']for c in cards),'runtimeAccepted':False,'uiAccepted':False,'liveAccepted':False}
p=R/'author-source-verification.json';p.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'receiptSha256':sha(p),'regions':len(regs),'sheets':len(sheet_reports),'cards':len(cards),'sourceTextMismatches':mismatches},ensure_ascii=False))
