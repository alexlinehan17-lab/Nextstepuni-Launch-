#!/usr/bin/env python3
"""Assemble13 source-faithful candidates using existing named/scalar/reference/point shapes.
This only writes review proposals. No authored-deck import, shared edit or control acceptance.
"""
import json,pathlib,hashlib,datetime,re
r=pathlib.Path(__file__).resolve().parent
load=lambda n:json.loads((r/n).read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
norm=lambda s:re.sub(r'\s+',' ',s).strip()
files=['higher-literature-source-contracts-v2.json','higher-art-philosophy-source-contracts-context-v3.json','higher-literature-source-regions-corrected.json','higher-art-philosophy-source-regions-context-v4.json','higher-literature-filings-and25-source-categories.json','higher-art-philosophy-filings-and25-source-categories.json']
datasets=[load(n) for n in files]
contracts={c['sourceKey']:c for x in datasets[:2] for c in x['contracts']};regions={t['sourceKey']:t for x in datasets[2:4] for t in x['tasks']};filings={f['sourceKey']:f for x in datasets[4:] for f in x['filings']}
selection={'t5ia':'named-components','t6ia':'one-priced-response','t7ib':'whole-reference','t8iiib':'whole-identification','t8iiid':'whole-identification','t8iva':'whole-identification','t8ivb':'whole-identification','t9ivc':'one-priced-response','t10ic':'one-priced-response','t10iia':'whole-identification','t10iid':'one-priced-response','t10iva':'whole-identification','t10ivb':'whole-reference'}
topics={5:'drama',6:'epic',7:'writers',8:'greek-art',9:'philosophy',10:'roman-art'}
general=datasets[0]['generalScheme']['text'];assert general==datasets[1]['generalScheme']['text'];general_note=general[general.index('In marking a candidate’s work,'):]
existing=load('history-cards-source-proposal-v2.json');assert not any(c['id']=='clas-2012-hl-'+key for c in existing for key in selection)

def coords(e):
 c=e['region'];out={'p':c['p'],'r':[c[k] for k in ['x0','y0','x1','y1']]}
 if c.get('h'):out['h']=c['h']
 return out
def material(entries,kind):
 out={'kind':'source-illustration' if kind=='picture' else 'source-question','label':'PAPER X' if kind=='picture' else 'ORIGINAL MARKING GUIDANCE' if kind=='scheme' else 'PRINTED QUESTION','title':'The required original photograph' if kind=='picture' else 'The original marking guidance for this question' if kind=='scheme' else 'The printed question and necessary context','pages':list(dict.fromkeys(e['region']['p'] for e in entries)),'regions':[coords(e) for e in entries],'sourceFileid':'LC008ALP004EV' if kind=='picture' else 'LC008ALP000EV','attribution':'SEC Leaving Certificate Classical Studies2012 Higher Level — © State Examinations Commission.','presentationNote':'The original printed material required for this question.' if kind!='scheme' else 'The original marking guidance and general instruction for this question.'}
 if kind=='scheme':out['documentKind']='scheme'
 if kind=='picture':
  out['displayInline']=True
  credit=list(dict.fromkeys(e.get('publishedCredit','') for e in entries));out['attribution']+=' '+' '.join(x for x in credit if x)
 return out
cards=[];proposal_filings=[];assessment=[]
for key,kind in selection.items():
 c=contracts[key];rr=regions[key];f=filings[key];total=c['totalMarks'];match=re.fullmatch(r't(\d+)(iv|iii|ii|i)([a-d]?)',key);topic,roman,letter=int(match[1]),match[2],match[3]
 guide=re.sub(r'^\([a-d]\)\s*','',c['scheme']['text']);assert norm(guide) in norm(c['scheme']['text'])
 if kind=='whole-reference':
  rows=[{'id':'guidance','kind':'point','verbatim':guide,'marks':None},{'id':'general-guidance','kind':'point','verbatim':general_note,'marks':None}]
 elif kind=='whole-identification':
  rows=[{'id':'answer','kind':'point','verbatim':guide,'marks':total,'contextNote':general_note}]
 else:
  rows=[{'id':'response','kind':'criterion','verbatim':guide,'marks':total,'permittedMarks':list(range(total+1)),'contextNote':general_note}]
  if kind=='named-components':
   assert key=='t5ia';parts=c['namedCriteria'];assert sum(p['marks'] for p in parts)==total
   for p in parts:assert norm(p['label']) in norm(guide)
   rows[0]['parts']=[{'id':['immediate-danger','politicians','poets-influence'][i],'verbatim':p['label'],'marks':p['marks'],'permittedMarks':list(range(p['marks']+1))} for i,p in enumerate(parts)]
   assert 'publishedAllocations' not in rows[0]
  else:assert c.get('publishedAllocations') in [None,[total]]
 if c.get('labelAnomaly'):
  rows[0]['contextNote']=f"The scheme labels this answer ({c['schemePrintedQuestionLabel']}); the printed question is ({roman})."+'\n\n'+rows[0].get('contextNote','')
 stems=[norm(c['sharedStem']['text'])] if c['sharedStem'] else []
 if c['additionalContext']:
  required=c['additionalContext']['required'];stems+=([required] if isinstance(required,str) else required)
 card={'id':'clas-2012-hl-'+key,'subjectId':'classical-studies','level':'higher','year':2012,'section':f'Topic {topic}({roman})','topicId':f['canonicalTopicId'],'conceptId':f'2012-higher-{topics[topic]}-{key}','questionRef':f'2012 HL Topic {topic}({roman})'+(f' Q({letter})' if letter else ''),'questionText':(f'({letter}) ' if letter else '')+norm(c['question']['text']),'totalMarks':total,'coversAsks':1,'tariffModel':{'kind':'questionTotal' if kind=='whole-reference' else 'fixed'},'rows':rows,'sourceMaterial':material(rr['paper'],'paper'),'additionalSourceMaterials':[]}
 if stems:card['stem']='\n\n'.join(stems)
 if rr.get('picture'):card['additionalSourceMaterials'].append(material(rr['picture'],'picture'))
 general_regions=datasets[2 if topic<8 else 3]['generalScheme'];card['additionalSourceMaterials'].append(material(rr['scheme']+general_regions,'scheme'))
 if kind=='whole-reference':card['answerPresentation']='reference'
 cards.append(card);proposal_filings.append({'id':card['id'],'headings':f['headings']})
 assessment.append({'id':card['id'],'sourceKey':key,'sourceContractFile':files[0 if topic<8 else 1],'sourceRequirement':c['requirements'],'candidateKind':kind,'sourceQuestionNormalizedExact':norm(card['questionText'])==norm((f'({letter}) ' if letter else '')+c['question']['text']),'schemeWordsAndParagraphsExactExceptLocalPartLabel':guide==re.sub(r'^\([a-d]\)\s*','',c['scheme']['text']),'namedPartsSourceExact':kind!='named-components' or all(norm(p['verbatim']) in norm(guide) for p in rows[0]['parts']),'headingReady':bool(f['headings']),'controlAccepted':False,'uiAccepted':False,'releaseAccepted':False})
assert len(cards)==13 and len({c['id'] for c in cards})==13
assert len([a for a in assessment if not a['headingReady']])==1 and next(a for a in assessment if not a['headingReady'])['sourceKey']=='t7ib'
for n,data in [('higher-existing-shapes13-cards-proposal-context-v3.json',cards),('higher-existing-shapes13-filings-proposal-context-v3.json',proposal_filings)]:
 p=r/n;assert not p.exists();p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'SOURCE_FAITHFUL_EXISTING_SHAPE_CANDIDATES_NO_IMPORT_OR_RUNTIME_ACCEPTANCE','inputBindings':{n:sha(r/n) for n in files},'sourceOnly':True,'selection':{'namedCriterion':1,'singlePricedResponse':4,'wholeReference':2,'wholeIdentification':6},'candidateCount':13,'filingReady':12,'headingHeld':['clas-2012-hl-t7ib'],'runtimeCheckRequired':'Original named parts must remain named, scalar guidance whole, exact identities independent; reference cards save0/0. Test actual current helper/reconciler and zero/partial/full/callback behavior remotely. This is not an implicit acceptance of every whole source task as numeric.','pictureRule':'Complete source-reviewed PaperX regions are inline on the question side, with the original PDF reader; current-frame/picture-loader behavior requires later actual review.','candidateChecks':assessment,'outputs':{n:sha(r/n) for n in ['higher-existing-shapes13-cards-proposal-context-v3.json','higher-existing-shapes13-filings-proposal-context-v3.json']},'scriptSha256':sha(pathlib.Path(__file__)),'sharedCodeEdits':False,'productImported':False,'remaining':'Independent source-to-card comparison, precise current-model eligibility, hosted-source identity and complete approved UI/scoring QA. One poetry filing remains Claude-owned.'}
p=r/'higher-existing-shapes13-proposal-assembly-context-v3.json';assert not p.exists();p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'cards':13,'filingReady':12,'sha256':sha(p),'outputs':receipt['outputs']}))
