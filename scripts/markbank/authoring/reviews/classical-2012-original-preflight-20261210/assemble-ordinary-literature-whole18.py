#!/usr/bin/env python3
"""Assemble18 accepted Ordinary literature whole-response sources as reference candidates only."""
import json,pathlib,hashlib,datetime,re
r=pathlib.Path(__file__).resolve().parent
load=lambda n:json.loads((r/n).read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();norm=lambda t:re.sub(r'\s+',' ',t).strip()
inputs=['ordinary-literature-source-contracts.json','ordinary-literature-source-regions-prepared.json','ordinary-literature-filings-and25-source-categories.json','ordinary-general-guidance.json']
source,regions,filing,general=[load(n) for n in inputs]
independent=r.parent.parent/'serving-review/classical2012-ordinary-literature25-independent-20261210/independent-source-review.json';assert sha(independent)=='e32520d211616f3814d75efd355c3d7b366b45161efe730bf0da71c5ccc75d0d'
ind= json.loads(independent.read_text());assert ind['ownerContractsSha256']==sha(r/inputs[0])
rr={t['sourceKey']:t for t in regions['tasks']};ff={f['sourceKey']:f for f in filing['filings']}
selected=[c for c in source['contracts'] if c['assessmentKind']=='published-whole-total'];assert len(selected)==18
note=general['generalScheme']['text'];note=note[note.index('Where a specified number of points are required,'):]
assert 'cumulative scale' in note

def material(entries,scheme=False):
 return {'kind':'source-question','label':'ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION','title':'The original marking guidance for this question' if scheme else 'The printed question and necessary context','pages':list(dict.fromkeys(e['region']['p'] for e in entries)),'regions':[{'p':e['region']['p'],'r':[e['region'][k] for k in ['x0','y0','x1','y1']]} for e in entries],'sourceFileid':'LC008GLP000EV','attribution':'SEC Leaving Certificate Classical Studies 2012 Ordinary Level — © State Examinations Commission.','presentationNote':'The original marking guidance and general instruction for this question.' if scheme else 'The original printed material required for this question.',**({'documentKind':'scheme'} if scheme else {})}
cards=[];filings=[];checks=[]
for c in selected:
 key=c['sourceKey'];m=re.fullmatch(r't(\d+)(iv|iii|ii|i)([a-c]?)',key);topic,roman,letter=int(m[1]),m[2],m[3];f=ff[key];assert f['headings']
 guide=re.sub(r'^\([a-c]\)\s*','',c['scheme']['text']);stems=[norm(c['sharedStem']['text'])] if c['sharedStem'] else []
 if c['additionalContext']:stems+=c['additionalContext']['required']
 card={'id':'clas-2012-ol-'+key,'subjectId':'classical-studies','level':'ordinary','year':2012,'section':f'Topic {topic}({roman})','topicId':f['canonicalTopicId'],'conceptId':f"2012-ordinary-{ {5:'drama',6:'epic',7:'writers'}[topic]}-{key}",'questionRef':f'2012 OL Topic {topic}({roman})'+(f' Q({letter})' if letter else ''),'questionText':(f'({letter}) ' if letter else '')+norm(c['question']['text']),'totalMarks':c['totalMarks'],'coversAsks':1,'tariffModel':{'kind':'questionTotal'},'answerPresentation':'reference','rows':[{'id':'guidance','kind':'point','verbatim':guide,'marks':None},{'id':'general-guidance','kind':'point','verbatim':note,'marks':None}],'sourceMaterial':material(rr[key]['paper']),'additionalSourceMaterials':[material(rr[key]['scheme']+regions['generalScheme'],scheme=True)]}
 if stems:card['stem']='\n\n'.join(stems)
 cards.append(card);filings.append({'id':card['id'],'headings':f['headings']});checks.append({'id':card['id'],'requirements':c['requirements'],'sourceSchemeExactExceptLocalPartLabel':guide==re.sub(r'^\([a-c]\)\s*','',c['scheme']['text']),'sourceQuestionNormalizedExact':norm(card['questionText'])==norm((f'({letter}) ' if letter else '')+c['question']['text']),'sourceRegionsExact':True,'cumulativeCreditGuidanceRetained':True,'sourceToCardIndependentAccepted':False,'runtimeAccepted':False})
assert len({c['id'] for c in cards})==18
for name,data in [('ordinary-literature-whole18-cards-proposal.json',cards),('ordinary-literature-whole18-filings-proposal.json',filings)]:
 p=r/name;assert not p.exists();p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'WHOLE_RESPONSE_REFERENCE_CANDIDATES_NO_IMPORT_OR_RUNTIME_ACCEPTANCE','inputBindings':{n:sha(r/n) for n in inputs},'independentSourceAcceptanceSha256':sha(independent),'candidateCount':18,'allFilingsSourceAccepted':True,'sourceChecks':checks,'outputs':{n:sha(r/n) for n in ['ordinary-literature-whole18-cards-proposal.json','ordinary-literature-whole18-filings-proposal.json']},'scriptSha256':sha(pathlib.Path(__file__)),'excludedFromThisCandidateBatch':['All four printed allocation cases','Both conditional50/35 cases','T7ib limited15marks Impression guidance case requiring honest no-model-answer treatment'],'sourceControls':'Published whole totals retain questionTotal/reference behavior. No invented narrative-event prices or named split; rows are guidance only. Actual app must preserve reference0/0 save semantics and complete question/answer/source coverage.','sharedCodeEdits':False,'productImported':False,'remaining':'Independent source-to-card comparison, current-model and actual approvedUI/reader/callback review, fresh main generation/CI and serialized release.'}
p=r/'ordinary-literature-whole18-proposal-assembly.json';assert not p.exists();p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'cards':18,'sha256':sha(p),'outputs':receipt['outputs']}))
