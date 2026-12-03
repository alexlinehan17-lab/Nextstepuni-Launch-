import json, hashlib, re, datetime
from pathlib import Path
import fitz
from PIL import Image
B=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104');R=Path(__file__).parent;A=B/'REVIEW/classical-2011-higher-roman-art-next-20261203'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();read=lambda p:json.loads(Path(p).read_text());norm=lambda t:' '.join(t.split())
pins={'cards-source-proposal.json':'16a503e3bad9c8331eb619bf9b6fee266c27e275a726590d0c901d9c9edcd635','assessment-contracts.json':'324c029ebc2343422ddb3de59c67a9abd51405d9130c73d29f9bbaf73e18a308','regions.json':'5f97de6be32bc67b45da960b7684d5b7c4943d81d55dd2dd2a5d74ec164c59b4'}
for n,h in pins.items():assert sha(A/n)==h
assert sha(R/'original-boundaries-frozen.json')=='c499bda9971f2992e6dd42248c8ae24d01b451d71848c92cc857ac947467991f'
assert sha(R/'independent-filings-categories-frozen.json')=='d4fbe92f9715dfd4c5e6dc7639cdcfea7a8d1d8c21046807ba75096ee30cbfed'
cards=read(A/'cards-source-proposal.json');contracts=read(A/'assessment-contracts.json');regions=read(A/'regions.json');by={x['key']:x for x in regions};own=read(R/'original-boundaries-frozen.json');fil=read(R/'independent-filings-categories-frozen.json');af=read(A/'author-filings-frozen.json')['filings'];cat=read(A/'audit-25-source-checks.json')['categories'];assert len(cards)==len(contracts)==len(own['tasks'])==14 and len(regions)==38
assert [(x['id'],x['title'])for x in cat]==[(x['id'],x['title'])for x in fil['categories']] and len(cat)==25
originals={};reg_results=[]
for x in regions:
 p=Path(x['sourcePath']);assert sha(p)==x['sourceSha256'];originals[str(p)]=sha(p);assert sha(x['imagePath'])==x['imageSha256']
 with fitz.open(p)as d:
  page=d[x['pdfPage']-1];rect=fitz.Rect(x['pdfRect']);assert page.rect.contains(rect);assert page.get_text(clip=rect)==x['text'];u=x['region'];q=fitz.Rect(u[0]*page.rect.width,u[1]*page.rect.height,u[2]*page.rect.width,u[3]*page.rect.height)
  assert page.get_text(clip=q)==x['text']
  if x['kind']!='paperx' or x['key']=='photo-attribution':assert norm(page.get_text(clip=fitz.Rect(0,rect.y0,page.rect.width,rect.y1)))==norm(x['text'])
  else:
   assert len([z for z in page.get_image_info()if rect.contains(fitz.Rect(z['bbox']))])==1;assert x['text'].strip()==x['key'][-1]+'.'
  pix=page.get_pixmap(matrix=fitz.Matrix(2.2,2.2),clip=rect,alpha=False);im=Image.open(x['imagePath']).convert('RGB');assert im.size==(pix.width,pix.height) and im.tobytes()==pix.samples
 reg_results.append({'key':x['key'],'imageSha256':x['imageSha256'],'originalPixelsAndTextExact':True})
