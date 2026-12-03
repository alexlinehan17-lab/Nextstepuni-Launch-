import pathlib,json,hashlib,re,datetime,fitz
r=pathlib.Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/classical-2026-higher-extended-next-20261203')
o=pathlib.Path(__file__).parent
h=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
norm=lambda s:re.sub(r'\s+','',s)
expected='8441e851a0ced9f2b2b58cae33daab8a4fdff2d42229020062da3f015fe9cfde'
assert h(r/'cards-source-proposal.json')==expected
assert h(o/'independent-boundaries-filings-frozen.json')=='4b033bef2df75a4bcb1da34d1ef54fa6833ad1648a7cee827cccef8a4f21341a'
freeze=json.loads((o/'independent-boundaries-filings-frozen.json').read_text())
reconciliation=json.loads((o/'filing-boundary-reconciliation.json').read_text())
cards=json.loads((r/'cards-source-proposal.json').read_text())
regions=json.loads((r/'regions.json').read_text());by={x['key']:x for x in regions}
filings=json.loads((r/'author-filings.json').read_text())['cards']
assert len(cards)==6 and len(regions)==14
for x in regions:
 assert h(x['imagePath'])==x['imageSha256'] and h(x['sourcePath'])==x['sourceSha256']
 with fitz.open(x['sourcePath']) as pdf:
  page=pdf[x['pdfPage']-1];rect=page.rect;rx=x['region'];clip=fitz.Rect(rx[0]*rect.width,rx[1]*rect.height,rx[2]*rect.width,rx[3]*rect.height)
  assert norm(page.get_text(clip=clip))==norm(x['text']),x['key']
checks=[]
for c,f,a in zip(cards,reconciliation['tasks'],filings):
 q=c['id'].split('-q')[-1];assert q==f['q'] and a['id']==c['id']
 source=by['q'+q+'-question']['text'].replace('(80 marks)','')
 assert norm(c['questionText'])==norm(source),c['id']
 if q=='11b': assert norm(c['stem'])==norm(by['q11b-quotation']['text'])
 topics=[c['topicId']]+c.get('additionalTopicIds',[])
 assert topics==f['topicIds']==[a['topicId']]+a.get('additionalTopicIds',[])
 assert a['headings']==[f['heading']]
 assert c['totalMarks']==80 and sum(x['marks'] for x in c['rows'])==80 and c['rows']==cards[0]['rows']
 assert [x['id'] for x in c['rows']]==['p1','p2','p3','p4','quality']
 for row in c['rows'][:4]: assert row['kind']=='criterion' and row['marks']==15 and row['permittedMarks']==[0,*range(3,16)]
 assert c['rows'][4]['marks']==20 and c['rows'][4]['permittedMarks']==list(range(21))
 paper=[by['q11b-quotation'],by['q11b-question']] if q=='11b' else [by['optional-allocation'],by['q'+q+'-question']]
 scheme=[x for x in regions if x['role']=='scheme']
 for material,rr in [(c['sourceMaterial'],paper),(c['additionalSourceMaterials'][0],scheme)]:
  assert material['regions']==[{'p':x['pdfPage'],'r':x['region']} for x in rr]
  assert material['pages']==list(dict.fromkeys(x['pdfPage'] for x in rr)) and material['sourceFileid']=='LC008ALP000EV'
 assert c['additionalSourceMaterials'][0]['documentKind']=='scheme'
 checks.append({'id':c['id'],'questionExactIgnoringWhitespace':True,'sourceRegionBindingsExact':True,'marksAndReconciledFilingsExact':True,'cardSha256':hashlib.sha256(json.dumps(c,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()})
def guidance(s): return norm(re.sub(r'(?m)^\s*[o○]\s+','• ',s))
rows=cards[0]['rows']
assert guidance(by['allocation-conditions']['text']) in guidance(rows[0]['contextNote'])
for row in rows[:4]: assert guidance(by['development']['text']) in guidance(row['contextNote'])
assert guidance(by['quality']['text']) in guidance(rows[4]['contextNote'])
combined=re.sub(r'^\s*Marks\s+Grade\s+','',by['combined-descriptors']['text'])
assert guidance(combined) in guidance(rows[4]['contextNote'])
example=rows[0]['contextNote']
assert example.count('Expands on previous point by including new evidence and new/ further development.')==3
assert example.count('Makes new point, includes evidence and makes development.')==3
assert 'Point/ Paragraph 1: Makes point, includes evidence and makes development.' in example
for row in rows: assert 'Zero — Zero marks awarded.' in row['contextNote']
assert 'support of their points' in rows[4]['contextNote']
audit=json.loads((r/'audit-25-source-checks.json').read_text());assert len(audit['categories'])==25
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_EXACT_SIX_SOURCE_PROPOSALS_2026_HIGHER_RUNTIME_PENDING','proposalSha256':expected,'independentFreezeSha256':h(o/'independent-boundaries-filings-frozen.json'),'independence':freeze['independence'],'filingReconciliationSha256':h(o/'filing-boundary-reconciliation.json'),'filingReconciliation':reconciliation['changes'],'q11bBoundary':reconciliation['q11bBoundary'],'fullPagesActuallyViewed':7,'regionsActuallyViewed':[{'key':x['key'],'imageSha256':x['imageSha256']} for x in regions],'independentPDFExtractionMatchesAll14Regions':True,'checks':checks,'guidanceReadAndVerified':['Own2026 bands14–15/12–13/10–11/3–9 and16–20/11–15/1–10, explicit zero,4x15+20.','Complete development, quality and combined80descriptor words/punctuation verified against PDF region text; only whitespace/bullet layout normalized. This source actually includes support of, structured in Good Quality, irrelevant details and at most/basic.','Four-unit continuation example retains previous-point extension OR new point; not four different compulsory themes.','Full common Zeus quotation and three original alternatives11b; wholeHorace task12; completePhiloctetes line13; foreign-peoples comparison14; same selected temple in both15parts; completeJuvenal quote and both spectacle buildings16.'],'sourceCategoriesReviewed':[{'id':x['id'],'sourceDisposition':x['sourceDisposition'],'scope':'Source review only'} for x in audit['categories']],'requiredBeforeRuntime':['Q15 incomplete requires at mostTHREE positive development units AND quality10, fixed80. Four lower positive units under45 must be rejected; no aggregate-only proxy.','Source-bound unpriced ownpart confirmations, reassessment afterchanges, explicitzero versuspending, no full-mark bypass, supported shared metadata.','Exact compiler/preservation, ownAtlas/Practice, approved phone/laptop light/dark guidance/readers/scoring, latest-main CI and serialized liveproof.'],'runtimeAccepted':False,'visualAccepted':False,'liveAccepted':False}
f=o/'exact-source-proposal-review.json';f.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'status':report['status'],'cards':6,'regions':14,'receiptSha256':h(f)}))
