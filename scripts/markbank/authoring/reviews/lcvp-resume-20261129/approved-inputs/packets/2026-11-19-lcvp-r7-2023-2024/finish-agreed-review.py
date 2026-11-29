from pathlib import Path
import datetime,hashlib,html,json,re
from html.parser import HTMLParser
P=Path(__file__).parent
U=P.parent/'2026-11-19-lcvp-unlettered-asks'
proposal=json.loads((P/'agreed-proposal.json').read_text()); pairs=proposal['pairs']
filings=json.loads((P/'agreed-proposed-filings.json').read_text())['asks']
second=json.loads((P/'second-reader.json').read_text())
for pair in pairs:
 selected=[]
 for kind,field in [('paper','paperPhysicalPages'),('scheme','schemePhysicalPages')]:
  for page in pair[field]:
   matches=[im for im in second['images'] if im['year']==pair['before']['year'] and im['kind']==kind and page in im['physicalPages']]
   assert matches,(pair['before']['id'],kind,page)
   im=matches[0]; path=Path(im['reviewCopy']); assert hashlib.sha256(path.read_bytes()).hexdigest()==im['sha256']
   relative=str(path.relative_to(P))
   if relative not in selected:selected.append(relative)
 pair['sourceImages']=selected
proposal['status']='Prepared and unapplied; awaiting Alex live-card approval'
proposal['completedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(P/'agreed-proposal.json').write_text(json.dumps(proposal,ensure_ascii=False,indent=2)+'\n')
labels={'link-modules-common-1-career-investigation':'Career Investigation','link-modules-common-1-work-placement':'Work Placement','link-modules-common-2-enterprise-skills':'Enterprise Skills','link-modules-common-2-local-business-enterprises':'Local Business Enterprises','link-modules-common-2-local-voluntarycommunity-enterprises':'Local Voluntary Community Enterprises','link-modules-common-2-an-enterprise-activity':'An Enterprise Activity'}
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
style=re.search(r'<style>(.*?)</style>',(U/'review.html').read_text(),re.S).group(1)
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nine Link Modules splits for approval</title><style>'+style+'</style><main><p class="eyebrow">NextStepUni · source review · 19 November 2026</p><h1>Nine Link Modules cards become nineteen asks</h1><p><b>The same 58 marks, with separately marked tasks on their own cards.</b> Every existing card ID, concept ID and internal topic ID stays. Ten new IDs are added. Two independent source and topic readings agree on all nineteen proposed asks.</p><p>Four proposed cards carry the fixed no-answer line for the whole task. Two keep their printed examples and show the line only for the missing explanation or reason. All printed criteria, model answers, choices and linked examples remain available.</p><p>Where the paper combines tasks in one sentence, both cards retain that complete sentence and the reference identifies the task to practise. These labels do not invent printed part numbers. Preceding prompts and the chosen examples stay with dependent tasks.</p><div class="note"><b>Awaiting Alex’s approval; nothing applied.</b> The live-card stop rule requires approval for these exact changes. Existing requests and third-reader disputes are separate. These cards are compared with main <code>dbe3664e0</code>. This is a content review, not an application screenshot. Renewed archive checking, current-main comparison, new ask source-range checks and application checks remain required before release.</div><nav class="links">'+''.join('<a href="#change-'+str(i)+'">'+e(p['before']['questionRef'])+'</a>' for i,p in enumerate(pairs,1))+'</nav>'+''.join(sections)+'<section><h2>Evidence and preservation</h2><p>All 518 current identities remain. The 509 other baseline cards are unchanged; this isolated proposal would contain 528 cards. These are proposed asks, not a new subject completeness count.</p><p class="links"><a href="agreed-proposal.json">Complete before and after</a><a href="agreed-proposed-cards.json">Nineteen proposed cards</a><a href="agreed-proposed-filings.json">Agreed headings</a><a href="agreed-validation.json">Preservation and literal-question checks</a><a href="reader-comparison.json">Two independent readings</a></p></section></main></html>'
(P/'agreed-review.html').write_text(page)
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for key,v in attrs:
   if key in ('href','src') and not v.startswith('#'):assert (P/v).is_file(),v
Links().feed(page)
assert page.count('<article>')==28 and page.count('<section id="change-')==9
result=dict(comparisons=9,proposedAsks=19,marks=58,proposalSha256=hashlib.sha256((P/'agreed-proposal.json').read_bytes()).hexdigest(),cardsSha256=hashlib.sha256((P/'agreed-proposed-cards.json').read_bytes()).hexdigest(),htmlSha256=hashlib.sha256((P/'agreed-review.html').read_bytes()).hexdigest(),sourceLinksPresent=True,sourceImageHashesVerified=True,noBrowserClaim=True,notApplied=True)
(P/'agreed-review-validation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
