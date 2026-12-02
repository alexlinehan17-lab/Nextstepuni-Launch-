"""Read-only source-task projection from five exact submitted runtime exports."""
from pathlib import Path
import datetime,hashlib,importlib.util,json,subprocess
root=Path.cwd();plans=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104');source=plans/'REVIEW/2026-11-29-lcvp-source-counts'
git=lambda *a:subprocess.check_output(['git',*a])
head=git('rev-parse','HEAD').decode().strip();folder='scripts/markbank/authoring/reviews/lcvp-batch6-20261130'
latest=json.loads(git('show',head+':'+folder+'/2026-main/latest-check.json'))
first=json.loads(git('show',head+':'+folder+'/2025-main/latest-check.json'))
inputs=[]
def read_at(commit,path):
 raw=git('show',commit+':'+path);inputs.append({'head':commit,'path':path,'sha256':hashlib.sha256(raw).hexdigest()});return json.loads(raw)
base=read_at(head,folder+'/2025-main/'+first['directory']+'/runtime-before.json');baseline={c['id']:c for c in base};union=dict(baseline)
fourthHead='bd7ebfbfcbe63a25718fbd524429c747e9058603'
fourthFolder='scripts/markbank/authoring/reviews/lcvp-batch4-20261130/2020-main/'
fourthLatest=json.loads(git('show',fourthHead+':'+fourthFolder+'latest-check.json'))
fifthHead='61c747362ae2afcee3a16cba9dd65c63b21bee52'
fifthFolder='scripts/markbank/authoring/reviews/lcvp-batch5-20261130/2024-main/'
fifthLatest=json.loads(git('show',fifthHead+':'+fifthFolder+'latest-check.json'))
snapshots=[
 ('455','5b79022883079ecb32c80c5f1aaa456e6f2aa78a','scripts/markbank/authoring/reviews/lcvp-batch2-20261129/late-main-refresh/runtime.json'),
 ('456','22a0cf8cf9aee7307b1b2b9198f09e613c904da5','scripts/markbank/authoring/reviews/lcvp-batch3-20261130/2016-main/checks-20261130T104433Z/runtime-after.json'),
 ('457','bd7ebfbfcbe63a25718fbd524429c747e9058603',fourthFolder+fourthLatest['directory']+'/runtime-after.json'),
 ('458',fifthHead,fifthFolder+fifthLatest['directory']+'/runtime-after.json'),
 ('batch6',head,folder+'/2026-main/'+latest['directory']+'/runtime-after.json')]
changed_by={};deltas=[]
for label,commit,path in snapshots:
 cards=read_at(commit,path);by={c['id']:c for c in cards};assert len(by)==len(cards);assert set(baseline)<=set(by)
 changes={cid:c for cid,c in by.items() if baseline.get(cid)!=c}
 for cid,c in changes.items():
  assert cid not in changed_by,('overlapping changes',cid,changed_by.get(cid),label)
  changed_by[cid]=label;union[cid]=c
 deltas.append({'batch':label,'newCards':len(set(by)-set(baseline)),'changedExisting':len(set(changes)&set(baseline))})
spec=importlib.util.spec_from_file_location('audit',source/'ask-coverage-review/check_lcvp_source_asks.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
result=audit.audit(list(union.values()),json.loads((root/'scripts/markbank/authoring/exclusions/lcvp.json').read_text()),source/'ledger-source-census',source/'answer-source-review/2011-question-labels/bindings-with-source-label-repairs.json')
assert not any(result[k] for k in ['orphans','duplicateIdentities','unreadSourceRecords','excluded'])
candidatePath=source/'answer-source-review/2011-paper-scheme-differences/candidate-905.json'
candidate=json.loads(candidatePath.read_text());assert len(candidate)==905
candidateFields=['id','subjectId','year','level','topicId','conceptId','questionRef','questionText','totalMarks','rows','tariffModel','sourceMaterial','stem','videoMaterial','additionalSourceMaterials']
fieldDifferences=[]
for card in candidate:
 actual=union.get(card['id']);assert actual is not None,card['id']
 for key in candidateFields:
  expected=card.get(key,'')
  if key=='rows':expected=[{k:v for k,v in row.items() if not (k=='contextNote' and v=='')} for row in expected]
  if actual.get(key,'')!=expected:fieldDifferences.append({'cardId':card['id'],'field':key})
mediaEvidence=read_at('22a0cf8cf9aee7307b1b2b9198f09e613c904da5','scripts/markbank/authoring/reviews/lcvp-batch3-20261130/2023-deferred/media-status.json')
mediaIds=set(mediaEvidence['attachedCardIds']);assert len(mediaIds)==8
assert mediaEvidence['inventoryRecord']['sitting']=='deferred' and mediaEvidence['inventoryRecord']['year']==2023
assert mediaEvidence['recordingDownloaded'] is False and mediaEvidence['playbackVerified'] is False
attachments=[]
candidateById={c['id']:c for c in candidate}
for cid in sorted(mediaIds):
 actual=union[cid]['videoMaterial'];assert actual['kind']=='source-video'
 assert actual['canonicalUrl']==actual['playbackUrl']==mediaEvidence['inventoryRecord']['officialDownloadUrl']
 assert actual['secFileid']==mediaEvidence['inventoryRecord']['fileid']
 previous=candidateById[cid]['videoMaterial']
 changedFields=sorted(k for k in set(previous)|set(actual) if previous.get(k)!=actual.get(k))
 assert changedFields==['presentationNote','title'],(cid,changedFields)
 attachments.append({'cardId':cid,'changedFields':changedFields,'before':previous,'after':actual,'recordingIdentityUnchanged':True,'evidence':mediaEvidence['inventoryRecord'],'hostingAndPlaybackVerified':False})
unexplained=[d for d in fieldDifferences if not (d['field']=='videoMaterial' and d['cardId'] in mediaIds)]
assert not unexplained,unexplained
candidateVerification={'candidateSha256':hashlib.sha256(candidatePath.read_bytes()).hexdigest(),'cardsCompared':len(candidate),'fieldsCompared':candidateFields,'differences':fieldDifferences,'documentedMediaMetadataChanges':attachments,'unexplainedDifferences':unexplained,'scope':'Exact equality to the previously approved source candidate, including answers and marking rows. This is not proof of live scoring, navigation or recordings.'}
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'approvedCandidateComparison':candidateVerification,'scope':'Read-only combination of exact submitted runtime exports. Task fields only; not merged/live/answer/scoring/navigation/media completion.','inputs':inputs,'nonOverlappingDeltas':deltas,'runtimeCards':len(union),'sourceAskAudit':result}
(root/folder/'combined-submitted-source-task-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'runtimeCards':len(union),'coveredAsks':result['coveredAsks'],'sourceAsks':result['sourceAsks'],'openAsks':result['openAsks'],'deltas':deltas,'candidateFieldDifferences':fieldDifferences}))
