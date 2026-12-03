# -*- coding: utf-8 -*-
from pathlib import Path
import json,hashlib,copy,re,datetime,ast
O=Path(__file__).resolve().parent
R={x['key']:x for x in json.loads((O/'regions.json').read_text())};assert all(x['actuallyInspected'] for x in R.values())
F=json.loads((O/'author-boundaries-filings-frozen.json').read_text());filings={x['id']:x for x in json.loads((O/'author-filings.json').read_text())['cards']}
def normalized(s):return re.sub(r'\s+',' ',s).strip()
def exact(key):return re.sub(r'^o ', '• ',R[key]['text'].strip(),flags=re.M)
CONDITIONS=exact('allocation-conditions')
DEVELOPMENT=exact('development')+'\n\nZero — Zero marks awarded.'
QUALITY=exact('quality')+'\n\nZero — Zero marks awarded.'
# The four-unit example is a table: retain the reviewed source words in row order.
EXAMPLE='Example of essay structure with four Units of Development\n\nPoint/ Paragraph 1: Makes point, includes evidence and makes development.'
for n in range(2,5):EXAMPLE+=f'\n\nPoint/ Paragraph {n}: Expands on previous point by including new evidence and new/ further development.\nOR\nMakes new point, includes evidence and makes development.'
COMBINED='Guidance for the combined total: 80 marks across development and quality.\n\n'+re.sub(r'^Marks\s+Grade\s+','',exact('combined-descriptors'))
assert 'points are structured and supported' in normalized(QUALITY)
assert 'many details are irrelevant' in normalized(COMBINED)
assert 'and at most a basic level' in normalized(COMBINED)
assert 'evidence to support of their points' in normalized(COMBINED)
def material(keys,scheme=False):
 rr=[R[k] for k in keys];result=dict(kind='source-question',label='ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION',title='The original marking guidance for this question' if scheme else 'The printed question and necessary context',pages=list(dict.fromkeys(x['pdfPage'] for x in rr)),regions=[dict(p=x['pdfPage'],r=x['region']) for x in rr],sourceFileid='LC008ALP000EV',attribution='SEC Leaving Certificate Classical Studies 2026 Higher Level — © State Examinations Commission.',presentationNote='The original printed material required for this question.')
 if scheme:result['documentKind']='scheme'
 return result
cards=[];checks=[]
for task in F['tasks']:
 number=task['id'].removeprefix('clas-2026-hl-q');f=filings[task['id']];rows=[dict(id=f'p{n}',kind='criterion',verbatim=f'P{n}',marks=15,permittedMarks=[0,*range(3,16)],contextNote=CONDITIONS+'\n\n'+DEVELOPMENT+'\n\n'+EXAMPLE if n==1 else DEVELOPMENT) for n in range(1,5)]
 rows.append(dict(id='quality',kind='criterion',verbatim='Overall quality of the answer',marks=20,permittedMarks=list(range(21)),contextNote=QUALITY+'\n\n'+COMBINED))
 keys=['q11b-quotation','q11b-question'] if number=='11b' else ['optional-allocation',f'q{number}-question']
 c=dict(id=task['id'],subjectId='classical-studies',level='higher',year=2026,section='B',topicId=f['topicId'],conceptId=f'complete-extended-response-{number}',questionRef=f'2026 HL Q{number}',questionText=task['questionText'],tariffModel={'kind':'fixed'},totalMarks=80,coversAsks=task['coversAsks'],rows=rows,sourceMaterial=material(keys),additionalSourceMaterials=[material(['allocation-conditions','development','quality','unit-example','combined-descriptors','zero-annotation'],True)])
 if task.get('stem'):c['stem']=task['stem']
 if f['additionalTopicIds']:c['additionalTopicIds']=f['additionalTopicIds']
 source=' '.join(R[k]['text'] for k in (keys if number=='11b' else [f'q{number}-question']));source=re.sub(r'\(80\s+marks\)','',source)
 authored=(c.get('stem','')+' '+c['questionText']).strip();assert normalized(source)==normalized(authored),(task['id'],normalized(source),normalized(authored))
 checks.append({'id':task['id'],'exactWordsPunctuationIgnoringWhitespace':True,'excludedOnlySeparatePublished80MarkLabel':number=='11b'})
 cards.append(c)
p=O/'cards-source-proposal.json';p.write_text(json.dumps(cards,indent=2,ensure_ascii=False)+'\n');(O/'exact-question-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
gates={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'SOURCE_PROPOSAL_ONLY_NOT_RUNTIME_READY','proposalSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'conditionalIds':['clas-2026-hl-q15'],'runtimeGate':'Shared owner must supply supported maximum THREE positive units and quality10 for incomplete Q15. Fixed80 denominator; invalidation/reassessment on own part-confirmation changes, no full-mark bypass. Do not copy2025 quality12.','boundaryGate':'Q11b full three-choice80 task is proposed, canonical0-3+0-4 under actual World of Heroes heading. Independent boundary reconciliation pending because optioniii is Aeneid-only whilei/ii permitand/or. No combination expansion.','sourceDifferences':'Own2026 guidance retains structured (not well-structured) Good Quality, many details are irrelevant and at most a basic level inH5, and actual support of typo inH6–8.','allCardsNeed':'Independent exact source/25category review, canonical preservation, approved four modes, latest-main CI and serialized production proof.','runtimeImported':False};(O/'runtime-gates.json').write_text(json.dumps(gates,indent=2)+'\n');print(json.dumps({'cards':len(cards),'questionChecks':len(checks),'sha256':gates['proposalSha256']}))
