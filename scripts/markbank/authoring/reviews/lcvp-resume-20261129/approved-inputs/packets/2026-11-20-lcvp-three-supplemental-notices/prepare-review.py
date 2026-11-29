from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
import json,hashlib,copy,subprocess,shutil,re,html
P=Path(__file__).parent;R=P.parent;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();lane='/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119'
assert not (P/'approval-request.json').exists() and not (P/'alex-approval.json').exists()
main=subprocess.check_output(['git','rev-parse','origin/main'],cwd=lane,text=True).strip();base=json.loads(subprocess.check_output(['git','show',main+':scripts/markbank/authored/lcvp.json'],cwd=lane));byid={c['id']:c for c in base};old=R/'2026-11-19-lcvp-whole-question';oldcards={c['id']:c for c in json.loads((old/'proposed-cards.json').read_text())};pairs=[];filings={}
for cid in ['lcvp-2016-cl-c3d','lcvp-2018-cl-c6c','lcvp-2026-cl-b3iii']:
 b=byid[cid];d=R/f'2026-11-19-lcvp-{b["year"]}-full-source-census';second=json.loads((d/'census-second-reader.json').read_text());sr=next(x for x in second['rows'] if x['existingId']==cid);assert len(sr['asks'])==1 and sr['asks'][0]['marks']==b['totalMarks'];finding=next(x for x in json.loads((d/'agreed-r4.json').read_text()) if x['cardId']==cid);assert finding['scope']=='whole'
 if cid in oldcards:
  prior=oldcards[cid];a=copy.deepcopy(prior);assert a['tariffModel']['kind']=='questionTotal' and all(r.get('marks') is None for r in a['rows']);assert {k:v for k,v in a.items() if k not in ['rows','tariffModel']}=={k:v for k,v in b.items() if k not in ['rows','tariffModel']}
  a['rows'].append(dict(id='unprinted-answer',kind='criterion',verbatim='The scheme prints no answer for this part.',marks=None,unprinted=True,contextNote='The scheme prints assessment headings and marking directions but no completed response. The printed total and all marking directions above remain.'))
  assert a['rows'][:-1]==prior['rows'];reason='Keep the complete whole-question guidance already proposed in the earlier review, and add the fixed no-answer line after the five original guidance rows. The response is still assessed against its printed total.'
  sup=dict(folder=str(old),cardsSha256=sha(old/'proposed-cards.json'),requestSha256=sha(old/'approval-request.json'),cardId=cid,earlierProposedCard=prior,scope='Supersedes only this card in the pending eight-guidance review; the other six proposed changes are unchanged.')
  heads=next(x['topicIds'] for x in json.loads((d/'agreed-filings.json').read_text()) if x['cardId']==cid);filings[cid]=[heads,'r2']
 else:
  draft=json.loads((R/'2026-11-20-lcvp-action-plan-notice/draft.json').read_text());pair=draft['pairs'][0];assert pair['before']==b;a=pair['after'][0];reason=pair['reason']+' All existing one-mark controls are preserved.';sup=None;filings[cid]=[draft['filing']['headingIds'],'r3']
 assert a['id']==b['id'] and a['conceptId']==b['conceptId'] and a['topicId']==b['topicId'] and a['totalMarks']==b['totalMarks']
 for i,row in enumerate(a['rows']):
  if row.get('unprinted'):assert row['kind']=='criterion' and row['verbatim']=='The scheme prints no answer for this part.' and (len(a['rows'])==1 or i==len(a['rows'])-1 and all(not x.get('unprinted') and not x.get('ask') for x in a['rows'][:-1]))
 if a['tariffModel']['kind']=='questionTotal':assert all(r.get('marks') is None for r in a['rows'])
 images=[]
 for kind,pages in [('paper',sr['paperPhysicalPages']),('scheme',sr['schemePhysicalPages'])]:
  for i in sorted({(n-1)//4+1 for n in pages}):
   f=d/'second-reader-evidence'/f'{kind}-{i:02}.png';assert f.is_file();rel=f'evidence/{b["year"]}-{kind}-{i:02}.png';dest=P/rel;dest.parent.mkdir(exist_ok=True);shutil.copyfile(f,dest);images.append(rel)
 pairs.append(dict(before=b,after=[a],reason=reason,scope='whole',paperPhysicalPages=sr['paperPhysicalPages'],schemePhysicalPages=sr['schemePhysicalPages'],sourceImages=images,fullSchemeBlock='\n\n'.join(f'Scheme physical page {s["physicalPage"]}\n{s["text"]}' for s in sr['fullSchemePages']),independentReadings=finding,rootSha256=sha(d/'census-root-frozen.json'),secondSha256=sha(d/'census-second-reader.json'),supersedes=sup))
cards=[x['after'][0] for x in pairs];assert sum(c['totalMarks'] for c in cards)==19
for d in R.glob('*lcvp*'):
 if d==P or d==old:continue
 if (d/'alex-approval.json').exists() or (d/'approval-request.json').exists():
  for f in d.glob('*proposed*cards.json'):
   other=json.loads(f.read_text());assert not {c['id'] for c in cards}&{c['id'] for c in other},str(f)
def dump(n,j):(P/n).write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
dump('proposal.json',dict(preparedAt=datetime.now(timezone.utc).isoformat(),status='Unapplied; exact live-card approval required',main=main,pairs=pairs,totals=dict(beforeCards=3,afterAsks=3,beforeMarks=19,afterMarks=19,newCards=0)))
dump('proposed-cards.json',cards);dump('proposed-filings.json',dict(subject='lcvp',asks=filings));dump('validation.json',dict(questionsIdentitiesAndInternalTopicsPreserved=True,printedTotalsPreserved=True,priorGuidancePreserved=True,allThreeNoModelFindingsAgree=True,headingsSettled=True,questionTotalRowsHaveNoIndividualMarks=True,noLaneWrites=True,pending=['Exact second-reader proposal audit','Alex approval','Fresh SEC archive check','Generator and application checks','Coordinator section3 interpretation']))
src=(R/'2026-11-19-lcvp-fifteen-older-corrections/prepare-review.py').read_text();exec(src[src.index('labels='):src.index('sections=[]')],globals());sections=[]
for i,p in enumerate(pairs,1):
 imgs=''.join('<figure><a href="'+e(f)+'"><img loading="lazy" src="'+e(f)+'" alt="Original source pages"></a></figure>' for f in p['sourceImages']);prior='' if not p['supersedes'] else '<details><summary>Earlier proposed guidance</summary>'+render(p['supersedes']['earlierProposedCard'])+'</details>'
 sections.append('<section id="change-'+str(i)+'"><h2>'+e(p['before']['questionRef'])+'</h2><p>'+e(p['reason'])+'</p><div class="comparison"><div><h3>Live card</h3>'+render(p['before'])+'</div><div><h3>Proposed</h3>'+render(p['after'][0],p['before']['id'])+'</div></div>'+prior+'<details><summary>Original source evidence</summary><pre>'+e(p['fullSchemeBlock'])+'</pre>'+imgs+'</details></section>')
style=re.search(r'<style>(.*?)</style>',(R/'2026-11-19-lcvp-unlettered-asks/review.html').read_text(),re.S).group(1)
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Three supplemental Link Modules notices</title><style>'+style+'</style><main><p class="eyebrow">NextStepUni · 20 November 2026 · source review</p><h1>Three supplemental notices</h1><p><b>The same three questions and 19 marks, with the fixed missing-answer line.</b> The scheme prints assessment criteria for these responses but no completed model answer.</p><p>2016 C3(d) and 2018 C6(c) keep all the guidance in the earlier eight-card proposal and add the missing fixed line. This replaces only those two proposed cards; the other six remain unchanged. The 2026 action-plan card is a separate correction whose heading was already settled by an independent third reading.</p><div class="note"><b>Approval required by Alex’s live-card stop rule.</b> Nothing is applied. Questions, identities, internal topics, original guidance and printed totals are preserved. Fresh archive and application checks remain outstanding.</div>'+''.join(sections)+'<section><h2>Exact evidence</h2><p class="links"><a href="proposal.json">Complete before and after</a><a href="proposed-cards.json">Three proposed cards</a><a href="proposed-filings.json">Settled headings</a><a href="validation.json">Preservation checks</a></p></section></main></html>'
(P/'review.html').write_text(page)
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ['src','href'] and not v.startswith('#'):assert (P/v).is_file(),v
Links().feed(page);assert page.count('<article>')==8;print(json.dumps(dict(cards=3,marks=19,proposalSha256=sha(P/'proposal.json'),cardsSha256=sha(P/'proposed-cards.json'))))
