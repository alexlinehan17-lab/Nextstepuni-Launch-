from pathlib import Path
import json,re,hashlib,datetime
r=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
norm=lambda s:' '.join(s.split())
regions=json.loads((r/'regions.json').read_text());R={x['key']:x for x in regions}
assert len(R)==42 and all(x['actuallyInspected'] for x in regions)
for x in regions:assert sha(Path(x['imagePath']))==x['imageSha256'] and x['normalizedReconstructionTextExact']
general=norm(R['general-valid-points']['text']);assert general=='N.B Candidates may make valid points other than those listed in these notes'
boundary=json.loads((r/'author-boundaries-frozen.json').read_text())
def material(keys,scheme=False,figure=False):
 rows=[R[k]for k in keys];files={Path(x['sourcePath']).stem for x in rows};assert len(files)==1
 d={'kind':'source-illustration' if figure else 'source-question','label':keys[0].replace('photograph-','PHOTOGRAPH ') if figure else ('ORIGINAL MARKING GUIDANCE'if scheme else 'PRINTED QUESTION'),'title':('The photograph from Paper X'if figure else ('The original marking guidance for this question'if scheme else 'The printed question and necessary context')),'pages':list(dict.fromkeys(x['pdfPage']for x in rows)),'regions':[{'p':x['pdfPage'],'r':x['region']}for x in rows],'sourceFileid':files.pop(),'attribution':('Photographs A, B, C, D are taken from A handbook of Greek Art, G. Richter, Phaidon Press. Reproduced in SEC Leaving Certificate Classical Studies 2011 Higher Level Paper X.' if figure else 'SEC Leaving Certificate Classical Studies 2011 Higher Level - Copyright State Examinations Commission.'),'presentationNote':('The original photograph needed for this question.' if figure else ('The original marking guidance and general instruction for this question.' if scheme else 'The original printed material required for this question.'))}
 if scheme:d['documentKind']='scheme'
 if figure:d['displayInline']=True
 return d
