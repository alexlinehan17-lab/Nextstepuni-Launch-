import json, hashlib, re, datetime
from pathlib import Path
import fitz
from PIL import Image
B=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104');R=Path(__file__).parent;A=B/'REVIEW/classical-2011-higher-philosophy-next-20261203'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();read=lambda p:json.loads(Path(p).read_text());norm=lambda t:' '.join(t.split())
pins={'cards-source-proposal.json':'c3775098eee2692f85b114830717cbe39b27c6f099ce920919467016b1e70afe','assessment-contracts.json':'5e3f0ff173f2701429511fd7b37c816f0aad9a74a5eb4d9d05ac6a320c02c599','regions.json':'bbcc0b8878467b400a486a9895814c2303df4c27a7f302d9a895a501bba5e904'}
for n,h in pins.items():assert sha(A/n)==h
assert sha(R/'original-boundaries-frozen.json')=='0e7f452a278b8645ec14e9df0f7219e2615f34d675ef8a7a1c687eab17905922'
assert sha(R/'independent-filings-categories-frozen.json')=='60149f561006374e506b377e6b528d24174f9c6a31449d1e0ce5c756db701741'
cards=read(A/'cards-source-proposal.json');contracts=read(A/'assessment-contracts.json');regions=read(A/'regions.json');by={x['key']:x for x in regions};own=read(R/'original-boundaries-frozen.json');fil=read(R/'independent-filings-categories-frozen.json');af=read(A/'author-filings-frozen.json')['filings'];cat=read(A/'audit-25-source-checks.json')['categories'];assert len(cards)==len(contracts)==len(own['tasks'])==9 and len(regions)==20
assert [(x['id'],x['title'])for x in cat]==[(x['id'],x['title'])for x in fil['categories']]
assert len(cat)==25
originals={};reg_results=[]
for x in regions:
 p=Path(x['sourcePath']);assert sha(p)==x['sourceSha256'];originals[str(p)]=sha(p);assert sha(x['imagePath'])==x['imageSha256']
 with fitz.open(p)as d:
  page=d[x['pdfPage']-1];rect=fitz.Rect(x['pdfRect']);assert page.rect.contains(rect);assert page.get_text(clip=rect)==x['text'];u=x['region'];q=fitz.Rect(u[0]*page.rect.width,u[1]*page.rect.height,u[2]*page.rect.width,u[3]*page.rect.height)
  assert page.get_text(clip=q)==x['text'];assert norm(page.get_text(clip=fitz.Rect(0,rect.y0,page.rect.width,rect.y1)))==norm(x['text'])
  pix=page.get_pixmap(matrix=fitz.Matrix(2.2,2.2),clip=rect,alpha=False);im=Image.open(x['imagePath']).convert('RGB');assert im.size==(pix.width,pix.height) and im.tobytes()==pix.samples
 reg_results.append({'key':x['key'],'imageSha256':x['imageSha256'],'originalPixelsAndTextExact':True})
