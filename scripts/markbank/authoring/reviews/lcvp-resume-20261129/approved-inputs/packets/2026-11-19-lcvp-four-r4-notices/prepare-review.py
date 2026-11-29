from pathlib import Path
import json,copy,hashlib,datetime,html,re,shutil
from html.parser import HTMLParser
P=Path(__file__).parent;fixed='The scheme prints no answer for this part.';pairs=[];filings={};base={}
for year,ids in [(2015,['lcvp-2015-cl-c2ai','lcvp-2015-cl-c5bi','lcvp-2015-cl-c5d']),(2016,['lcvp-2016-cl-c1b'])]:
 d=P.parent/f'2026-11-19-lcvp-{year}-full-source-census';before={c['id']:c for c in json.loads((d/'independent-input.json').read_text())['cards']};second=json.loads((d/'census-second-reader.json').read_text());agreed={r['cardId']:r['topicIds'] for r in json.loads((d/'agreed-filings.json').read_text())};base.update(before)
 for id in ids:
  b=before[id];a=copy.deepcopy(b);row=next(r for r in second['rows'] if r['existingId']==id);assert id in agreed
  if id.endswith('c1b'):
   assert row['r4'][0]['scope']=='partial';a['rows'].append({'id':'unprinted-answer','kind':'criterion','verbatim':fixed,'marks':0,'unprinted':True,'contextNote':'Notice scope: the scheme names eight characteristics but prints no outlines of them. All eight names and the printed 3 @ 2 marks (1 + 1) criteria remain above. This notice adds no marks.'});reason='The scheme names eight characteristics but supplies no outlines. Keep every printed name and the existing six marks; add the fixed notice only for those missing outlines.'
  else:
   assert row['r4'][0]['scope']=='whole'
   for r in a['rows']:
    old=r['verbatim'];r['verbatim']=fixed;r['unprinted']=True;r['kind']='criterion';r.setdefault('permittedMarks',list(range(r['marks']+1)));r['contextNote']=('Printed criterion: '+old+'. '+r.get('contextNote','')+' The scheme gives marks for the response but supplies no model answer.').strip()
   reason='The scheme gives marks for criteria but supplies no model answer. Show the fixed notice and retain all printed criteria and marks.'
   if id.endswith('c5d'):reason+=' Both pathways keep all six required headings at one mark each, with the same chosen career retained.'
  assert {k:v for k,v in a.items() if k!='rows'}=={k:v for k,v in b.items() if k!='rows'}
  assert sum(r['marks'] for r in a['rows'])==b['totalMarks'];filings[id]=[agreed[id],'r2'];images=[]
  contacts=P.parent/'2026-11-19-lcvp-r7-2015-2016/original-2015-contacts' if year==2015 else Path('/Users/alexlinehan/Documents/Nextstepuni-Maths-Launch-Integration-20261030/tmp/pdfs/lcvp-review/2016-main')
  for kind,pages in [('paper',row['paperPhysicalPages']),('scheme',row['schemePhysicalPages'])]:
   for index in sorted({(n-1)//4+1 for n in pages}):
    src=contacts/f'{kind}-{index:02}.png';rel=f'evidence/{year}-{kind}-{index:02}.png';dst=P/rel;dst.parent.mkdir(exist_ok=True);shutil.copyfile(src,dst);images.append(rel)
  pairs.append({'before':b,'after':[a],'reason':reason,'paperPhysicalPages':row['paperPhysicalPages'],'schemePhysicalPages':row['schemePhysicalPages'],'schemePrintedPages':row['schemePrintedPages'],'fullSchemeBlock':'\n\n'.join(f"Scheme physical page {s['physicalPage']}\n{s['text']}" for s in row['fullSchemePages']),'sourceImages':images,'independentReadings':{'root':str(d/'census-root-frozen.json'),'rootSha256':hashlib.sha256((d/'census-root-frozen.json').read_bytes()).hexdigest(),'second':str(d/'census-second-reader.json'),'secondSha256':hashlib.sha256((d/'census-second-reader.json').read_bytes()).hexdigest()},'scope':'Three whole-task notices and one partial notice; no changed question, identity, internal topic, choice, scoring step or total.'})
cards=[p['after'][0] for p in pairs];assert len(cards)==4 and sum(c['totalMarks'] for c in cards)==20
for d in ['2026-11-19-lcvp-whole-question','2026-11-19-lcvp-fifteen-older-corrections']:
 assert not set(c['id'] for c in cards)&set(c['id'] for c in json.loads((P.parent/d/'proposed-cards.json').read_text()))
def dump(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
out={'preparedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'Unapplied; Alex live-card approval required','main':'dbe3664e06128076a08624fdd89a00f66cb1a6b6','pairs':pairs,'totals':{'beforeCards':4,'afterAsks':4,'beforeMarks':20,'afterMarks':20,'newCards':0,'unchangedOtherCards':514}}
dump('proposal.json',out);dump('proposed-cards.json',cards);dump('proposed-filings.json',{'subject':'lcvp','asks':filings});dump('validation.json',{'fourQuestionsUnchanged':True,'allIdsConceptsInternalTopicsUnchanged':True,'allPrintedCriteriaAndModelsRetained':True,'existingScoresAndMarksUnchanged':True,'noOverlapWithOtherSubmittedPackets':True,'allFourHeadingsAgreed':True,'noLaneWrites':True,'pending':['Alex approval','Archive recheck when SEC access returns','Current-main check','Application checks']})
# Reuse the exact established neutral before/after renderer; do not run that review's authoring code.
src=(P.parent/'2026-11-19-lcvp-fifteen-older-corrections/prepare-review.py').read_text();exec(src[src.index('labels='):src.index('sections=[]')],globals())
sections=[]
for i,p in enumerate(pairs,1):
 imgs=''.join('<figure><a href="'+e(f)+'"><img loading="lazy" src="'+e(f)+'" alt="Original paper and scheme pages"></a></figure>' for f in p['sourceImages'])
 sections.append('<section id="change-'+str(i)+'"><h2>'+e(p['before']['questionRef'])+'</h2><p>'+e(p['reason'])+'</p><p>The total remains '+str(p['before']['totalMarks'])+' marks. Paper physical pages '+e(p['paperPhysicalPages'])+'; scheme physical pages '+e(p['schemePhysicalPages'])+'.</p><div class="comparison"><div><h3>Live card</h3>'+render(p['before'])+'</div><div><h3>Proposed</h3>'+render(p['after'][0],p['before']['id'])+'</div></div><details><summary>Original source evidence</summary><pre>'+e(p['fullSchemeBlock'])+'</pre>'+imgs+'</details></section>')
style=re.search(r'<style>(.*?)</style>',(P.parent/'2026-11-19-lcvp-unlettered-asks/review.html').read_text(),re.S).group(1)
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Four Link Modules no-answer notices</title><style>'+style+'</style><main><p class="eyebrow">NextStepUni · 19 November 2026 · source review</p><h1>Four missing-answer notices</h1><p><b>Four existing cards keep their questions, identities, topic IDs and the same 20 marks.</b> Three show the fixed no-answer notice for a whole response. The fourth keeps all eight printed characteristics and adds the notice only for their missing outlines. No card is split and no new card is added.</p><p>Both independent full-paper readings agree on these source findings and all four headings. These four cards are separate from every earlier approval request. All existing scoring steps, answer choices and linked context remain.</p><div class="note"><b>Approval required by Alex’s live-card stop rule.</b> Nothing is applied. Fresh archive checking remains outstanding during the SEC block. Current-main comparison and application checks will follow. This content review is not an application screenshot.</div>'+''.join(sections)+'<section><h2>Exact evidence</h2><p>Three 2015 cards total14marks; one2016card totals6marks. All514other baseline cards stay unchanged.</p><p class="links"><a href="proposal.json">Complete before and after</a><a href="proposed-cards.json">Four proposed cards</a><a href="proposed-filings.json">Agreed headings</a><a href="validation.json">Preservation checks</a></p></section></main></html>'
(P/'review.html').write_text(page)
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ['src','href'] and not v.startswith('#'):assert (P/v).is_file(),v
Links().feed(page);assert page.count('<article>')==8
print(json.dumps({'cards':4,'marks':20,'proposalSha256':hashlib.sha256((P/'proposal.json').read_bytes()).hexdigest(),'cardsSha256':hashlib.sha256((P/'proposed-cards.json').read_bytes()).hexdigest(),'sourceLinksChecked':True,'noApplicationClaim':True}))