cards=[];contracts=[]
for task in boundary['tasks']:
 ident=task['proposedId'].removeprefix('clas-2011-hl-');roman,letter=re.fullmatch(r'Topic 8\((i{1,3}|iv)\) Q\(([a-e])\)',task['ref']).groups();total=task['marks'];kind=task['assessmentKind'];values=task['publishedValues'];photo=task['necessaryPhotograph']
 q=re.sub(r'^\('+roman+r'\)\s*','',norm(R[ident+'-question']['text']));q=re.sub(r'\s*\('+str(total)+r'\)\s*$','',q)
 schemes=['t8ive-1-scheme','t8ive-2-scheme']if ident=='t8ive'else[ident+'-scheme']
 source='\n'.join(R[k]['text']for k in schemes);source=re.sub(r'^\s*\('+roman+r'\)\s*','',source);source=re.sub(r'^\s*\('+letter+r'\)\s*','',source).strip()
 guidance='\n\n'.join(norm(p)for p in re.split(r'\n[ \t]*\n+',source)if p.strip());assert norm(guidance)==norm(source)
 if kind=='publishedAllocations':
  assert sum(values)==total
  rows=[{'id':'response','kind':'criterion','verbatim':guidance,'marks':total,'permittedMarks':list(range(total+1)),'publishedAllocations':True,'parts':[{'id':'allocation-'+str(i+1),'verbatim':str(m),'marks':m,'permittedMarks':list(range(m+1))}for i,m in enumerate(values)],'contextNote':general}]
 elif kind=='twoExplicitPoints':
  a,b=re.fullmatch(r'(Lekythos \(5\)) (used for storing oil \(also a grave offering\) \(5\)\.)\s*\(10 marks\)',norm(source)).groups()
  rows=[{'id':'type','kind':'point','verbatim':a,'marks':5,'contextNote':general},{'id':'function','kind':'point','verbatim':b,'marks':5}]
 elif kind=='fourNamedDefinitions':
  definitions=re.search(r'Skene:.*',norm(source)).group();pieces=definitions.split('; ');assert len(pieces)==4
  expected=['Skene:','orchestra:','parodos:','theatron:'];assert all(s.startswith(prefix)for s,prefix in zip(pieces,expected))
  rows=[{'id':term[:-1].lower(),'kind':'point','verbatim':text+(';'if i<3 else ''),'marks':5}for i,(term,text)in enumerate(zip(expected,pieces))];rows[0]['contextNote']=general
 else:
  rows=[{'id':'response','kind':'point'if kind=='point'else'criterion','verbatim':guidance,'marks':total,'contextNote':general}]
  if kind!='point':rows[0]['permittedMarks']=values
 assert sum(row['marks']for row in rows)==total
 c={'id':task['proposedId'],'subjectId':'classical-studies','level':'higher','year':2011,'section':'Topic 8('+roman+')','topicId':'classical-studies-legacy-8','conceptId':'2011-higher-greek-art-'+ident,'questionRef':'2011 HL Topic 8('+roman+') Q('+letter+')','questionText':q,'totalMarks':total,'coversAsks':1,'tariffModel':{'kind':'fixed'},'rows':rows}
 qregions=[ident+'-question'];contextEvidence=[]
 if roman in ['ii','iii']:
  stemkey='theatre-stem'if roman=='ii'else'stele-stem';c['stem']=re.sub(r'^\('+roman+r'\)\s*','',norm(R[stemkey]['text']));qregions.insert(0,stemkey);contextEvidence=[stemkey]
 elif ident in ['t8ib','t8ic']:
  c['stem']='Context: The vase is shown in Photograph A on Paper X.';contextEvidence=['t8ia-question']
 elif ident in ['t8ivb','t8ivc','t8ivd']:
  c['stem']='Context: The statue is shown in Photograph D on Paper X.';contextEvidence=['t8iva-question']
 c['sourceMaterial']=material(qregions)
 c['additionalSourceMaterials']=([material(['photograph-'+photo],figure=True)]if photo else [])+[material(schemes+['general-valid-points'],scheme=True)]
 cards.append(c)
 contracts.append({'id':c['id'],'totalMarks':total,'questionRegions':qregions,'contextEvidenceRegions':contextEvidence,'schemeRegions':schemes+['general-valid-points'],'photograph':photo or None,'photographRegions':['photograph-'+photo]if photo else [],'assessmentKind':kind,'publishedValues':values,'sourceContract':task['assessmentBoundaryReason'],'proposedAssessment':'Full exact own guidance before source-backed point, discrete partial-credit or flexible published-allocation controls as applicable. Never invent named-event prices, unsupported partial values or sibling totals.','independentAcceptance':False,'runtimeImportGate':'INDEPENDENT_CHARIOTEER_PARTIAL_CREDIT_INTERPRETATION_REQUIRED'if ident=='t8iva'else'INDEPENDENT_SOURCE_TAXONOMY_AND_SHARED_CONTROL_PLUS_OWN_RUNTIME_QA_REQUIRED'})
assert len(cards)==17 and sum(c['totalMarks']for c in cards)==200
findings=json.loads((r/'source-findings.json').read_text());audit=json.loads((r.parent/'classical-2011-higher-alexander-next-20261203/audit-25-source-checks.json').read_text());assert len(audit['categories'])==len(findings)==25
for c in audit['categories']:c['sourceDisposition']=findings[c['id']];c['releaseAccepted']=False
audit['scope']='Seventeen2011 Higher Greek Art source proposals;42native crops actually reviewed across7 unscaled sheets. Includes separate originalPaperX and every full scheme continuation. Twelve discovery filings unresolved, charioteer semantic contract and all owncontrol/UI/live gates remain pending.'
for name,value in [('cards-source-proposal.json',cards),('assessment-contracts.json',contracts),('audit-25-source-checks.json',audit)]:
 p=r/name;assert not p.exists();p.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
packet={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'SOURCE_PROPOSAL_ONLY_INDEPENDENT_RECONCILIATION_REQUIRED','tasks':17,'optionalPracticeMarks':200,'originalWholePaperMarks':300,'proposalSha256':sha(r/'cards-source-proposal.json'),'sourceRegionsSha256':sha(r/'regions.json'),'authorBoundaryFreezeSha256':sha(r/'author-boundaries-frozen.json'),'authorFilingFreezeSha256':sha(r/'author-filings-frozen.json'),'allocationContractsSha256':sha(r/'assessment-contracts.json'),'all25SourceCategoriesReviewed':True,'runtimeImported':False,'controlGate':'Discrete source partials including charioteer semantics, seven flexible allocations/descriptor, four fixed nameddefinitions and separatePaperX inline rendering need independent source/sharedcontrol/ownQA acceptance. Twelve discoveryfilings unresolved.'}
(r/'review-packet.json').write_text(json.dumps(packet,indent=2)+'\n');print(json.dumps(packet,indent=2))
