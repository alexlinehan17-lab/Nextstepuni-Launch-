from pathlib import Path
from datetime import datetime,timezone
from html.parser import HTMLParser
import json,hashlib,shutil,re,html,subprocess,copy
P=Path(__file__).parent;sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert not (P/'approval-request.json').exists() and not (P/'alex-approval.json').exists()
main=subprocess.check_output(['git','rev-parse','origin/main'],cwd='/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119',text=True).strip()
base=json.loads(subprocess.check_output(['git','show',main+':scripts/markbank/authored/lcvp.json'],cwd='/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119'));byid={c['id']:c for c in base}
chosen={2022:['c2b'],2023:['c2b','c2c','c6b'],2024:['a6','b1','c1d','c3b','c4dii'],2025:['b2ii','c1b','c4b','c5d']}
scopes={
'lcvp-2022-cl-c2b':'The six printed learning-experience names have no descriptions. Keep every name; the notice applies only to the missing descriptions.',
'lcvp-2023-cl-c2b':'Options 8 (Interpersonal skills) and 9 (Confidentiality – Tact/discretion/diplomacy) name skills or qualities but give no explanation of why they are important. All nine printed options remain.',
'lcvp-2023-cl-c2c':'Option 7 (Skills learned) has no explanation of the benefit. All seven printed options remain, including the explanations supplied for the other options.',
'lcvp-2023-cl-c6b':'The seven printed skill names have no expansions. All seven names and the original marking instructions remain.',
'lcvp-2024-cl-a6':'Option 4 lists communication, collaboration, creativity and empathy and explicitly requires an expansion, but prints none for those four alternatives. All seven printed options remain.',
'lcvp-2024-cl-b1':'The ten printed characteristics have no explanations linked to Sandra. All ten names and the requirement to relate explanations to Sandra remain.',
'lcvp-2024-cl-c1d':'The scheme requires two valid expansions for each chosen reason, but does not supply all of those expansions. Keep all thirteen reasons and every printed example or clarification; the notice applies only where a required expansion is absent.',
'lcvp-2025-cl-b2ii':'All six consultation methods are names or equivalent names, without the required valid expansions. All six printed methods remain.',
'lcvp-2025-cl-c1b':'Option 6 (Personal skills/qualities developed or learned) has no specific skill example or expansion. Keep every printed option and all explanations supplied elsewhere.',
'lcvp-2025-cl-c5d':'The scheme names seven report areas and their components but gives no developed description of the actual fundraising activity. All areas, components, examples and marking instructions remain.'}
pairs=[];filings={}
for year,refs in chosen.items():
 d=P.parent/f'2026-11-19-lcvp-{year}-full-source-census';second=json.loads((d/'census-second-reader.json').read_text());r4={r['cardId']:r for r in json.loads((d/'agreed-r4.json').read_text())};heads={r['cardId']:r['topicIds'] for r in json.loads((d/'agreed-filings.json').read_text())}
 for ref in refs:
  cid=f'lcvp-{year}-cl-{ref}';b=byid[cid];a=copy.deepcopy(b);finding=r4[cid];sr=next(r for r in second['rows'] if r['existingId']==cid);assert len(sr['asks'])==1 and sr['asks'][0]['marks']==b['totalMarks'];assert 'The scheme prints no answer for this part.' not in json.dumps(b)
  if finding['scope']=='partial':
   reason='Notice scope: '+scopes[cid]
   a['rows'].append(dict(id='unprinted-answer',kind='criterion',verbatim='The scheme prints no answer for this part.',marks=0,unprinted=True,contextNote=reason));assert a['rows'][:-1]==b['rows']
  else:
   assert finding['scope']=='whole';reason=f'The scheme gives {b["totalMarks"]} marks for this response but supplies criteria or prompts without a model answer. The fixed no-answer line is added while all printed guidance and score steps remain.'
   for row in a['rows']:
    original=row['verbatim'];oldnote=row.get('contextNote','');row.update(verbatim='The scheme prints no answer for this part.',unprinted=True,contextNote=f'Printed criterion: {original} {oldnote} The scheme gives marks for the response but supplies no model answer.')
   for old,new in zip(b['rows'],a['rows']):
    assert new['marks']==old['marks'] and new.get('parts')==old.get('parts') and new.get('permittedMarks')==old.get('permittedMarks');assert old['verbatim'] in new['contextNote'] and old.get('contextNote','') in new['contextNote']
  assert {k:v for k,v in b.items() if k!='rows'}=={k:v for k,v in a.items() if k!='rows'};assert sum(r['marks'] for r in a['rows'])==b['totalMarks']
  images=[];contacts=Path(f'/Users/alexlinehan/Documents/Nextstepuni-Maths-Launch-Integration-20261030/tmp/pdfs/lcvp-review/{year}-main')
  for kind,pages in [('paper',sr['paperPhysicalPages']),('scheme',sr['schemePhysicalPages'])]:
   for i in sorted({(n-1)//4+1 for n in pages}):
    source=contacts/f'{kind}-{i:02}.png';rel=f'evidence/{year}-{kind}-{i:02}.png';dst=P/rel;dst.parent.mkdir(exist_ok=True);shutil.copyfile(source,dst);images.append(rel)
  pairs.append(dict(before=b,after=[a],reason=reason,scope=finding['scope'],paperPhysicalPages=sr['paperPhysicalPages'],schemePhysicalPages=sr['schemePhysicalPages'],sourceImages=images,fullSchemeBlock='\n\n'.join(f"Scheme physical page {s['physicalPage']}\n{s['text']}" for s in sr['fullSchemePages']),independentReadings=finding,sourceCensus=str(d),rootSha256=sha(d/'census-root-frozen.json'),secondSha256=sha(d/'census-second-reader.json')));filings[cid]=[heads[cid],'r2']
cards=[p['after'][0] for p in pairs];ids={c['id'] for c in cards};assert len(ids)==13 and sum(c['totalMarks'] for c in cards)==77
folders=['2026-11-19-'+x for x in ['lcvp-live-linked-parts','lcvp-ten-agreed-corrections','lcvp-r7-2023-2024','lcvp-eight-source-corrections','lcvp-fifteen-older-corrections','lcvp-four-r4-notices','lcvp-whole-question','lcvp-2016-linked-split','lcvp-five-partial-notices']]+['2026-11-20-lcvp-three-no-answer-notices']
for folder in folders:
 for f in (P.parent/folder).glob('*proposed*cards.json'):assert not ids & {c['id'] for c in json.loads(f.read_text())},f
def dump(n,v):(P/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
dump('proposal.json',dict(preparedAt=datetime.now(timezone.utc).isoformat(),status='Unapplied; Alex live-card approval required',main=main,pairs=pairs,totals=dict(beforeCards=13,afterAsks=13,beforeMarks=77,afterMarks=77,newCards=0,unchangedOtherCards=len(base)-13)))
dump('proposed-cards.json',cards);dump('proposed-filings.json',dict(subject='lcvp',asks=filings));dump('validation.json',dict(allQuestionsIdentitiesAndInternalTopicsUnchanged=True,allPrintedModelsAndScoreStepsPreserved=True,partialNoticeCardsKeepEveryOriginalRow=True,allThirteenFindingsAndHeadingsAgreed=True,noOverlapWithEarlierRequests=True,noLaneWrites=True,pending=['Alex approval','Fresh archive check when SEC access returns','Current-main comparison','Application checks']))
src=(P.parent/'2026-11-19-lcvp-fifteen-older-corrections/prepare-review.py').read_text();exec(src[src.index('labels='):src.index('sections=[]')],globals());sections=[]
for i,p in enumerate(pairs,1):
 imgs=''.join('<figure><a href="'+e(f)+'"><img loading="lazy" src="'+e(f)+'" alt="Original source pages"></a></figure>' for f in p['sourceImages'])
 sections.append('<section id="change-'+str(i)+'"><h2>'+e(p['before']['questionRef'])+'</h2><p>'+e(p['reason'])+'</p><div class="comparison"><div><h3>Live card</h3>'+render(p['before'])+'</div><div><h3>Proposed</h3>'+render(p['after'][0],p['before']['id'])+'</div></div><details><summary>Original source evidence</summary><pre>'+e(p['fullSchemeBlock'])+'</pre>'+imgs+'</details></section>')
style=re.search(r'<style>(.*?)</style>',(P.parent/'2026-11-19-lcvp-unlettered-asks/review.html').read_text(),re.S).group(1);assert 'border-left' not in style
page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Thirteen Link Modules no-answer notices</title><style>'+style+'</style><main><p class="eyebrow">NextStepUni · 20 November 2026 · source review</p><h1>Thirteen missing-answer notices</h1><p><b>Thirteen existing cards keep their questions, identities, internal topics and the same 77 marks.</b> Three responses gain the fixed no-answer line while retaining all printed criteria. Ten cards keep every existing answer row and gain a final notice for specific missing explanations, adding no marks. No card is split.</p><p>Both independent full-paper readers agree on these findings and headings. These notices are separate from every earlier approval request.</p><div class="note"><b>Approval required by Alex’s live-card stop rule.</b> Nothing is applied. Fresh archive checks remain outstanding during the SEC block. Current-main comparison and application checks will follow. This is a content review, not an application screenshot.</div>'+''.join(sections)+'<section><h2>Exact evidence</h2><p>One 2022 card, three 2023 cards, five 2024 cards and four 2025 cards. All other baseline cards remain unchanged.</p><p class="links"><a href="proposal.json">Complete before and after</a><a href="proposed-cards.json">Thirteen proposed cards</a><a href="proposed-filings.json">Agreed headings</a><a href="validation.json">Preservation checks</a></p></section></main></html>'
(P/'review.html').write_text(page)
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for k,v in attrs:
   if k in ['src','href'] and not v.startswith('#'):assert (P/v).is_file(),v
Links().feed(page);assert page.count('<article>')==26
print(json.dumps(dict(cards=13,marks=77,wholeNotices=sum(x['scope']=='whole' for x in pairs),proposalSha256=sha(P/'proposal.json'),cardsSha256=sha(P/'proposed-cards.json'),sourceLinksChecked=True,noApplicationClaim=True)))
