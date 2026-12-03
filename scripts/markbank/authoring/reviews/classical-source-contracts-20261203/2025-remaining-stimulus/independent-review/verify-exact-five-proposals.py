import json,hashlib,datetime,re,itertools,fitz
from pathlib import Path
O=Path(__file__).parent;P=O.parent.parent/'REVIEW/classical-2025-remaining-stimulus-20261203'
h=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();get=lambda n:json.loads((P/n).read_text());norm=lambda s:re.sub(r'\s+','',s)
pin='e0d88a45b1622bfa0bab5fd5d88be4b720a7471bd3a7b831a7bfa46a017ed6e7';assert h(P/'cards-source-proposal.json')==pin
cards=get('cards-source-proposal.json');regions=get('regions.json');by={x['key']:x for x in regions};assert len(cards)==5 and len(regions)==18
for x in regions:
 assert h(x['sourcePath'])==x['sourceSha256'] and h(x['imagePath'])==x['imageSha256']
 with fitz.open(x['sourcePath']) as pdf:
  page=pdf[x['pdfPage']-1];rect=page.rect;r=x['region'];clip=fitz.Rect(r[0]*rect.width,r[1]*rect.height,r[2]*rect.width,r[3]*rect.height)
  assert norm(page.get_text(clip=clip))==norm(x['text']),x['key']
expected=[
 ('hl7',20,'classical-studies-2-1',[list(range(8)),list(range(8)),list(range(7))],['hl7-question'],['hl7-maps'],['hl7-guidance','higher-zero']),
 ('hl9c',6,'classical-studies-3-2',None,['hl9c-question'],[],['hl9c-guidance','higher-zero']),
 ('ol3c',12,'classical-studies-3-2',[[0,4,9],[0,1,3]],['ol3c-question'],[],['ol3c-guidance','ordinary-zero']),
 ('hl10b',18,'classical-studies-3-1',[[0,1],list(range(5)),[0,1],list(range(5)),[0,1],list(range(4)),[0,1],list(range(4))],['hl10b-common','hl10b-question','hl10b-optional-drawing'],['hl10b-image-h'],['hl10b-guidance','higher-zero']),
 ('ol6',30,'classical-studies-2-1',[[0,5,15,20],[0,5,10]],['ol6-question'],['ol6-maps'],['ol6-guidance','ol6-indicative-material','ordinary-zero'])]
filings=get('author-filings.json')['cards'];checks=[];prior={x['id']:x for x in get('existing-repair-candidates.json')}
for c,spec,f in zip(cards,expected,filings):
 key,total,topic,parts,paper,images,scheme=spec
 assert c['id']==f['id'] and c['topicId']==f['topicId']==topic and f['additionalTopicIds']==[]
 if key=='hl10b':assert f['headings']==['classical-studies-higher-temples']
 assert c['totalMarks']==total and len(c['rows'])==1
 questionSource=by[key+'-question']['text'];actual=(c.get('stem','')+c['questionText']) if key=='ol6' else c['questionText']
 assert norm(actual)==norm(questionSource),c['id']
 if key=='hl10b':assert norm(c['stem'])==norm(by['hl10b-common']['text'])
 row=c['rows'][0];assert row['kind']=='criterion' and row['marks']==total and not row.get('publishedAllocations')
 if parts:
  assert [x['permittedMarks'] for x in row['parts']]==parts
  assert [x['marks'] for x in row['parts']]==[max(x) for x in parts]
  sums=sorted(set(sum(x) for x in itertools.product(*parts)));assert sums==row['permittedMarks']
 else:assert row['permittedMarks']==[0,2,4,6] and 'parts' not in row
 guidance=''.join(by[x]['text'] for x in scheme)
 if key=='hl7':guidance=re.sub(r'^\s*7\.\s*','',guidance)
 # Two printed columns are read column-wise, moving only their plus separator.
 comparison=lambda text:norm(text).replace('+','') if key in ['ol3c','ol6'] else norm(text)
 assert comparison(guidance)==comparison(row['verbatim']),key+' completeguidance'
 materials=[c['sourceMaterial']]+c['additionalSourceMaterials'];groups=[paper]+([images] if images else [])+[scheme]
 assert len(materials)==len(groups)
 for material,group in zip(materials,groups):
  rr=[by[k] for k in group];assert material['regions']==[{'p':x['pdfPage'],'r':x['region']} for x in rr]
  assert material['pages']==list(dict.fromkeys(x['pdfPage'] for x in rr))
  assert material['sourceFileid']==Path(rr[0]['sourcePath']).stem
 assert materials[-1]['documentKind']=='scheme'
 if c['id'] in prior:assert c['conceptId']==prior[c['id']]['conceptId']
 checks.append({'id':c['id'],'marks':total,'exactQuestionAndGuidance':True,'exactSourceBindings':True,'numericComponentSumsMatch':True,'canonicalTopicId':topic,'headings':f['headings'],'sha256':hashlib.sha256(json.dumps(c,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()})
for fig in get('figure-inputs.json'):
 c=next(c for c in cards if c['id']==fig['cardId']);assert c['questionFigureKey']==fig['key'] and h(fig['sourceImagePath'])==fig['sha256']==by[fig['sourceRegionKey']]['imageSha256']
audit=get('audit-25-source-checks.json');assert len(audit['categories'])==25
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_EXACT_FIVE_SOURCE_PROPOSALS_RUNTIME_PAIRING_ANYORDER_CONDITIONS_PENDING','proposalSha256':pin,'independentOriginalFreezes':[{'file':n,'sha256':h(O/n)} for n in ['independent-boundaries-filings-frozen.json','additional-repair-independent-freeze.json']],'originalFullPagesActuallyViewed':17,'regionsActuallyViewed':[{'key':x['key'],'imageSha256':x['imageSha256']} for x in regions],'independentPDFExtractionMatches':18,'checks':checks,'tableTextHandling':'OL3c/OL6 printed left and right columns read in full, only moving plus delimiter between complete columns; all words/punctuation otherwise exact ignoring whitespace.','headingCorrection':'Author filing successor now uses exact higher-temples; original guessed slug retained only in originalfreeze evidence.','numericScope':'Source component intervals/discretebands and complete sums match published allocations. This does not certify current generic-controls semantics.','requiredRuntimeGates':get('runtime-gates.json')['cards'],'pairingDecision':'HL10b eight numeric components must remain four unambiguous name/description pairs. Higher weights may be assigned to any qualifying written response; IDs feature1..4 are allocationpositions. Shared UI/source-bound contract and approved interaction evidence must establish that mapping before import. Same anyorder proof appliesHL7,OL3c,OL6.','sourceCategoriesReviewed':[{'id':x['id'],'sourceDisposition':x['sourceDisposition']} for x in audit['categories']],'runtimeAccepted':False,'visualAccepted':False,'liveAccepted':False}
f=O/'exact-five-source-proposal-review.json';f.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'status':report['status'],'cards':5,'regions':18,'sha256':h(f)}))
