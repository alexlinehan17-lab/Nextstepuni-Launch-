# -*- coding: utf-8 -*-
from pathlib import Path
import json,hashlib,copy,datetime,re,itertools
O=Path(__file__).resolve().parent
regions=json.loads((O/'regions.json').read_text());R={x['key']:x for x in regions}
assert all(x['actuallyInspected'] for x in regions)
first=json.loads((O/'author-boundaries-filings-frozen.json').read_text())['tasks'];repairs=json.loads((O/'additional-repair-boundaries-filings-frozen.json').read_text())['tasks'];F={x['id']:x for x in first+repairs};old={x['id']:x for x in json.loads((O/'existing-repair-candidates.json').read_text())}
def clean(s):return re.sub(r'\s+',' ',s).strip()
def exact(key):return R[key]['text'].strip()
def material(keys,label,title,document='paper'):
 rr=[R[k] for k in keys];assert len({x['kind'] for x in rr})==1
 role=rr[0]['kind'];level='Higher' if role.startswith('higher') else 'Ordinary'
 result=dict(kind='source-illustration' if role.endswith('images') else 'source-question',label=label,title=title,pages=list(dict.fromkeys(x['pdfPage'] for x in rr)),regions=[dict(p=x['pdfPage'],r=x['region']) for x in rr],sourceFileid=Path(rr[0]['sourcePath']).stem,attribution=f'SEC Leaving Certificate Classical Studies 2025 {level} Level'+(', Paper X' if role.endswith('images') else '')+' — © State Examinations Commission.',presentationNote='The original printed material required for this question.')
 if document=='scheme':result['documentKind']='scheme'
 return result

def base(id,concept,ref,questionKeys,guideKeys,figureKey=None,imageKey=None,stem=None):
 f=F[id];level='higher' if '-hl-' in id else 'ordinary'
 c=dict(id=id,subjectId='classical-studies',level=level,year=2025,section='A',topicId=f['topicId'],conceptId=old[id]['conceptId'] if id in old else concept,questionRef=ref,questionText=f['questionText'],tariffModel={'kind':'fixed'},totalMarks=f['totalMarks'],coversAsks=f.get('coversAsks',1),rows=[],sourceMaterial=material(questionKeys,'PRINTED QUESTION','The printed question and necessary context'),additionalSourceMaterials=[])
 if stem:c['stem']=stem
 if imageKey:
  c['additionalSourceMaterials'].append(material([imageKey],'ORIGINAL ILLUSTRATIONS','The original illustrations and their labels'))
  c['questionFigureKey']=figureKey;c['questionFigureIncludesPrompt']=False
 c['additionalSourceMaterials'].append(material(guideKeys,'ORIGINAL MARKING GUIDANCE','The original marking guidance for this question','scheme'))
 return c

def row(guidance,total,parts=None,allowed=None):
 result=dict(id='response',kind='criterion',verbatim=guidance,marks=total,permittedMarks=allowed if allowed is not None else list(range(total+1)))
 if parts:result['parts']=parts
 return result

def part(id,label,max,allowed=None):return dict(id=id,verbatim=label,marks=max,permittedMarks=allowed if allowed is not None else list(range(max+1)))

c=base('clas-2025-hl-q7','political-and-military-strategies-of-alexander-or-caesar','2025 HL Q7',['hl7-question'],['hl7-guidance','higher-zero'],'classical-studies-2025-hl-q7-maps-e-f','hl7-maps')
g=exact('hl7-guidance');g=re.sub(r'^7\.\s*','',g)
c['rows']=[row(g+'\n\n'+exact('higher-zero'),20,[part('seven-mark-response-1','strategy',7),part('seven-mark-response-2','strategy',7),part('six-mark-response','strategy',6)])]
cards=[c]
c=base('clas-2025-hl-q9c','women-specific-roles-greek-or-roman-funeral-practices','2025 HL Q9(c)',['hl9c-question'],['hl9c-guidance','higher-zero'])
c['rows']=[row(exact('hl9c-guidance')+'\n\n'+exact('higher-zero'),6,allowed=[0,2,4,6])];cards.append(c)
c=base('clas-2025-ol-q3c','ancient-and-modern-funerary-practices-two-similarities','2025 OL Q3(c)',['ol3c-question'],['ol3c-guidance','ordinary-zero'])
g='(c) 12 marks (9+3 banded, in any order), one valid point for each.\n\n9 marks: full\n4 marks: partial\n\n+\n\n3 marks: full\n1 mark: partial'
c['rows']=[row(g+'\n\n'+exact('ordinary-zero'),12,[part('nine-mark-point','9 marks',9,[0,4,9]),part('three-mark-point','3 marks',3,[0,1,3])],sorted({a+b for a in [0,4,9] for b in [0,1,3]}))];cards.append(c)
c=base('clas-2025-hl-q10b',None,'2025 HL Q10(b)',['hl10b-common','hl10b-question','hl10b-optional-drawing'],['hl10b-guidance','higher-zero'],'classical-studies-2025-hl-q10b-image-h','hl10b-image-h',old['clas-2025-hl-q10b']['stem'])
parts=[]
for i,maximum in enumerate([4,4,3,3],1):
 parts.extend([part(f'feature-{i}-name','name of feature',1),part(f'feature-{i}-description','description',maximum)])
