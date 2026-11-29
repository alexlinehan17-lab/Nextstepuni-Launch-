from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
import json,hashlib,copy,shutil,re,html
P=Path(__file__).parent;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert not (P/'approval-request.json').exists() and not (P/'alex-approval.json').exists()
pairs=[];filings={};sources=[]
for folder,cid in [('2026-11-19-lcvp-four-r4-notices','lcvp-2015-cl-c5d'),('2026-11-20-lcvp-thirteen-no-answer-notices','lcvp-2024-cl-c4dii')]:
 d=P.parent/folder;j=json.loads((d/'proposal.json').read_text());old=next(x for x in j['pairs'] if x['before']['id']==cid);before=old['before'];after=copy.deepcopy(before)
 scope='The scheme prints the headings and marking criteria but no completed career pathway.' if before['year']==2015 else 'The scheme prints career and application criteria but no completed personal evaluation.'
 after['rows'].append(dict(id='unprinted-answer',kind='criterion',verbatim='The scheme prints no answer for this part.',marks=0,unprinted=True,contextNote=scope+' All original scoring rows remain unchanged; this final notice adds no marks.'))
 assert after['rows'][:-1]==before['rows'];assert {k:v for k,v in after.items() if k!='rows'}=={k:v for k,v in before.items() if k!='rows'};assert sum(r['marks'] for r in after['rows'])==before['totalMarks']
 for i,r in enumerate(after['rows']):
  if r.get('unprinted'):assert r['kind']=='criterion' and i==len(after['rows'])-1 and all(not x.get('unprinted') and not x.get('ask') for x in after['rows'][:i])
 images=[]
 for f in old['sourceImages']:
  src=d/f;rel='evidence/'+str(before['year'])+'-'+src.name;dst=P/rel;dst.parent.mkdir(exist_ok=True);shutil.copyfile(src,dst);images.append(rel)
 filing=json.loads((d/'proposed-filings.json').read_text())['asks'][cid];filings[cid]=filing
 pairs.append(dict(before=before,after=[after],reason='The earlier proposal replaced two scoring rows with repeated no-answer lines. The card builder permits one final no-answer notice. This amendment preserves every original scoring row and adds that single notice, worth no extra marks.',scope='whole',paperPhysicalPages=old['paperPhysicalPages'],schemePhysicalPages=old['schemePhysicalPages'],sourceImages=images,fullSchemeBlock=old['fullSchemeBlock'],supersedes=dict(proposal=str(d/'proposal.json'),proposalSha256=sha(d/'proposal.json'),cardId=cid,earlierProposedCard=old['after'][0],scope='Only this card in the earlier packet; all other approved or pending proposals remain unchanged.')))
 sources.append(dict(folder=folder,proposalSha256=sha(d/'proposal.json')))
cards=[p['after'][0] for p in pairs];assert len(cards)==2 and sum(c['totalMarks'] for c in cards)==18
def dump(n,v):(P/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
dump('proposal.json',dict(preparedAt=datetime.now(timezone.utc).isoformat(),status='Unapplied amendment requiring Alex approval; original packets immutable',pairs=pairs,totals=dict(beforeCards=2,afterAsks=2,beforeMarks=18,afterMarks=18,newCards=0),supersedesOnlyListedCards=sources))
dump('proposed-cards.json',cards);dump('proposed-filings.json',dict(subject='lcvp',asks=filings));dump('validation.json',dict(allOriginalRowsByteIdentical=True,allQuestionsIdentitiesAndInternalTopicsUnchanged=True,allMarksAndScoreControlsPreserved=True,unprintedRowPredicatePasses=True,noLaneWrites=True,pending=['Alex amendment approval','Fresh archive check','Actual deck/application checks']))
src=(P.parent/'2026-11-19-lcvp-fifteen-older-corrections/prepare-review.py').read_text();exec(src[src.index('labels='):src.index('sections=[]')],globals());sections=[]
for i,p in enumerate(pairs,1):
 imgs=''.join('<figure><a href="'+e(f)+'"><img loading="lazy" src="'+e(f)+'" alt="Original source pages"></a></figure>' for f in p['sourceImages'])
 sections.append('<section id="change-'+str(i)+'"><h2>'+e(p['before']['questionRef'])+'</h2><p>'+e(p['reason'])+'</p><div class="comparison"><div><h3>Live card</h3>'+render(p['before'])+'</div><div><h3>Supported proposal</h3>'+render(p['after'][0],p['before']['id'])+'</div></div><details><summary>Earlier proposed form</summary>'+render(p['supersedes']['earlierProposedCard'])+'</details><details><summary>Original source evidence</summary><pre>'+e(p['fullSchemeBlock'])+'</pre>'+imgs+'</details></section>')
style=re.search(r'<style>(.*?)</style>',(P.parent/'2026-11-19-lcvp-unlettered-asks/review.html').read_text(),re.S).group(1)
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Two Link Modules notice amendments</title><style>'+style+'</style><main><p class="eyebrow">NextStepUni · 20 November 2026 · exact amendment</p><h1>Two notice amendments</h1><p><b>The same two cards and 18 marks, with every original scoring row preserved.</b> The earlier proposals used two no-answer rows on each card, which the card builder rejects. These amendments add one final fixed notice with no extra marks. Every original question, identity, heading, criterion and score control stays intact.</p><p>This replaces only 2015 C5(d) in the approved four-notice packet and 2024 C4(d)(ii) in the approved thirteen-notice packet. The other proposals in those packets remain unchanged. Neither earlier form has been applied.</p><div class="note"><b>Approval required by Alex’s live-card stop rule.</b> These are exact amendments to the earlier proposed forms. Source findings are unchanged. Fresh archive and application checks remain outstanding.</div>'+''.join(sections)+'<section><h2>Exact files</h2><p class="links"><a href="proposal.json">Before, earlier proposal and supported proposal</a><a href="proposed-cards.json">Two proposed cards</a><a href="proposed-filings.json">Unchanged headings</a><a href="validation.json">Preservation checks</a></p></section></main></html>'
(P/'review.html').write_text(page)
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ['src','href'] and not v.startswith('#'):assert (P/v).is_file(),v
Links().feed(page);assert page.count('<article>')==6
print(json.dumps(dict(cards=2,marks=18,proposalSha256=sha(P/'proposal.json'),cardsSha256=sha(P/'proposed-cards.json'))))