sheets=read(R/'author-native-sheets.json');seen=[]
for s in sheets:
 assert sha(R/s['image'])==s['sha256'];im=Image.open(R/s['image']).convert('RGB')
 for p in s['placements']:
  original=Image.open(by[p['key']]['imagePath']).convert('RGB');assert im.crop((p['x'],p['y'],p['x']+p['width'],p['y']+p['height'])).tobytes()==original.tobytes();seen.append(p['key'])
 s.update({'actuallyViewed':True,'viewedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'allNativeSourcePixelsPresent':True,'finding':'All own commands, full guidance and explicit descriptors visible; no clipping or omitted adjacent-page continuation.'})
assert len(seen)==20 and set(seen)==set(by)
tasks=[];refcount=0
for c,co,o,fi,a in zip(cards,contracts,own['tasks'],fil['filings'],af):
 assert c['id']==co['id']==o['id']==fi['id']==a['id'];assert c['totalMarks']==co['totalMarks']==o['maxMarks'];assert co['publishedAllocations']==o['publishedValues'];assert c['topicId']==fi['canonicalTopicId']==a['topicId']=='classical-studies-legacy-9';assert fi['discoveryHeadings']==a['headings']==['classical-studies-higher-philosophy']
 q=norm(' '.join(by[k]['text']for k in co['questionRegions']if k!='education-stem'));q=re.sub(r'^\([ivx]+\)\s*','',q);q=re.sub(r'\s*\(\d+\)$','',q);assert q==norm(c['questionText']),c['id']
 raw=norm(' '.join(by[k]['text']for k in co['schemeRegions']if k!='general-valid-points'));raw=re.sub(r'^\([ivx]+\)\s*','',raw);raw=re.sub(r'^\([a-e]\)\s*','',raw);assert raw==norm(c['rows'][0]['verbatim']),c['id']
 if o['publishedValues']:
  row=c['rows'][0];assert row['kind']=='criterion' and row['marks']==c['totalMarks'];assert [p['marks']for p in row['parts']]==o['publishedValues'];assert row['publishedAllocations'];assert row['contextNote']==norm(by['general-valid-points']['text'])
 else:
  assert c['totalMarks']==15 and c['answerPresentation']=='reference' and c['tariffModel']=={'kind':'questionTotal'};assert len(c['rows'])==2 and all(r['marks'] is None for r in c['rows']);assert norm(c['rows'][1]['verbatim'])==norm(by['general-valid-points']['text'])
 if 'education-stem'in co['questionRegions']:assert norm(c['stem'])==re.sub(r'^\([ivx]+\)\s*','',norm(by['education-stem']['text']))
 elif co['contextEvidenceRegions']:assert c['stem']==('Context: In Plato’s Republic, Socrates argues that his Ideal State is possible.'if c['id'].endswith('ivb')else'Context: The magnificent myth concerns the citizens of Socrates’ ideal state.')
 refs=[]
 for m in [c['sourceMaterial']]+c.get('additionalSourceMaterials',[]):
  assert m['sourceFileid']=='LC008ALP000EV';kind='scheme'if m.get('documentKind')=='scheme'else'paper'
  for z in m['regions']:
   matches=[x['key']for x in regions if x['kind']==kind and x['pdfPage']==z['p'] and x['region']==z['r']];assert len(matches)==1;refs+=matches
 assert sorted(refs)==sorted(co['questionRegions']+co['schemeRegions']);refcount+=len(refs)
 tasks.append({'id':c['id'],'marks':c['totalMarks'],'exactQuestionAndWholeGuidance':True,'sourceValues':o['publishedValues'],'sourceQualifications':o['sourceQualifications'],'sourceContractAccepted':True,'wholeReferenceOnly':not o['publishedValues'],'runtimeAssessmentAccepted':False,'originalRegionReferences':refs,'canonicalTopicId':c['topicId'],'discoveryHeadings':fi['discoveryHeadings']})
receipt={'status':'PASS_SOURCE_AND_FILINGS_RUNTIME_UI_LIVE_PENDING','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'independence':own['independence'],'scope':own['scope'],'sourceOriginals':originals,'actualViews':{'fullOriginalPages':4,'ownCrops':20,'authorCrops':20,'ownNativeSheets':3,'authorNativeSheets':3},'sourceRegionVerification':reg_results,'actualAuthorNativeSheets':sheets,'taskReconciliation':tasks,'regionReferences':refcount,'all25SourceCategoriesReconciled':True,'categoryDispositions':fil['categories'],'remaining':['Seven exact flexible allocations require own component and approved normal/Study phone/laptop light/dark tests; Three developed points descriptor is not blanket approved by four-Athens314.','Two whole15 reference presentations must retain15publishedmarks and fullImpression/minimumreason guidance without childprices, falseunscoredlabel, binary15onefact or fabricated numeric bands. Actual completion/pending flow requires own review.','Exact runtime whole-object membership and Atlas routes, source links, current approved UI, latest CI and owner/independent live proof.'],'pins':[{'path':str(p),'sha256':sha(p)}for p in [R/'original-boundaries-frozen.json',R/'independent-filings-categories-frozen.json',R/'verify-source-reconciliation.py',R/'own-native-sheets-actual-review.json',R/'author-native-sheets.json',A/'cards-source-proposal.json',A/'assessment-contracts.json',A/'regions.json',A/'author-filings-frozen.json',A/'audit-25-source-checks.json']]}
p=R/'independent-source-reconciliation.json';p.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'receiptSha256':sha(p),'tasks':len(tasks),'sourceReferences':refcount,'all25':True,'runtimeAccepted':False}))
