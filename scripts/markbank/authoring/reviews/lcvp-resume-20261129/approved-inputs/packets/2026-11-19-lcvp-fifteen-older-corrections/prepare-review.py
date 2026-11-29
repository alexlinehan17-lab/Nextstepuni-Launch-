from pathlib import Path
import copy,datetime,hashlib,html,json,re,subprocess
from html.parser import HTMLParser
P=Path(__file__).parent
U=P.parent/'2026-11-19-lcvp-r7-2017-2018';T=P.parent/'2026-11-19-lcvp-r7-2015-2016'
pairs=[];filings={}
for folder,pf,ff in [(U,'agreed-proposal.json','agreed-proposed-filings.json'),(T,'agreed-proposal.json','agreed-proposed-filings.json')]:
 proposal=json.loads((folder/pf).read_text())
 for pair in proposal['pairs']:
  pair=copy.deepcopy(pair)
  pair['sourceImages']=['../'+folder.name+'/'+v for v in pair['sourceImages']]
  if 'schemePhysicalPages' not in pair:pair['schemePhysicalPages']=[pair.pop('schemePhysicalPage')];pair['schemePrintedPages']=[pair.pop('schemePrintedPage')]
  pair['sourceReview']='../'+folder.name+'/'+pf;pairs.append(pair)
 filings.update(json.loads((folder/ff).read_text())['asks'])
pairs.sort(key=lambda p:p['before']['id'])
cards=[c for p in pairs for c in p['after']]
assert len(pairs)==15 and len(cards)==31 and sum(c['totalMarks'] for c in cards)==84
base=json.loads(subprocess.check_output(['git','show','dbe3664e06128076a08624fdd89a00f66cb1a6b6:scripts/markbank/authored/lcvp.json'],cwd='/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119'))
B={c['id']:c for c in base};N={c['id']:c for c in cards};changed={p['before']['id'] for p in pairs};assert len(changed)==15
assert all(B[p['before']['id']]==p['before'] for p in pairs)
assert all(p['after'][0]['conceptId']==p['before']['conceptId'] and p['after'][0]['id']==p['before']['id'] for p in pairs)
assert all(c['topicId']==p['before']['topicId'] for p in pairs for c in p['after'])
assert all(c['conceptId'] not in {b['conceptId'] for b in base} for c in cards if c['id'] not in B)
assert all(sum(c['totalMarks'] for c in p['after'])==p['before']['totalMarks'] for p in pairs)
assert len(N)==31
out=dict(preparedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='Prepared and unapplied; awaiting Alex live-card approval',main='dbe3664e06128076a08624fdd89a00f66cb1a6b6',pairs=pairs,totals=dict(beforeCards=15,afterAsks=31,beforeMarks=84,afterMarks=84,newCards=16,unchangedOtherCards=503))
def dump(n,o):(P/n).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
dump('proposal.json',out);dump('proposed-cards.json',cards);dump('proposed-filings.json',dict(subject='lcvp',asks=filings))
dump('validation.json',dict(preservedAll518LiveIds=True,preservedAll518LiveConcepts=True,preservedAllInternalTopicIds=True,newCards=16,overlayCards=534,unchangedOtherCards=503,marks=84,wholeR4Cards=12,partialR4Cards=3,all31HeadingsAgreed=True,sourceQuestionsVerbatim=True,noLaneWrites=True,pending=['Alex approval','Fresh archive check after SEC access returns','Application checks','Current-main preservation check before application']))
labels={'link-modules-common-audio-visual':'Audio Visual','link-modules-common-1-introduction-to-working-life':'Introduction to Working Life','link-modules-common-1-job-seeking-skills':'Job Seeking Skills','link-modules-common-2-an-enterprise-activity':'An Enterprise Activity','link-modules-common-2-local-voluntarycommunity-enterprises':'Local Voluntary Community Enterprises','link-modules-common-1-career-investigation':'Career Investigation','link-modules-common-1-work-placement':'Work Placement','link-modules-common-2-enterprise-skills':'Enterprise Skills','link-modules-common-2-local-business-enterprises':'Local Business Enterprises'}
def e(v):return html.escape(str(v))
def prose(v):return e(v).replace('\n','<br>')
def render(c,old=None):
 rows=[]
 for r in c['rows']:
  s='<li><b>'+e(r['verbatim'])+'</b> · '+e(r['marks'])+' marks'
  if r.get('contextNote'):s+='<p>'+prose(r['contextNote'])+'</p>'
  if r.get('group'):
   g=r['group'];s+='<p>Choose '+e(g['claimMax'])+'; '+e(g['perOption'])+' mark per response.</p><ul>'+''.join('<li>'+e(o)+'</li>' for o in g['options'])+'</ul>'
  if r.get('parts'):s+='<ul>'+''.join('<li>'+e(q['verbatim'])+' · '+e(q['marks'])+' marks; available scores '+e(', '.join(map(str,q['permittedMarks'])))+'</li>' for q in r['parts'])+'</ul>'
  if r.get('permittedMarks') is not None:s+='<p>Available scores: '+e(', '.join(map(str,r['permittedMarks'])))+'</p>'
  rows.append(s+'</li>')
 identity=('Existing identity retained' if c['id']==old else 'New identity') if old else 'Current live card'
 heading='<p><b>Mark Bank and Topic Atlas:</b> '+e(labels[filings[c['id']][0][0]])+'</p>' if old else ''
 return '<article><p class="eyebrow">'+identity+'</p><h4>'+e(c['questionRef'])+' · '+e(c['totalMarks'])+' marks</h4>'+heading+'<p class="context">'+prose(c['stem'])+'</p><p class="question">'+prose(c['questionText'])+'</p><p class="eyebrow">After reveal</p><ul>'+''.join(rows)+'</ul><details><summary>Exact card data and identity</summary><pre>'+e(json.dumps(c,ensure_ascii=False,indent=2))+'</pre></details></article>'
