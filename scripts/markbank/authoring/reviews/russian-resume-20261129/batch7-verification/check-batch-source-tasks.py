"""Check actual branch exports against the separately paper-counted task index."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

plans = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129')
source_check = plans / 'source-task-check'
sys.path.insert(0, str(source_check))
from check_russian_reviewed_tasks import check

app = Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119')
head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=app, text=True).strip()
assert head == '2e4b888a23566a3b93b5edb7d6370316ecf2450c'
out = plans / 'batch7/runtime-task-check'
subprocess.run(['node', str(source_check / 'capture-russian-cards.cjs'), str(app), head, str(out)], check=True)
cards = json.loads((out / 'cards.json').read_text())
bindings = json.loads((source_check / 'task-bindings.json').read_text())
scope = {(2014, 'hl'), (2013, 'ol'), (2013, 'hl'), (2012, 'ol')}
short = {'higher': 'hl', 'ordinary': 'ol'}
sittings = [s for s in bindings['sittings'] if (s['year'], s['level']) in scope]
tasks = [t for t in bindings['tasks'] if (t['expected']['year'], short[t['expected']['level']]) in scope]
batch = check(cards, tasks, sittings)
assert batch['countedAsks'] == batch['coveredAsks'] == 164
assert batch['openAsks'] == 0 and not batch['duplicates'] and not batch['orphans']
batch['scope'] = 'The four batch seven sittings only; no answer, heading or recording completion claim.'
full = check(cards, bindings['tasks'], bindings['sittings'])
baseline = json.loads((source_check / 'main/result.json').read_text())
assert full == baseline, 'The known pending task boundaries changed; inspect before accepting.'
for name, value in [('batch-seven-result.json', batch), ('thirteen-sitting-result.json', full)]:
    (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
(out / 'summary.json').write_text(json.dumps({
    'head': head, 'actualRuntimeCards': len(cards), 'batchSourceAsks': 164,
    'batchCoveredAsks': 164, 'batchOpenAsks': 0,
    'thirteenSittingCoveredAsks': 547, 'thirteenSittingCountedAsks': 560,
    'thirteenSittingOpenAsks': 13,
    'bindingsSha256': hashlib.sha256((source_check / 'task-bindings.json').read_bytes()).hexdigest(),
    'runtimeSnapshotSha256': hashlib.sha256((out / 'cards.json').read_bytes()).hexdigest(),
    'wholeSubjectCompletion': False,
    'sourceCheckEvidenceCommit': '61f7731dac56d1b8230c668e15ef7f043835c349'
}, indent=2) + '\n')
print('Actual exports: batch seven 164/164 source asks; thirteen older sittings retain 547/560, thirteen pending split forms.')
