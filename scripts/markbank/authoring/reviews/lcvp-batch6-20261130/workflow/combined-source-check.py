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
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Read-only combination of exact submitted runtime exports. Task fields only; not merged/live/answer/scoring/navigation/media completion.','inputs':inputs,'nonOverlappingDeltas':deltas,'runtimeCards':len(union),'sourceAskAudit':result}
(root/folder/'combined-submitted-source-task-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'runtimeCards':len(union),'coveredAsks':result['coveredAsks'],'sourceAsks':result['sourceAsks'],'openAsks':result['openAsks'],'deltas':deltas}))
