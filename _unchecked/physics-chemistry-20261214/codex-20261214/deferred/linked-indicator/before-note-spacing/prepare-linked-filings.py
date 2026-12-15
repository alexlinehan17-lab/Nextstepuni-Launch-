"""Prepare amended blind deferred filing packet; preserve the original144-card packet."""
from pathlib import Path
import copy,hashlib,json
J=Path(__file__).parent
O=J.parent.parent
I=O/'independent-filings'
N=I/'deferred-linked'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
r=read(J/'canonical-trial.json');assert r['status'].startswith('Canonical proposal passed')
assert read(J/'scorer-preflight.json')['status'].startswith('Three actual-scorer tests passed')
assert sha(J/'authored.json')==r['authoredSha256']
new=r['newCard'];removed=set(r['removedDraftIds']);cards={c['id']:c for c in read(J/'authored.json')}
old=read(I/'deferred-second-reading-input.json');first=read(I/'deferred-first-reading.json');evidence=read(I/'deferred-evidence-audit.json')
assert len(cards)==143 and len(old['cards'])==144
for cid in removed:assert first[cid]['headings']==['c-acids-and-bases']
prior=next(c for c in old['cards'] if c['id']==sorted(removed)[0])
for cid in removed:assert evidence[cid]==evidence[sorted(removed)[0]]
packet=copy.deepcopy(old)
packet['cards']=[c for c in packet['cards'] if c['id'] not in removed]
clean={k:v for k,v in cards[new].items() if k not in ('topicId','subjectId','conceptId','kind')}
clean['hints']=copy.deepcopy(prior['hints']);clean['sourcePdfs']=copy.deepcopy(prior['sourcePdfs'])
packet['cards'].append(clean);packet['cards'].sort(key=lambda c:c['id'])
packet['sourceSnapshotSha256']=sha(J/'authored.json')
packet['sourceSnapshotPath']=str(J/'authored.json')
packet['amendment']={'reason':'Alex approved one linked6-mark indicator card so the published reversed-pair3mark exception can be represented.','priorInputSha256':sha(I/'deferred-second-reading-input.json'),'removedDraftIds':sorted(removed),'newCard':new,'unchangedCards':142,'approvalSha256':sha(J.parent/'linked-indicator-alex-approval.json')}
packet['instructions'] += ' This143-card packet supersedes only the deferred144-card packet. Read the new linked indicator card as one complete ask/answer; do not inherit an unseen reviewer choice. All142other card payloads are unchanged. Write your result beside THIS amended packet.'
newfirst={k:v for k,v in first.items() if k not in removed}
newfirst[new]={'headings':['c-acids-and-bases'],'reason':'Selects indicators for strong and weak acid–base titration pairs.','cardSha256':hashlib.sha256(json.dumps(cards[new],sort_keys=True,ensure_ascii=False).encode()).hexdigest()}
newevidence={k:v for k,v in evidence.items() if k not in removed};newevidence[new]=copy.deepcopy(evidence[sorted(removed)[0]])
assert set(newfirst)==set(cards)=={c['id'] for c in packet['cards']}
for cid in set(cards)-{new}:
 assert newfirst[cid]['cardSha256']==hashlib.sha256(json.dumps(cards[cid],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
N.mkdir(exist_ok=True)
for name,value in [('deferred-first-reading.json',newfirst),('deferred-evidence-audit.json',newevidence),('deferred-second-reading-input.json',packet)]:
 p=N/name
 if p.exists():assert read(p)==value,'Do not silently replace amended input'
 else:write(p,value)
summary={'deferred':{'cards':143,'secondReadingRequired':143,'settledByMatchingEvidence':0,'figures':len(packet['figures']),'inputSha256':sha(N/'deferred-second-reading-input.json'),'firstReadingSha256':sha(N/'deferred-first-reading.json'),'evidenceAuditSha256':sha(N/'deferred-evidence-audit.json'),'status':'Owner first reading only;143independent second readings remain.'}}
write(N/'audit-summary.json',summary)
(N/'REVIEW-REQUEST.md').write_text('# Amended deferred independent reading\n\nAlex approved the linked6-markQ10(b)(i)–(ii)indicator exception. Read `deferred-second-reading-input.json` here:143cards,142unchanged and one linked card replacing two unreleased drafts. Original144packet is preserved in the parent directory for provenance. Read neither first-reading file nor current filing. No independent result is claimed or reused.\n\nReturn `deferred-second-reading.json` in this directory. Owner validates with `python3 compare-independent-filings.py deferred --linked-deferred`; settled integration uses the same flag. No helper,SEC request,release edit or new subject owner.\n')
print(json.dumps(summary))
