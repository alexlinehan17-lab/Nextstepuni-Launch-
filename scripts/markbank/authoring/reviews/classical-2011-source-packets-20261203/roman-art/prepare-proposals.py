from pathlib import Path
import json,re,hashlib,datetime
r=Path(__file__).parent;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();norm=lambda s:' '.join(s.split())
R={x['key']:x for x in json.loads((r/'regions.json').read_text())};assert len(R)==38 and all(x['actuallyInspected'] for x in R.values())
for x in R.values():assert sha(Path(x['imagePath']))==x['imageSha256'] and x['normalizedReconstructionTextExact']
general=norm(R['general-valid-points']['text']);assert general=='N.B Candidates may make valid points other than those listed in these notes'
def material(keys,scheme=False):
 rows=[R[k] for k in keys]
 d={'kind':'source-question','label':'ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION','title':'The original marking guidance for this question' if scheme else 'The printed question and necessary context','pages':list(dict.fromkeys(x['pdfPage'] for x in rows)),'regions':[{'p':x['pdfPage'],'r':x['region']} for x in rows],'sourceFileid':'LC008ALP000EV','attribution':'SEC Leaving Certificate Classical Studies 2011 Higher Level - Copyright State Examinations Commission.','presentationNote':'The original marking guidance and general instruction for this question.' if scheme else 'The original printed material required for this question.'}
 if scheme:d['documentKind']='scheme'
 return d
cards=[];contracts=[]
B=json.loads((r/'author-boundaries-frozen.json').read_text())['tasks']
for b in B:
 ident=b['proposedId'].removeprefix('clas-2011-hl-');roman=re.fullmatch(r't10([iv]+)[a-d]',ident)[1];letter=ident[-1];total=b['marks'];alloc=b['publishedAllocations']
 q=re.sub(r'\s*\('+str(total)+r'\)\s*$','',norm(R[ident+'-question']['text']))
 stem=re.sub(r'^\('+roman+r'\)\s*','',norm(R['t10'+roman+'-stem']['text']))
 source=R[ident+'-scheme']['text'];source=re.sub(r'^\s*\('+roman+r'\)\s*','',source);source=re.sub(r'^\s*\('+letter+r'\s*\)\s*','',source).strip()
 guidance='\n\n'.join(norm(p) for p in re.split(r'\n[ \t]*\n+',source) if p.strip());assert norm(guidance)==norm(source)
 if ident=='t10iiic':
  header=re.fullmatch(r'(20\s+marks\s+7,\s*7,\s*6\.)(\s+)(.*)',guidance,re.S);assert header
  guidance=norm(header[1])+'\n\n'+norm(header[3]);assert norm(guidance)==norm(source)
 if ident=='t10ia':
  names=re.findall(r'([a-e]\s*=\s*[^\n]+)',source);assert len(names)==5
  rows=[{'id':'label-'+str(chr(97+i)),'kind':'point','verbatim':norm(t),'marks':3} for i,t in enumerate(names)];rows[0]['contextNote']=general
 elif ident=='t10iiia':rows=[{'id':'identity','kind':'point','verbatim':guidance,'marks':5,'contextNote':general}]
 elif ident in ['t10iia','t10iiib']:
  rows=[{'id':'response','kind':'criterion','verbatim':guidance,'marks':total,'permittedMarks':[0,2,5] if ident=='t10iia' else list(range(11)),'contextNote':general}]
 else:
  assert 2<=len(alloc)<=4 and sum(alloc)==total
  assert re.search(r'\b'+str(total)+r'\s+marks\b',source)
  rows=[{'id':'response','kind':'criterion','verbatim':guidance,'marks':total,'permittedMarks':list(range(total+1)),'publishedAllocations':True,'parts':[{'id':'allocation-'+str(i+1),'verbatim':str(m),'marks':m,'permittedMarks':list(range(m+1))} for i,m in enumerate(alloc)],'contextNote':general}]
 photo=R['photo-'+b['photo']];illustration={'kind':'source-illustration','label':'PHOTOGRAPH '+b['photo'],'title':'The photograph from Paper X','pages':[photo['pdfPage']],'regions':[{'p':photo['pdfPage'],'r':photo['region']}],'sourceFileid':'LC008ALP004EV','attribution':norm(R['photo-attribution']['text'])+' Reproduced in SEC Leaving Certificate Classical Studies 2011 Higher Level Paper X.','presentationNote':'The original photograph accompanying this question.','displayInline':True}
 c={'id':b['proposedId'],'subjectId':'classical-studies','level':'higher','year':2011,'section':'Topic 10('+roman+')','topicId':'classical-studies-legacy-10','conceptId':'2011-higher-roman-art-'+ident,'questionRef':'2011 HL Topic 10('+roman+') Q('+letter+')','questionText':q,'stem':stem,'totalMarks':total,'coversAsks':1,'tariffModel':{'kind':'fixed'},'rows':rows,'sourceMaterial':material(['t10'+roman+'-stem',ident+'-question']),'additionalSourceMaterials':[illustration,material([ident+'-scheme','general-valid-points'],True)]}
 assert sum(row['marks'] for row in rows)==total;cards.append(c)
 contracts.append({'id':c['id'],'totalMarks':total,'questionRegions':['t10'+roman+'-stem',ident+'-question'],'illustrationRegion':'photo-'+b['photo'],'schemeRegions':[ident+'-scheme','general-valid-points'],'publishedAllocations':alloc,'proposedAssessment':b['assessmentBoundaryReason'],'wholeTaskAndCompleteGuidance':True,'independentAcceptance':False})
assert len(cards)==14 and sum(c['totalMarks'] for c in cards)==200
f=json.loads((r/'source-findings.json').read_text());audit=json.loads((r.parent/'classical-2011-higher-philosophy-next-20261203/audit-25-source-checks.json').read_text());assert len(f)==len(audit['categories'])==25
for x in audit['categories']:x['sourceDisposition']=f[x['id']];x['releaseAccepted']=False
audit['scope']='Fourteen2011 Higher Roman Art source proposals; eight full original pages and38 crops on five native sheets actually inspected. Four complete Paper X images, exact task boundaries and original tariffs. Five discovery gaps and independent/control/runtime/UI/live gates remain.'
for n,v in [('cards-source-proposal.json',cards),('assessment-contracts.json',contracts),('audit-25-source-checks.json',audit)]:
 p=r/n;assert not p.exists();p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
packet={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'SOURCE_PROPOSAL_ONLY_INDEPENDENT_RECONCILIATION_REQUIRED','tasks':14,'optionalPracticeMarks':200,'originalWholePaperMarks':300,'proposalSha256':sha(r/'cards-source-proposal.json'),'sourceRegionsSha256':sha(r/'regions.json'),'authorBoundaryFreezeSha256':sha(r/'author-boundaries-frozen.json'),'authorFilingFreezeSha256':sha(r/'author-filings-frozen.json'),'allocationContractsSha256':sha(r/'assessment-contracts.json'),'all25SourceCategoriesReviewed':True,'runtimeImported':False,'controlGate':'Independent source, shared descriptor allocation/partial identity/whole criterion controls, discovery taxonomy gaps and own approved UI checks remain. No release or subject completion claim.'}
(r/'review-packet.json').write_text(json.dumps(packet,indent=2)+'\n');print(json.dumps(packet))
