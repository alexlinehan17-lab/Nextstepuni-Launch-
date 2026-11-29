from pathlib import Path
from datetime import datetime, timezone
from html.parser import HTMLParser
import json, copy, hashlib, shutil, re, html
P=Path(__file__).parent
fixed='The scheme prints no answer for this part.'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
targets={
 'lcvp-2015-cl-b3ii':'Notice scope: the first printed model requires a valid expansion of the economic-downturn answer, but that expansion is not printed. Keep all six printed models and the original eight marks. This notice adds no marks.',
 'lcvp-2017-cl-c1d':'Notice scope: model 5 names a review of skills improved or learned but prints no developed evaluation. Keep that model, all other printed guidance and the original nine marks. This notice adds no marks.',
 'lcvp-2017-cl-c5d':'Notice scope: model 2 prints “Relevent work experience” without the requested detailed description. Keep that exact source wording, every other model and the original nine marks. This notice adds no marks.',
 'lcvp-2018-cl-c3b':'Notice scope: the first four strengths are named as Location, Historical points of interest, Amenities and Infrastructure, without the required relevant statements. Keep all printed SWOT models, all four headings and the original eight marks. This notice adds no marks.',
 'lcvp-2018-cl-c6d':'Notice scope: models 1–6 name skills, knowledge or awareness without outlining their use in future employment. Keep all seven printed models, including model 7’s explicit future-use statement, and the original eight marks. This notice adds no marks.',
}
pairs=[];filings={};main=None
for id,note in targets.items():
 year=int(id.split('-')[1]);d=P.parent/f'2026-11-19-lcvp-{year}-full-source-census'
 inp=d/('second-reader-baseline-input.json' if year==2018 else 'independent-input.json')
 b=next(c for c in json.loads(inp.read_text())['cards'] if c['id']==id)
 second=json.loads((d/'census-second-reader.json').read_text());row=next(r for r in second['rows'] if r['existingId']==id)
 assert len(row['asks'])==1 and len(row['r4'])==1 and row['r4'][0]['scope']=='partial'
 agreed={r['cardId']:r['topicIds'] for r in json.loads((d/'agreed-filings.json').read_text())};assert id in agreed
 # The exact partial scopes were compared manually; the immutable readings are included below.
 root=json.loads((d/'census-root-frozen.json').read_text());normalize=lambda s:re.sub('[^a-z0-9]','',s.lower())
 rr=[r for r in root['rows'] if normalize(r['ref'].split('.')[0])==normalize(row['printedLeaf'])]
 assert len(rr)==1 and rr[0]['r4'].startswith('partial:')
 a=copy.deepcopy(b);a['rows'].append(dict(id='unprinted-answer',kind='criterion',verbatim=fixed,marks=0,unprinted=True,contextNote=note))
 assert a['rows'][:-1]==b['rows']
 assert {k:v for k,v in a.items() if k!='rows'}=={k:v for k,v in b.items() if k!='rows'}
 assert sum(r['marks'] for r in a['rows'])==b['totalMarks']
 filings[id]=[agreed[id],'r2'];images=[]
 contacts=P.parent/'2026-11-19-lcvp-r7-2015-2016/original-2015-contacts' if year==2015 else Path(f'/Users/alexlinehan/Documents/Nextstepuni-Maths-Launch-Integration-20261030/tmp/pdfs/lcvp-review/{year}-main')
 for kind,pages in [('paper',row['paperPhysicalPages']),('scheme',row['schemePhysicalPages'])]:
  for i in sorted({(n-1)//4+1 for n in pages}):
   src=contacts/f'{kind}-{i:02}.png';rel=f'evidence/{year}-{kind}-{i:02}.png';dst=P/rel;dst.parent.mkdir(exist_ok=True);shutil.copyfile(src,dst);images.append(rel)
 pairs.append(dict(before=b,after=[a],reason=note,paperPhysicalPages=row['paperPhysicalPages'],schemePhysicalPages=row['schemePhysicalPages'],schemePrintedPages=row['schemePrintedPages'],sourceImages=images,fullSchemeBlock='\n\n'.join(f"Scheme physical page {s['physicalPage']}\n{s['text']}" for s in row['fullSchemePages']),independentReadings={'root':str(d/'census-root-frozen.json'),'rootSha256':sha(d/'census-root-frozen.json'),'rootFinding':rr[0]['r4'],'second':str(d/'census-second-reader.json'),'secondSha256':sha(d/'census-second-reader.json'),'secondFinding':row['r4'][0]['finding']}))
cards=[p['after'][0] for p in pairs];assert len(cards)==5 and sum(c['totalMarks'] for c in cards)==42
ids=set(targets)
for folder in ['lcvp-live-linked-parts','lcvp-ten-agreed-corrections','lcvp-r7-2023-2024','lcvp-eight-source-corrections','lcvp-fifteen-older-corrections','lcvp-four-r4-notices','lcvp-whole-question','lcvp-2016-linked-split']:
 q=P.parent/('2026-11-19-'+folder)
 for f in q.glob('*proposed*cards.json'):
  assert not ids & {c['id'] for c in json.loads(f.read_text())},f
def dump(name,x):(P/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
proposal=dict(preparedAt=datetime.now(timezone.utc).isoformat(),status='Unapplied; Alex live-card approval required',main='17894f2314fbaa963b8a4260b283d188639a9553',pairs=pairs,totals=dict(beforeCards=5,afterAsks=5,beforeMarks=42,afterMarks=42,newCards=0,unchangedOtherCards=513))
dump('proposal.json',proposal);dump('proposed-cards.json',cards);dump('proposed-filings.json',{'subject':'lcvp','asks':filings})
dump('validation.json',dict(allQuestionsIdentitiesAndInternalTopicsUnchanged=True,allExistingRowsByteEquivalent=True,originalMarksAndScoreStepsPreserved=True,allFiveFindingsAndHeadingsAgreed=True,noOverlapWithEarlierRequests=True,noLaneWrites=True,pending=['Alex approval','Fresh archive check when SEC access returns','Current-main comparison','Application checks']))
src=(P.parent/'2026-11-19-lcvp-fifteen-older-corrections/prepare-review.py').read_text();exec(src[src.index('labels='):src.index('sections=[]')],globals())
sections=[]
for i,p in enumerate(pairs,1):
 imgs=''.join('<figure><a href="'+e(f)+'"><img loading="lazy" src="'+e(f)+'" alt="Original source pages"></a></figure>' for f in p['sourceImages'])
 sections.append('<section id="change-'+str(i)+'"><h2>'+e(p['before']['questionRef'])+'</h2><p>'+e(p['reason'])+'</p><div class="comparison"><div><h3>Live card</h3>'+render(p['before'])+'</div><div><h3>Proposed</h3>'+render(p['after'][0],p['before']['id'])+'</div></div><details><summary>Original source evidence</summary><pre>'+e(p['fullSchemeBlock'])+'</pre>'+imgs+'</details></section>')
style=re.search(r'<style>(.*?)</style>',(P.parent/'2026-11-19-lcvp-unlettered-asks/review.html').read_text(),re.S).group(1)
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Five Link Modules partial notices</title><style>'+style+'</style><main><p class="eyebrow">NextStepUni · 19 November 2026 · source review</p><h1>Five partial missing-answer notices</h1><p><b>Five existing cards keep every printed answer, question, identity, internal topic and the same 42 marks.</b> Each gains one final notice for a specific missing explanation. That notice adds no marks. No card is split.</p><p>Both independent full-paper readers agree on these five findings and headings. These cards are separate from every earlier approval request.</p><div class="note"><b>Approval required by Alex’s live-card stop rule.</b> Nothing is applied. Fresh archive checking remains outstanding during the SEC block. Current-main comparison and application checks will follow. This is a content review, not an application screenshot.</div>'+''.join(sections)+'<section><h2>Exact evidence</h2><p>One 2015 card, two 2017 cards and two 2018 cards. All 513 other baseline cards remain unchanged.</p><p class="links"><a href="proposal.json">Complete before and after</a><a href="proposed-cards.json">Five proposed cards</a><a href="proposed-filings.json">Agreed headings</a><a href="validation.json">Preservation checks</a></p></section></main></html>'
(P/'review.html').write_text(page)
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ['src','href'] and not v.startswith('#'):assert (P/v).is_file(),v
Links().feed(page);assert page.count('<article>')==10
print(json.dumps({'cards':5,'marks':42,'proposalSha256':sha(P/'proposal.json'),'cardsSha256':sha(P/'proposed-cards.json'),'sourceLinksChecked':True,'noApplicationClaim':True}))
