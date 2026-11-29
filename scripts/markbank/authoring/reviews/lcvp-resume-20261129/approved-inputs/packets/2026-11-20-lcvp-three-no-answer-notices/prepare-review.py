from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
import json,hashlib,shutil,re,html,subprocess
P=Path(__file__).parent;staged=P.parent/'2026-11-19-lcvp-2019-2020-new-notices';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
pairs=[];filings={};main='17894f2314fbaa963b8a4260b283d188639a9553'
base=json.loads(subprocess.check_output(['git','show',main+':scripts/markbank/authored/lcvp.json'],cwd='/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119'));byid={c['id']:c for c in base}
for file in ['2019-staged-candidates.json','2021-staged-candidate.json']:
 for pair in json.loads((staged/file).read_text())['pairs']:
  b=pair['before'];a=pair['after'];id=b['id'];year=b['year'];d=Path(pair['sourceCensus']);assert b==byid[id]
  assert {k:v for k,v in a.items() if k!='rows'}=={k:v for k,v in b.items() if k!='rows'}
  assert sum(r['marks'] for r in a['rows'])==b['totalMarks'];assert pair['rootSha256']==sha(d/'census-root-frozen.json');assert pair['secondSha256']==sha(d/'census-second-reader.json')
  sr=next(r for r in json.loads((d/'census-second-reader.json').read_text())['rows'] if r['existingId']==id);assert len(sr['asks'])==1
  heads=next(v for v in json.loads((d/'agreed-filings.json').read_text()) if v['cardId']==id);assert heads['topicIds']==pair['headingIds'];filings[id]=[pair['headingIds'],'r2']
  images=[];contacts=Path(f'/Users/alexlinehan/Documents/Nextstepuni-Maths-Launch-Integration-20261030/tmp/pdfs/lcvp-review/{year}-main')
  for kind,pages in [('paper',sr['paperPhysicalPages']),('scheme',sr['schemePhysicalPages'])]:
   for i in sorted({(n-1)//4+1 for n in pages}):
    src=contacts/f'{kind}-{i:02}.png';rel=f'evidence/{year}-{kind}-{i:02}.png';dst=P/rel;dst.parent.mkdir(exist_ok=True);shutil.copyfile(src,dst);images.append(rel)
  partial=pair['agreedR4']['scope']=='partial'
  if partial:assert a['rows'][:-1]==b['rows'];reason=a['rows'][-1]['contextNote']
  else:
   reason='The scheme gives nine marks for the proposal under three headings, but prints only the four heading names. The fixed no-answer line is added while every heading, criterion, score step and the same nine marks remain.'
   for old,new in zip(b['rows'],a['rows']):
    assert new['marks']==old['marks'] and new.get('parts')==old.get('parts') and new.get('permittedMarks')==old.get('permittedMarks')
    assert old['contextNote'] in new['contextNote'] and old['verbatim'] in new['contextNote']
  pairs.append(dict(before=b,after=[a],reason=reason,scope=pair['agreedR4']['scope'],paperPhysicalPages=sr['paperPhysicalPages'],schemePhysicalPages=sr['schemePhysicalPages'],sourceImages=images,fullSchemeBlock='\n\n'.join(f"Scheme physical page {s['physicalPage']}\n{s['text']}" for s in sr['fullSchemePages']),independentReadings=pair['agreedR4'],rootSha256=pair['rootSha256'],secondSha256=pair['secondSha256']))
cards=[p['after'][0] for p in pairs];assert len(cards)==3 and sum(c['totalMarks'] for c in cards)==26;ids={c['id'] for c in cards}
for folder in ['lcvp-live-linked-parts','lcvp-ten-agreed-corrections','lcvp-r7-2023-2024','lcvp-eight-source-corrections','lcvp-fifteen-older-corrections','lcvp-four-r4-notices','lcvp-whole-question','lcvp-2016-linked-split','lcvp-five-partial-notices']:
 for f in (P.parent/('2026-11-19-'+folder)).glob('*proposed*cards.json'):assert not ids & {c['id'] for c in json.loads(f.read_text())},f
def dump(name,x):(P/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
assert not (P/'approval-request.json').exists() and not (P/'alex-approval.json').exists()
dump('proposal.json',dict(preparedAt=datetime.now(timezone.utc).isoformat(),status='Unapplied; Alex live-card approval required',main=main,pairs=pairs,totals=dict(beforeCards=3,afterAsks=3,beforeMarks=26,afterMarks=26,newCards=0,unchangedOtherCards=515)))
dump('proposed-cards.json',cards);dump('proposed-filings.json',dict(subject='lcvp',asks=filings));dump('validation.json',dict(allQuestionsIdentitiesAndInternalTopicsUnchanged=True,allPrintedModelsAndScoreStepsPreserved=True,partialNoticeCardsKeepEveryOriginalRow=True,allThreeFindingsAndHeadingsAgreed=True,noOverlapWithEarlierRequests=True,noLaneWrites=True,pending=['Alex approval','Fresh archive check when SEC access returns','Current-main comparison','Application checks']))
src=(P.parent/'2026-11-19-lcvp-fifteen-older-corrections/prepare-review.py').read_text();exec(src[src.index('labels='):src.index('sections=[]')],globals());sections=[]
for i,p in enumerate(pairs,1):
 imgs=''.join('<figure><a href="'+e(f)+'"><img loading="lazy" src="'+e(f)+'" alt="Original source pages"></a></figure>' for f in p['sourceImages'])
 sections.append('<section id="change-'+str(i)+'"><h2>'+e(p['before']['questionRef'])+'</h2><p>'+e(p['reason'])+'</p><div class="comparison"><div><h3>Live card</h3>'+render(p['before'])+'</div><div><h3>Proposed</h3>'+render(p['after'][0],p['before']['id'])+'</div></div><details><summary>Original source evidence</summary><pre>'+e(p['fullSchemeBlock'])+'</pre>'+imgs+'</details></section>')
style=re.search(r'<style>(.*?)</style>',(P.parent/'2026-11-19-lcvp-unlettered-asks/review.html').read_text(),re.S).group(1);assert 'border-left' not in style
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Three Link Modules no-answer notices</title><style>'+style+'</style><main><p class="eyebrow">NextStepUni · 20 November 2026 · source review</p><h1>Three missing-answer notices</h1><p><b>Three existing cards keep their questions, identities, internal topics and the same 26 marks.</b> One proposal gains the fixed no-answer line while retaining the printed headings and criteria. Two cards keep every existing answer row and gain a final notice for specific missing explanations, adding no marks. No card is split.</p><p>Both independent full-paper readers agree on these three findings and headings. They are separate from every earlier approval request.</p><div class="note"><b>Approval required by Alex’s live-card stop rule.</b> Nothing is applied. Fresh archive checking remains outstanding during the SEC block. Current-main comparison and application checks will follow. This is a content review, not an application screenshot.</div>'+''.join(sections)+'<section><h2>Exact evidence</h2><p>Two 2019 cards and one 2021 card. All 515 other baseline cards remain unchanged.</p><p class="links"><a href="proposal.json">Complete before and after</a><a href="proposed-cards.json">Three proposed cards</a><a href="proposed-filings.json">Agreed headings</a><a href="validation.json">Preservation checks</a></p></section></main></html>'
(P/'review.html').write_text(page)
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ['src','href'] and not v.startswith('#'):assert (P/v).is_file(),v
Links().feed(page);assert page.count('<article>')==6
print(json.dumps(dict(cards=3,marks=26,proposalSha256=sha(P/'proposal.json'),cardsSha256=sha(P/'proposed-cards.json'),sourceLinksChecked=True,noApplicationClaim=True)))
