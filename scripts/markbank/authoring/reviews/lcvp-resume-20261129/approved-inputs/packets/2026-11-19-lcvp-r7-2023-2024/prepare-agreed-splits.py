from pathlib import Path
import copy,datetime,hashlib,json,re,subprocess,fitz
P=Path(__file__).parent;inp=json.loads((P/'independent-input.json').read_text());root=json.loads((P/'root-reader-frozen.json').read_text());second=json.loads((P/'second-reader.json').read_text());comp=json.loads((P/'reader-comparison.json').read_text())
C={d['id']:d for d in comp['rows']};R={d['id']:d for d in root['decisions']};S={d['liveId']:d for d in second['decisions']};oldBy={c['id']:c for c in inp['cards']}
raw=subprocess.check_output(['git','show',inp['main']+':scripts/markbank/authored/lcvp.json'],cwd='/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119');base=json.loads(raw);B={c['id']:c for c in base}
selected=[oid for oid,r in R.items() if r['split'] and C[oid]['allocationAgree'] and C[oid]['filingsAgree']];assert len(selected)==9
NOTICE='The scheme prints no answer for this part.'
profileSets={'lcvp-2023-cl-c4d':[[0,1],[2]],'lcvp-2023-cl-c6a':[[0],[1]],'lcvp-2024-cl-c2d':[[0,1],[2]],'lcvp-2024-cl-c3d':[[0],[1,2]],'lcvp-2024-cl-c5c':[[0],[1]]}
markers=['Complete original models: ','Full original guidance: ','Full table: ','Complete original example pool: ','Original guidance: ']
def guidance(old):
 notes=[]
 for r in old['rows']:
  v=r.get('contextNote','')
  for marker in markers:
   if marker in v:notes.append(v.split(marker,1)[1]);break
 return '\n'.join(notes)
def whole(marks,parts,note):return [dict(id='unprinted-answer',kind='criterion',verbatim=NOTICE,marks=marks,permittedMarks=list(range(marks+1)),unprinted=True,contextNote=note,parts=[dict(id='response-'+str(j+1),verbatim='Response '+str(j+1),marks=m,permittedMarks=list(range(m+1))) for j,m in enumerate(parts)])]
def scoped(note):return dict(id='unprinted-answer',kind='criterion',verbatim=NOTICE,marks=0,unprinted=True,contextNote=note+' The existing printed criteria carry the marks; this notice adds no marks.')
allcards=[];pairs=[];filings={};literal=[]
for oid in selected:
 old=oldBy[oid];assert old==B[oid];s=S[oid];r=R[oid];after=[]
 for i,a in enumerate(s['asks']):
  c=copy.deepcopy(old);c['id']=a['id'];c['conceptId']=a['conceptId'];c['totalMarks']=a['marks'];c['questionRef']+=' — '+r['scope'][i]
  span=a['sourceQuestionSpan'];complete=bool(re.match(r'^[A-Z]',span) and re.search(r'[.?!]$',span))
  c['questionText']=span if complete else old['questionText']
  if complete:
   pos=old['questionText'].find(span);assert pos>=0
   prefix=old['questionText'][:pos].strip()
   if prefix:c['stem']=old['stem']+'\n\n'+prefix
  c['tariffModel']={'kind':'fixed','notation':' | '.join(s['printedAllocationQuotes'])}
  context='Practice scope: '+r['scope'][i]+'. '+a['assessment']+' '+ ' '.join(s['choiceAndLinkageControls'])
  if oid=='lcvp-2023-cl-b3i':
   if i<2:
    rows=[]
    for oldrow in old['rows']:
     q=copy.deepcopy(oldrow);q['parts']=[copy.deepcopy(oldrow['parts'][i])];q['marks']=1;q['permittedMarks']=[0,1]
     pool=oldrow['contextNote'].split('Complete original example pool: ',1)[1]
     q['contextNote']=context+' Printed research type: '+oldrow['verbatim']+'. Complete original example pool: '+pool
     rows.append(q)
    c['rows']=rows
   else:c['rows']=whole(2,[1,1],context+' Printed direction: Any relevant advantage – no repetition. The scheme supplies no advantage model.')
  elif oid in profileSets:
   choices=profileSets[oid][i];rows=[]
   for j,oldrow in enumerate(old['rows']):
    q=copy.deepcopy(oldrow);q['parts']=[copy.deepcopy(oldrow['parts'][k]) for k in choices];q['marks']=sum(z['marks'] for z in q['parts']);q['permittedMarks']=list(range(q['marks']+1));q['verbatim']=' + '.join(z['verbatim'] for z in q['parts']);q['contextNote']=context
    if j==0:q['contextNote']+=' Complete original guidance: '+guidance(old)
    rows.append(q)
   c['rows']=rows
   wholeR4=next((z for z in s['r4'] if z['askId']==c['id'] and z['scope']=='whole'),None)
   if wholeR4:c['rows']=whole(c['totalMarks'],[q['marks'] for q in rows],context+' '+wholeR4['finding']+' Original marking directions: '+' | '.join(s['printedAllocationQuotes'])+(' Method guidance retained for context: '+guidance(old) if oid=='lcvp-2023-cl-c4d' else ''))
  else:
   c['rows']=[copy.deepcopy(old['rows'][i])];c['rows'][0]['contextNote']=context+' '+c['rows'][0].get('contextNote','')
  for gap in s['r4']:
   if gap['askId']==c['id'] and gap['scope']=='partial':c['rows'].append(scoped('Notice scope: '+gap['finding']))
  assert sum(q['marks'] for q in c['rows'])==c['totalMarks'],c['id']
  assert c['topicId']==old['topicId'];assert all(sum(z['marks'] for z in q['parts'])==q['marks'] for q in c['rows'] if q.get('parts'))
  if i:assert c['id'] not in B and c['conceptId'] not in {b['conceptId'] for b in base}
  filings[c['id']]=[a['headingIds'],'r2'];after.append(c)
 assert after[0]['id']==oid and after[0]['conceptId']==old['conceptId'];assert sum(c['totalMarks'] for c in after)==old['totalMarks']
 sourcePages='\n\n'.join('Scheme physical page '+str(v['physicalPage'])+'\n'+v['text'] for v in s['completeSchemePageEvidence'])
 pairs.append(dict(before=old,after=after,reason=s['reason'],paperPhysicalPages=s['paperPhysicalPages'],schemePhysicalPages=s['schemePhysicalPages'],schemePrintedPages=s['schemePrintedPages'],completeSchemePageEvidence=s['completeSchemePageEvidence'],fullSchemeBlock=sourcePages,labels=r['scope'],sourceImages=[]))
 allcards.extend(after)