sheet_reports=[];seen=[]
for s in read(A/'native-source-review-manifest.json'):
 p=Path(s['file']);assert sha(p)==s['sha256'];sheet=Image.open(p).convert('RGB');sb=sheet.tobytes();sw,sh=sheet.size;placed=[]
 for item in s['nativeUnscaledSourceImages']:
  key=item['key'];assert item['sha256']==by[key]['imageSha256'];im=Image.open(by[key]['imagePath']).convert('RGB');iw,ih=im.size;ib=im.tobytes();row=max(range(ih),key=lambda j:len(set(ib[j*iw*3:(j+1)*iw*3])));needle=ib[row*iw*3:(row+1)*iw*3];at=sb.find(needle);found=False
  while at>=0:
   if at%3==0:
    yy,xx=divmod(at//3,sw);yy-=row
    if 0<=xx<=sw-iw and 0<=yy<=sh-ih and sheet.crop((xx,yy,xx+iw,yy+ih)).tobytes()==ib:
     placed.append({'key':key,'x':xx,'y':yy,'width':iw,'height':ih});found=True;break
   at=sb.find(needle,at+1)
  assert found,(p.name,key);seen.append(key)
 sheet_reports.append({'file':str(p),'sha256':s['sha256'],'actuallyViewedByPeer':True,'allOriginalCropPixelsPresentUnscaled':True,'placements':placed})
assert len(seen)==38 and set(seen)==set(by) and len(sheet_reports)==5
tasks=[];refcount=0
for c,co,o,fi,a in zip(cards,contracts,own['tasks'],fil['filings'],af):
 assert c['id']==co['id']==o['id']==fi['id']==a['id'];assert c['totalMarks']==co['totalMarks']==o['maxMarks'];assert c['topicId']==fi['canonicalTopicId']==a['topicId']=='classical-studies-legacy-10';assert fi['discoveryHeadings']==a['headings']
 q=norm(' '.join(by[k]['text']for k in co['questionRegions']if k.endswith('-question')));q=re.sub(r'^\([ivx]+\)\s*','',q);q=re.sub(r'\s*\(\d+\)$','',q);assert q==norm(c['questionText']),c['id']
 stems=[k for k in co['questionRegions']if k.endswith('-stem')];assert len(stems)==1;assert norm(c['stem'])==re.sub(r'^\([ivx]+\)\s*','',norm(by[stems[0]]['text']))
 raw=norm(' '.join(by[k]['text']for k in co['schemeRegions']if k!='general-valid-points'));raw=re.sub(r'^\([ivx]+\)\s*','',raw);raw=re.sub(r'^\([a-e]\s*\)\s*','',raw)
 if o['assessmentKind']=='fixedParts':
  raw=re.sub(r'^15 marks 3, 3, 3, 3, 3\s*','',raw);assert raw==norm(' '.join(r['verbatim']for r in c['rows']));assert [r['marks']for r in c['rows']]==o['publishedValues'];assert co['publishedAllocations']==o['publishedValues']
 else:assert raw==norm(c['rows'][0]['verbatim']),c['id']
 row=c['rows'][0];assert row['contextNote']==norm(by['general-valid-points']['text'])
 if o['assessmentKind']=='flexibleAllocation':assert row['kind']=='criterion' and row['marks']==c['totalMarks'] and row['publishedAllocations'] and [p['marks']for p in row['parts']]==o['publishedValues']==co['publishedAllocations']
 elif o['assessmentKind']=='printedTier':assert row['kind']=='criterion' and row['permittedMarks']==[0,2,5] and row['marks']==5
 elif o['assessmentKind']=='binaryCriterion':assert row['kind']=='point' and row['marks']==5
 elif o['assessmentKind']=='wholeCriterion':assert row['kind']=='criterion' and row['marks']==10 and row['permittedMarks']==list(range(11)) and not row.get('parts')
 refs=[]
 for m in [c['sourceMaterial']]+c.get('additionalSourceMaterials',[]):
  kind='scheme'if m.get('documentKind')=='scheme'else'paperx'if m['sourceFileid']=='LC008ALP004EV'else'paper'
  for z in m['regions']:
   matches=[x['key']for x in regions if x['kind']==kind and x['pdfPage']==z['p'] and x['region']==z['r']];assert len(matches)==1;refs+=matches
 assert sorted(refs)==sorted(co['questionRegions']+co['schemeRegions']+[co['illustrationRegion']]);refcount+=len(refs)
 tasks.append({'id':c['id'],'marks':c['totalMarks'],'exactQuestionAndWholeGuidance':True,'sourceValues':o['publishedValues'],'sourceQualifications':o['sourceQualifications'],'sourceContractAccepted':True,'runtimeAssessmentAccepted':False,'originalRegionReferences':refs,'canonicalTopicId':c['topicId'],'discoveryHeadings':fi['discoveryHeadings']})
ivc=next(c for c in cards if c['id'].endswith('t10ivc'));glyphs=ivc['rows'][0]['verbatim'].count('\uf0b7');assert glyphs==8
iii=next(c for c in cards if c['id'].endswith('t10iiic'));assert iii['rows'][0]['verbatim'].startswith('20 marks 7, 7, 6.\n\n')
receipt={'status':'PASS_SOURCE_AND_FILINGS_RUNTIME_UI_LIVE_PENDING','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'independence':own['independence'],'scope':own['scope'],'sourceOriginals':originals,'actualViews':{'fullOriginalPages':7,'ownCrops':38,'authorCrops':38,'ownNativeSheets':9,'authorNativeSheets':5},'sourceRegionVerification':reg_results,'actualAuthorNativeSheets':sheet_reports,'taskReconciliation':tasks,'regionReferences':refcount,'all25SourceCategoriesReconciled':True,'categoryDispositions':fil['categories'],'discoveryTaxonomyGaps':5,'knownO1UiGate':{'id':ivc['id'],'rawPdfBulletCodePoint':'U+F0B7','count':glyphs,'sourcePixels':'Eight proper printed bullets visible in source','required':'Original raw extracted text preserved. Text rendering must correctly show eight bullets or map the PDF glyph to ordinary Unicode bullets while retaining all words and source crops; verify every list item and both pro/con headings in own approved UI. No claim current renderer passes.'},'remaining':['Ten exact flexible allocations require own component and approved normal/Study phone/laptop light/dark tests; suffixThree developedpoints and four-slotallocation are not blanket approved by four-Athens314.','Source-explicit fivefixed3markmaplabels, discrete0/2/5identity, binary5Commodus andwhole10manualcriterion require exact independent controls and own UI proof.','Resolve five discoverytaxonomy gaps through authorized shared work. Preserve explicitGreek/Romandoublefiling.','Full maplabels/north/shading/scale andallphotographs, wholequote/listguidance andnumericcontrols readable inapprovedUI. H isoptionalexampleinivc andcannotbe forced asoneofminimumthreepaintings.','Whole runtime objects/order/routing/source links, originalpublicassets, latestCI andowner/independentlive checks.'],'pins':[{'path':str(p),'sha256':sha(p)}for p in [R/'original-boundaries-frozen.json',R/'independent-filings-categories-frozen.json',R/'verify-source-reconciliation.py',R/'own-native-sheets-actual-review.json',A/'cards-source-proposal.json',A/'assessment-contracts.json',A/'regions.json',A/'author-filings-frozen.json',A/'audit-25-source-checks.json',A/'native-source-review-manifest.json',A/'source-proposal-spacing-correction.json']]}
p=R/'independent-source-reconciliation.json';p.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'receiptSha256':sha(p),'tasks':len(tasks),'sourceReferences':refcount,'all25':True,'runtimeAccepted':False,'rawBulletUiGate':glyphs}))