c['rows']=[row(exact('hl10b-guidance')+'\n\n'+exact('higher-zero'),18,parts)];cards.append(c)
c=base('clas-2025-ol-q6',None,'2025 OL Q6',['ol6-question'],['ol6-guidance','ol6-indicative-material','ordinary-zero'],'classical-studies-2025-ol-q6-maps-i-j','ol6-maps','Image I shows the expansion of Alexander the Great’s empire.\nImage J shows the expansion of Roman territory by Julius Caesar.')
g='6. 30 marks: any two valid strategies, 20 + 10 banded (in any order)\n\n• based on level of knowledge about strategy; what, how, and/or why)\n\n20 mark band\n20 marks: full\n15 marks: partial\n5 marks: very basic/ basic\n\n+\n\n10 mark band\n10 marks, partial/full\n5 marks: very basic/ basic'
c['rows']=[row(g+'\n\n'+exact('ol6-indicative-material')+'\n\n'+exact('ordinary-zero'),30,[part('twenty-mark-strategy','20 mark band',20,[0,5,15,20]),part('ten-mark-strategy','10 mark band',10,[0,5,10])],sorted({a+b for a in [0,5,15,20] for b in [0,5,10]}))];cards.append(c)
for c in cards:
 assert sum(x['marks'] for x in c['rows'])==c['totalMarks']
 for row_ in c['rows']:
  if 'parts' in row_:
   assert sum(p['marks'] for p in row_['parts'])==row_['marks']
   assert all(p['permittedMarks'][0]==0 and p['permittedMarks'][-1]==p['marks'] for p in row_['parts'])
(O/'cards-source-proposal.json').write_text(json.dumps(cards,indent=2,ensure_ascii=False)+'\n')
checks=[]
for c in cards:
 keys={'clas-2025-hl-q7':['hl7-question'],'clas-2025-hl-q9c':['hl9c-question'],'clas-2025-ol-q3c':['ol3c-question'],'clas-2025-hl-q10b':['hl10b-common','hl10b-question'],'clas-2025-ol-q6':['ol6-question']}[c['id']]
 actual=' '.join(R[k]['text'] for k in keys);combined=(c.get('stem','')+' '+c['questionText']).strip()
 assert clean(actual)==clean(combined),(c['id'],clean(actual),clean(combined))
 checks.append({'id':c['id'],'exactWordsPunctuationIgnoringWhitespace':True,'regionKeys':keys})
(O/'exact-question-checks.json').write_text(json.dumps(checks,indent=2)+'\n')
figures=[]
for c,key in [(cards[0],'hl7-maps'),(cards[3],'hl10b-image-h'),(cards[4],'ol6-maps')]:
 r=R[key];figures.append({'cardId':c['id'],'key':c['questionFigureKey'],'sourceRegionKey':key,'sourceImagePath':r['imagePath'],'sha256':r['imageSha256'],'preservesOriginalImageLabelsLegends':True,'runtimeAssetImported':False})
(O/'figure-inputs.json').write_text(json.dumps(figures,indent=2)+'\n')
gates={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceOnly':True,'runtimeImported':False,'cards':[{'id':'clas-2025-hl-q7','gate':'Shared aggregate14 cap when political OR military absent, even though7+7+6 permits20. One strategy may satisfy both; unpriced source-bound confirmations, reassessment on change, no full-mark bypass. Parts retain all source range integers; assessment order cannot force written answer order.'},{'id':'clas-2025-hl-q9c','gate':'Shared conditional permitted0/2/3 when Greek/Roman roles confused, normal0/2/4/6; source cap alone is not unrestricted0..6. Fixed6 denominator; condition changes invalidate/reassess, never silently clamp prior awards.'},{'id':'clas-2025-ol-q3c','gate':'Existing generic criterion parts, not special publishedAllocations:true (which requires three full-integer parts). Source9+3 anyorder, no source band widening. Need approved review that allocation may be applied to either original response.'},{'id':'clas-2025-hl-q10b','gate':'Eight source name/description components require four unambiguous response pairs, weighted5/5/4/4 in any order. IDs feature-1..4 are assessment allocation positions, NOT paper slot constraints. Independent source/component review and current shared UI must establish readable pairing before import; do not invent facts or silently tie higher weights to first written responses.'},{'id':'clas-2025-ol-q6','gate':'Existing generic criterion parts, not special publishedAllocations:true. Keep both full indicative paragraphs as unpriced guidance and20+10 source bands. Need approved review of anyorder/choice/fullmaps; do not import Higher aggregate condition.'}]}
(O/'runtime-gates.json').write_text(json.dumps(gates,indent=2)+'\n')
print(json.dumps({'cards':len(cards),'questionChecks':len(checks),'sha256':hashlib.sha256((O/'cards-source-proposal.json').read_bytes()).hexdigest()}))
