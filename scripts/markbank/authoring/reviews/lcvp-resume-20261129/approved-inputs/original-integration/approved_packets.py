"""Read immutable approvals; apply only the two explicitly approved exact amendments."""
from pathlib import Path
import json,hashlib,subprocess
P=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104');LANE=Path('/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119')
sha=lambda b:hashlib.sha256(b).hexdigest()
CONFIGS=[('2026-11-19-'+x,'agreed-proposed-filings.json' if x=='lcvp-r7-2023-2024' else 'proposed-filings.json') for x in ['lcvp-live-linked-parts','lcvp-ten-agreed-corrections','lcvp-r7-2023-2024','lcvp-eight-source-corrections','lcvp-fifteen-older-corrections','lcvp-four-r4-notices','lcvp-five-partial-notices']]+[(x,'proposed-filings.json') for x in ['2026-11-20-lcvp-three-no-answer-notices','2026-11-20-lcvp-thirteen-no-answer-notices','2026-11-20-lcvp-five-2026-notices-supported','2026-11-20-lcvp-three-supplemental-notices']]
def read_packet(d,ff,kind='content'):
 a=json.loads((d/'alex-approval.json').read_text());assert sha((d/a['proposal']).read_bytes())==a['proposalSha256'];assert sha((d/a['cards']).read_bytes())==a['cardsSha256'];j=json.loads((d/a['proposal']).read_text());cards=json.loads((d/a['cards']).read_text());assert sorted(cards,key=lambda c:c['id'])==sorted([c for pair in j['pairs'] for c in pair['after']],key=lambda c:c['id']);f=json.loads((d/ff).read_text())['asks'];assert set(f)=={c['id'] for c in cards}
 record=dict(folder=str(d),kind=kind,proposal=str(d/a['proposal']),proposalSha256=a['proposalSha256'],cardsSha256=a['cardsSha256'],approvalSha256=sha((d/'alex-approval.json').read_bytes()),filingsSha256=sha((d/ff).read_bytes()),existingCards=len(j['pairs']),resultingAsks=len(cards),marks=sum(c['totalMarks'] for c in cards))
 return j,f,record

def load_packets():
 main=subprocess.check_output(['git','rev-parse','origin/main'],cwd=LANE,text=True).strip();raw=subprocess.check_output(['git','show',main+':scripts/markbank/authored/lcvp.json'],cwd=LANE);before=json.loads(raw);byid={c['id']:c for c in before};pairs=[];filings={};packets=[];byproposal={}
 for name,ff in CONFIGS:
  d=P/'REVIEW'/name;j,f,record=read_packet(d,ff);assert not set(f)&set(filings);filings.update(f);packets.append(record);byproposal[record['proposalSha256']]=record
  if name=='2026-11-20-lcvp-three-supplemental-notices':
   superseded=[]
   for pair in j['pairs']:
    sup=pair.get('supersedes')
    if not sup:continue
    earlier=Path(sup['folder']);assert sha((earlier/'proposed-cards.json').read_bytes())==sup['cardsSha256']
    assert sha((earlier/'approval-request.json').read_bytes())==sup['requestSha256']
    expected=next(c for c in json.loads((earlier/'proposed-cards.json').read_text()) if c['id']==sup['cardId'])
    assert expected==sup['earlierProposedCard'];superseded.append(sup['cardId'])
   assert set(superseded)=={'lcvp-2016-cl-c3d','lcvp-2018-cl-c6c'}
   record['earlierPendingFormsSuperseded']=sorted(superseded)
  for pair in j['pairs']:
   b=pair['before'];assert byid[b['id']]==b;assert sum(c['totalMarks'] for c in pair['after'])==b['totalMarks'];same=[c for c in pair['after'] if c['id']==b['id']];assert len(same)==1 and same[0]['conceptId']==b['conceptId'] and same[0]['topicId']==b['topicId'];pairs.append({'packet':name,**pair})
 d=P/'REVIEW/2026-11-20-lcvp-two-notice-amendments';j,f,record=read_packet(d,'proposed-filings.json','exact amendment');assert {pair['before']['id'] for pair in j['pairs']}=={'lcvp-2015-cl-c5d','lcvp-2024-cl-c4dii'}
 for pair in j['pairs']:
  b=pair['before'];sup=pair['supersedes'];assert sup['proposalSha256'] in byproposal and sup['cardId']==b['id'];i=next(i for i,x in enumerate(pairs) if x['before']['id']==b['id']);prior=pairs[i];assert prior['before']==b==byid[b['id']] and prior['after']==[sup['earlierProposedCard']];assert str(P/'REVIEW'/prior['packet']/'proposal.json')==sup['proposal'];assert sum(c['totalMarks'] for c in pair['after'])==b['totalMarks'];assert f[b['id']]==filings[b['id']];pairs[i]={'packet':d.name,**pair}
 packets.append(record);assert len(pairs)==81 and len({p['before']['id'] for p in pairs})==81 and len(filings)==128 and sum(sum(c['totalMarks'] for c in x['after']) for x in pairs)==482
 return main,raw,before,byid,pairs,filings,packets
