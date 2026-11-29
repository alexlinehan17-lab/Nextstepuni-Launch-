"""Join source-counted inputs for review, never into canonical app files."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import hashlib
import json
import subprocess

here=Path(__file__).resolve().parent
out=here/'complete-input-index'
out.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
def dump(name,obj):
    (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
pin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
main_raw=subprocess.check_output(['git','show',pin+':scripts/markbank/authored/lcvp.json'])
main=read_main=json.loads(main_raw)
assert len(main)==518
by={c['id']:c for c in main}
old=read(here/'approved-inputs/effective-approved-pairs.json')
new=read(here/'remaining-eleven-live-review/review.json')['pairs']
pairs=[{'before':p['before'],'after':p['after']} for p in old]+[{'before':p['before'],'after':p['proposedAfter']} for p in new]
assert len(pairs)==92 and len({p['before']['id'] for p in pairs})==92
replacement={}
for pair in pairs:
    before,after=pair['before'],pair['after']
    assert before==by[before['id']]
    assert sum(c['totalMarks'] for c in after)==before['totalMarks']
    # The approved 2024 C7(a) pair keeps the old (ii) identity on its
    # original second printed part; it must not be moved to the first.
    retained=[c for c in after if c['id']==before['id']]
    assert len(retained)==1 and retained[0]['conceptId']==before['conceptId']
    replacement[before['id']]=after
prepared=[part for c in main for part in replacement.get(c['id'],[c])]
assert len(prepared)==579
main_ids=set(by)
prepared_by={c['id']:c for c in prepared}
assert all(c['conceptId']==prepared_by[c['id']]['conceptId'] for c in main)
assert sum(prepared_by[c['id']]==c for c in main if c['id'] not in replacement)==426
local=json.loads(Path('scripts/markbank/authored/lcvp.json').read_text())
pr2014=[c for c in local if c['year']==2014]
assert len(pr2014)==45 and not main_ids.intersection(c['id'] for c in pr2014)
prepared+=pr2014
inputs=[]
for rel,expected in [('2010-replay-inputs/candidate-48.json',48),('2011-corrected-inputs/candidate-45.json',45),('2012-replay-inputs/candidate-47.json',47),('2013-replay-inputs/candidate-41.json',41),('2022-deferred-replay-inputs/candidate-48.json',48),('2023-deferred-corrected-inputs/candidate-52.json',52)]:
    p=here/rel;cards=read(p);assert len(cards)==expected
    assert not main_ids.intersection(c['id'] for c in cards)
    prepared+=cards
    inputs.append({'path':'../'+rel,'sha256':sha(p.read_bytes()),'asks':len(cards),'marks':sum(c['totalMarks'] for c in cards)})
assert len(prepared)==len({c['id'] for c in prepared})==905
key=lambda c:f"{c['year']}-{'deferred' if '-deferred-' in c['id'] else 'main'}"
counts=Counter(key(c) for c in prepared)
measurement=read(here/'whole-subject-measurement/current-measurement.json')
expected={str(s['year'])+'-'+s['sitting']:s['asks'] for s in measurement['sittings']}
assert dict(counts)==expected,(counts,expected)
approval=read(here/'remaining-eleven-live-review/approval.json')
assert approval['payloadSha256']==sha((here/'remaining-eleven-live-review/proposed-cards.json').read_bytes())
dump('candidate-905-review-only.json',prepared)
sittings=[{'sitting':s,'sourceAsks':expected[s],'preparedAsks':counts[s],'cardIds':[c['id'] for c in prepared if key(c)==s],'liveCompletionClaimed':False} for s in sorted(counts)]
dump('input-index.json',{'preparedAt':datetime.now(timezone.utc).isoformat(),'observedMain':pin,'mainAuthoredSha256':sha(main_raw),'sourceAsks':905,'availableWrittenSittings':19,'preparedCards':905,'mainAuthoredCards':518,'existingCardsWithApprovedMarkCorrections':92,'asksAfterThoseCorrections':153,'unchangedOtherMainCards':426,'pr2014Asks':45,'futureSixSittingAsks':281,'allExistingIdsAndConceptsPreserved':True,'allPerSittingCountsMatchSourceMeasurement':True,'sittings':sittings,'futureInputs':inputs,'approvalReferences':['../approved-inputs/preservation-manifest.json','../remaining-eleven-live-review/approval.json'],'reviewCandidateSha256':sha((out/'candidate-905-review-only.json').read_bytes()),'applicationChanged':False,'limits':['Structural source-input projection only, not actual builder, full content acceptance, canonical filing or Atlas reconciliation.','16 approved asks still hit the shared singleton-parts rule; four source-label drafts need coordinator review. Communication was approved by the coordinator on 29 November at 17:54 and awaits application in the next LCVP PR.','Deferred LCVP needs the shared sitting recognizer fix.','Final filing evidence and the explicit 2016 missing-answer amendment remain recorded dependencies.','Shared Select all and selectable zero-mark notice defects remain open.','Recordings, latest archive availability, merge and production verification are not complete.']})
lines=['# Complete Link Modules source-input index','','The review-only projection contains **905 asks for the 905 counted asks in 19 available English written sittings**. Every sitting agrees with the complete source measurement. This does not count them as newly carded or live.','','| Source | Prepared asks |','| --- | ---: |','| 426 unchanged current cards plus 153 asks from the 92 approved live-card corrections | 579 |','| 2014 sitting in PR #386 | 45 |','| Six unpublished older/deferred sittings | 281 |','| Total | 905 |','','Every existing ID and concept is retained, and every approved correction preserves its combined marks. The 426 unaffected current cards are identical. Original approvals and source evidence remain separately linked. The six future inputs retain their source hashes and original drafts. `input-index.json` lists every sitting and card ID; `candidate-905-review-only.json` is a review fixture, not application data.','','The projection still requires the coordinator\'s recorded filing decisions, live answer-word list review, 2016 notice decision and shared repairs. Sixteen already-approved asks fail the shared singleton-parts rule, and deferred LCVP fails the shared sitting recognizer. The Select all and zero-mark notice display faults remain open. Recording identity/hosting and production verification remain outstanding. No whole-deck builder, zero-gap Atlas, 0-open reconciliation or release pass is claimed.']
(out/'README.md').write_text('\n'.join(lines)+'\n')
print(json.dumps({'sourceAsks':905,'preparedAsks':905,'sittings':19,'currentCardsUnchanged':426,'existingIdsPreserved':518,'applicationChanged':False}))