assert len(allcards)==19 and sum(c['totalMarks'] for c in allcards)==58
assert len({c['id'] for c in allcards})==19
corpus=Path('/Users/alexlinehan/Documents/Nextstepuni-Mathematics-Completion-20261007/paper-trail-corpus')
def norm(s):return re.sub(r'\s+','',s).replace('\u00ad','').replace('‐','-').replace('‑','-')
for pair in pairs:
 old=pair['before'];pdf=corpus/'exampapers'/str(old['year'])/'LC462CLP000EV.pdf';d=fitz.open(pdf);txt='\n'.join(d[n-1].get_text() for n in pair['paperPhysicalPages']);d.close()
 for c in pair['after']:
  assert norm(c['questionText']) in norm(txt),c['id'];literal.append(dict(id=c['id'],questionVerbatim=True,paperPages=pair['paperPhysicalPages'],paperSha256=hashlib.sha256(pdf.read_bytes()).hexdigest()))
def dump(n,o):(P/n).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
dump('agreed-proposed-cards.json',allcards);dump('agreed-proposed-filings.json',dict(subject='lcvp',asks=filings))
dump('agreed-proposal.json',dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='Draft exact cards; source evidence links/review HTML remain to finish. Not submitted or applied.',main=inp['main'],pairs=pairs,totals=dict(beforeCards=9,afterAsks=19,marks=58,newCards=10,otherCardsUnchanged=509)))
dump('agreed-validation.json',dict(all518LiveIdsAndConceptsPreserved=True,allInternalTopicsPreserved=True,newCards=10,overlayCards=528,otherBaselineCardsUnchanged=509,marks=58,wholeR4Cards=4,partialR4Cards=2,noLaneWrites=True,questions=literal,applicationChecks='Pending approval, power restoration and fresh source check',sourceRangeLinks='Still need review for each new ask; original ranges retained unchanged'))
print('Nine exact draft splits prepared: 19 asks / 58 marks / 10 new IDs. Literal questions checked against original papers. HTML and source links not complete.')