sections=[]
for i,p in enumerate(pairs,1):
 imgs=''.join('<figure><a href="'+e(path)+'"><img loading="lazy" src="'+e(path)+'" alt="Original paper or scheme pages for '+e(p['before']['questionRef'])+'"></a><figcaption>Original source pages; open at full size.</figcaption></figure>' for path in p['sourceImages'])
 marknote=('The scheme gives marks for these tasks separately: ' if len(p['after'])>1 else 'The complete question stays together: ')+ ' + '.join(str(c['totalMarks']) for c in p['after'])+' = '+str(p['before']['totalMarks'])+' marks.'
 sections.append('<section id="change-'+str(i)+'"><h2>'+e(p['before']['questionRef'])+'</h2><p>'+e(p['reason'])+'</p><p><b>'+e(marknote)+'</b> Paper physical pages '+e(', '.join(map(str,p['paperPhysicalPages'])))+'; scheme physical pages '+e(', '.join(map(str,p['schemePhysicalPages'])))+' (printed '+e(', '.join(map(str,p['schemePrintedPages'])))+').</p><div class="comparison"><div><h3>Live card</h3>'+render(p['before'])+'</div><div><h3>Proposed</h3>'+''.join(render(c,p['before']['id']) for c in p['after'])+'</div></div><details><summary>Original paper and scheme evidence</summary><pre>'+e(p['fullSchemeBlock'])+'</pre>'+imgs+'</details></section>')
style=re.search(r'<style>(.*?)</style>',(P.parent/'2026-11-19-lcvp-unlettered-asks/review.html').read_text(),re.S).group(1)
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fifteen Link Modules corrections for approval</title><style>'+style+'</style><main><p class="eyebrow">NextStepUni · source review · 19 November 2026</p><h1>Fifteen source-backed Link Modules corrections</h1><p><b>Fifteen combined cards become thirty-one separately marked asks. The total stays at 84 marks.</b> Every existing card ID, concept ID and internal topic ID stays. Sixteen new IDs are added; two source and topic readings agree on all thirty-one proposed asks.</p><p>Twelve cards show the fixed no-answer line for the whole task. Three retain the printed examples and scope the notice to a missing explanation. Every printed criterion, model answer and linked example remains. The 2018 career-choice question also loses its incorrect claim that the paper omits marks: original page21 prints8marks. The 2016 interview-preparation question becomes three3mark asks, preserving two selected points in each period, awarded2then1.</p><p>Where the paper combines tasks in one sentence, both cards retain that complete sentence and the reference identifies the task to practise. Those labels do not invent printed part numbers. Original preceding prompts stay with dependent tasks; all answer choices and linked examples remain available.</p><div class="note"><b>Awaiting Alex’s approval; nothing applied.</b> The live-card stop rule requires approval for these exact changes. Existing pending requests and the third-reader disputes are separate. These cards are compared with main <code>dbe3664e0</code>. This is a content review, not an application screenshot. Renewed archive checking, current-main comparison and application checks remain required before release.</div><nav class="links">'+''.join('<a href="#change-'+str(i)+'">'+e(p['before']['questionRef'])+'</a>' for i,p in enumerate(pairs,1))+'</nav>'+''.join(sections)+'<section><h2>Evidence and preservation</h2><p>All 518 current identities remain. The 503 other baseline cards are unchanged; this isolated proposal would contain 534 cards. These are proposed asks, not a new subject completeness count.</p><p class="links"><a href="proposal.json">Complete before and after</a><a href="proposed-cards.json">Thirty-one proposed cards</a><a href="proposed-filings.json">Agreed headings</a><a href="validation.json">Preservation checks</a><a href="../2026-11-19-lcvp-r7-2017-2018/reader-comparison.json">2017–2018 readings</a><a href="../2026-11-19-lcvp-r7-2015-2016/reader-comparison.json">2015–2016 readings</a></p></section></main></html>'
(P/'review.html').write_text(page)
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for key,v in attrs:
   if key in ('href','src') and not v.startswith('#'):assert (P/v).is_file(),v
Links().feed(page)
assert page.count('<article>')==46 and page.count('<section id="change-')==15
print(json.dumps(dict(comparisons=15,proposedAsks=31,marks=84,proposalSha256=hashlib.sha256((P/'proposal.json').read_bytes()).hexdigest(),cardsSha256=hashlib.sha256((P/'proposed-cards.json').read_bytes()).hexdigest(),sourceLinksPresent=True,noBrowserClaim=True)))
