import hashlib,json,subprocess,shutil
from datetime import datetime,timezone
from pathlib import Path
root=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/REVIEW/accounting-priced-20261203')
lab=root/'compiler-lab';repo=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Audit-Fixes-20261130')
base='d26792a827b49c97720247cb4d324448f3387473'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()==base
receipt=json.loads((root/'compiler-checks/twentyfour-boundary-canonical-preservation.json').read_text())
paths=['scripts/markbank/accounting/build.py','components/MarkBank/cards/accounting/factory.ts','components/MarkBank/cards/accounting/authored.json']
paths += ['scripts/markbank/accounting/reviewed/'+n for n in receipt['modifiedReviewManifests']]
paths += ['scripts/markbank/accounting/correspondence/'+v['file'] for v in receipt['correspondenceMetadataOnly']]
paths += receipt['generatedSidecarsChanged']
paths=list(dict.fromkeys(paths));changes=[]
for path in paths:
 src=lab/path;dst=repo/path
 assert src.resolve().is_relative_to(lab),('borrowed lab output',path)
 assert dst.resolve().is_relative_to(repo),('borrowed destination',path)
 before=subprocess.check_output(['git','show',base+':'+path],cwd=repo)
 assert dst.read_bytes()==before,('unexpected working change',path)
 new=src.read_bytes();assert new!=before,('unchanged selected path',path)
 changes.append({'file':path,'before':hashlib.sha256(before).hexdigest(),'after':hashlib.sha256(new).hexdigest()})
for c in changes:(repo/c['file']).write_bytes((lab/c['file']).read_bytes())
out=repo/'scripts/markbank/audit-20261130/accounting-boundaries-20261203';out.mkdir(exist_ok=True)
evidence=[]
for v in receipt['inputs']:
 p=root/v['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256'];(out/p.name).write_bytes(p.read_bytes());evidence.append(v)
for name in ['twentyfour-boundary-canonical-preservation.json','twentyfour-boundary-runtime-preservation.json','twentyfour-boundary-negative-checks.json','twentyfour-reviewed-boundaries.log']:
 p=root/'compiler-checks'/name;(out/name).write_bytes(p.read_bytes());evidence.append({'file':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for p in (root/'compiler-checks').glob('boundary-negative-*.log'):(out/p.name).write_bytes(p.read_bytes())
for name in ['markbank-accounting-twentyfour-boundary-compiler-20261203.py','markbank-accounting-twentyfour-boundary-runtime-20261203.mjs','markbank-accounting-boundary-negatives-20261203.py','markbank-accounting-final-six-boundaries-20261203.py','markbank-accounting-final-six-receipts-20261203.py']:
 p=Path('/tmp')/name;(out/name).write_bytes(p.read_bytes())
port={'at':datetime.now(timezone.utc).isoformat(),'status':'CANONICALLY_REBUILT_BOUNDARIES_PORTED_LOCAL_TESTS_AND_APPROVED_UI_PENDING','baseline':base,'changes':changes,'evidence':evidence,'scope':'Optional source-region adapter,24 own-question/context/solution boundaries;1442 same identities,1418 unchanged full runtime objects; all wording/scoring/order/filings retained.16 canonically rebuilt Atlas sidecars. No manual edit to generated files. All destination paths proven owned, no borrowed symlink target written. Complete remains false.','sourceEvidence':'22 receipts cover24 tasks. All original pages and final crops actually inspected. External original pages/crops retained and hash-pinned; no external PDF needed by application tests.','next':'Required preservation and Accounting tests, app/test types/lint; exact canonical24 approved-design browser/actual visual acceptance.124 manual-source tasks remain separately pending.'}
(out/'port-receipt.json').write_text(json.dumps(port,indent=2)+'\n')
print('PORTED',len(changes),'owned paths',hashlib.sha256((out/'port-receipt.json').read_bytes()).hexdigest())
