"""Check all prepared asks with the unchanged main builder in isolated scratch."""
from pathlib import Path
import datetime
import hashlib
import json
import subprocess
import sys

root = Path(__file__).resolve().parent
out = root / 'complete-draft-generator-2118'
out.mkdir(exist_ok=True)
source = root / 'answer-source-review/2011-paper-scheme-differences/candidate-905.json'
data = source.read_bytes()
cards = json.loads(data)
assert len(cards) == 905
(out/'candidate-905.json').write_bytes(data)
bindings = json.loads((root/'answer-source-review/2011-question-labels/bindings-with-source-label-repairs.json').read_text())['bindings']
papers = {}
for b in bindings:
    year, sitting = b['sourceIdentity']['year'], b['sourceIdentity']['sitting']
    path = b['paper']['path']
    item = {'fileid': Path(path).stem + ('-deferred' if sitting=='deferred' else ''),
            'sourcePDFs':[path], 'sha256':b['paper']['sha256']}
    key = f'{year}-{sitting}'
    assert key not in papers or papers[key] == item
    papers[key] = item
assert len(papers) == 19
extra = []
for year in [2022,2023]:
    extra += json.loads((root/f'{year}-deferred-restored-prompt-check/generator-extra-inputs.json').read_text())['files']
# The original isolated fixture predates merged #386's explicit 2014 source map.
# Include that unchanged main manifest and its exact archived PDFs as fixture data.
repo = Path.cwd()
pin = subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
rel = 'scripts/markbank/authoring/lcvp/2014-cl-main-review.json'
raw = subprocess.check_output(['git','show',pin+':'+rel])
pinned_dir = out/'pinned-inputs'
pinned_dir.mkdir(exist_ok=True)
local = pinned_dir/'2014-cl-main-review.json'
local.write_bytes(raw)
extra.append({'path':rel,'sourcePath':str(local),'sha256':hashlib.sha256(raw).hexdigest()})
pdfs = json.loads((root/'ledger-source-census/original-pdf-hashes.json').read_text())
inventory = json.loads((root.parent.parent/'REVIEW/2026-11-20-lcvp-june-builder-recovery/june-generator-input-inventory.json').read_text())
existing_paths = {f['path'] for f in inventory['files']}
for source in json.loads(raw)['sources']:
    if source['path'] in existing_paths:
        continue
    original = Path(pdfs[source['path']]['verifiedLocalPath'])
    assert hashlib.sha256(original.read_bytes()).hexdigest() == source['sha256']
    extra.append({'path':source['path'],'sourcePath':str(original),'sha256':source['sha256']})
assert len({e['path'] for e in extra}) == len(extra)
write = lambda name,value:(out/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
write('expected-paper-bindings.json', papers)
write('generator-extra-inputs.json', {'files':extra})
marks = sum(c['totalMarks'] for c in cards)
write('input-summary.json', {'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'source':str(source),'sha256':hashlib.sha256(data).hexdigest(),'cards':905,'sittings':19,
    'offeredMarks':marks,'pendingSourceWordingProposalsIncluded':False})
command = ['python3',str(root/'check-2011-generator.py'),'--plans',str(root.parent.parent),
    '--review-dir',out.name,'--candidate','candidate-905.json','--expected-cards','905',
    '--expected-marks',str(marks),'--paper-bindings','expected-paper-bindings.json',
    '--extra-inputs','generator-extra-inputs.json']
with (out/'launcher.log').open('w') as log:
    result = subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
report_file = out/'generator-result.json'
report = json.loads(report_file.read_text()) if report_file.exists() else {'failure':(out/'launcher.log').read_text()}
print(json.dumps({k:report.get(k) for k in ['mainPin','success','built','dropped','offeredMarks','failure']}))
assert result.returncode == 0, 'Inspect preserved failure before any retry'
sys.path.insert(0,str(root/'ask-coverage-review'))
from check_lcvp_source_asks import audit
result = audit(json.loads((out/'generated-905.json').read_text()),[],root/'ledger-source-census',
               root/'answer-source-review/2011-question-labels/bindings-with-source-label-repairs.json')
result.update(inputKind='Actual complete main-builder output from all 905 review-only prepared inputs; not live.',
              mainPin=report['mainPin'],at=datetime.datetime.now(datetime.timezone.utc).isoformat())
write('actual-generated-source-ask-check.json',result)
assert result['passed'], result['open'][:10]
print(json.dumps({k:result[k] for k in ['sourceAsks','coveredAsks','openAsks','excluded','orphans','passed']}))
