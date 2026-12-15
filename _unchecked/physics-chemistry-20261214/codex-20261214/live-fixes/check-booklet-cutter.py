"""Read-only integration diagnostic for the shared booklet contract. Run via heavy.sh."""
import copy
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/pc-live-preview-20261215')
assert shutil.disk_usage(R).free >= 8 * 1024**3
COMMIT = '6c0533a2b0adafd539b83c910383e1697a6e0edc'
blob = subprocess.check_output(['git', 'show', COMMIT+':test/fixtures/markBankBookletReference.json'], cwd=R)
assert hashlib.sha256(blob).hexdigest() == 'f1094f20c449878a7b01fa8fd9787e416145f7a823626ee904e66ba97e744136'
fixture = json.loads(blob)
ids = {c['id'] for c in fixture['cards']}
authored = {c['id']: c for c in json.loads((R / 'scripts/markbank/authored/physics-and-chemistry.json').read_text())}
runtime = {c['id']: c for d in json.loads((HERE.parent / 'live-cut-review/authored.json').read_text()) for c in d['cards']}
before = []
after = []
for cid in sorted(ids):
    c = copy.deepcopy(authored[cid])
    assert not c.get('additionalSourceMaterials')
    c['paperFileid'] = runtime[cid]['paperFileid']
    before.append(c)
    candidate = copy.deepcopy(c)
    candidate['additionalSourceMaterials'] = [copy.deepcopy(fixture['source'])]
    after.append(candidate)
    assert {k:v for k,v in c.items()} == {k:v for k,v in candidate.items() if k != 'additionalSourceMaterials'}
(HERE / 'booklet-card-deltas-proposed.json').write_text(json.dumps({
    'sharedSupportCommit': COMMIT, 'sharedFixtureSha256': hashlib.sha256(blob).hexdigest(),
    'source': fixture['source'], 'cards': sorted(ids),
    'status': 'Attachment proposal only; current reviewed card content preserved; whole-card app review and release owed',
}, ensure_ascii=False, indent=2)+'\n')

sys.path.insert(0, str(R / 'scripts/markbank/pictures'))
import build
import question_blocks
report = {'sharedSupportCommit': COMMIT, 'previewHead': subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
          'status': 'Diagnostic only, no source/generated/app files changed', 'cards': {}}
for old, new in zip(before, after):
    cid = old['id']
    source = new['additionalSourceMaterials'][0]
    item = {'referenceResolvedByExistingQuestionCutter': question_blocks.source_path(new, source), 'runs': {}}
    for mode, fault in [('ordinary', None), ('table-fault', {'fault':'button','kind':'table'})]:
        rows = {}
        for label, card in [('before',old),('withReference',new)]:
            try:
                result = build.cut_card(copy.deepcopy(card), fault)
                rows[label] = {'cuts': result}
            except Exception as exc:
                rows[label] = {'exception': type(exc).__name__+': '+str(exc)}
        item['runs'][mode] = rows
    report['cards'][cid] = item
(HERE / 'booklet-cutter-diagnostic.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
assert not subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).strip()
print(json.dumps({'cards': len(ids), 'diagnostic': str(HERE / 'booklet-cutter-diagnostic.json'),
                  'referencePaths': sorted({x['referenceResolvedByExistingQuestionCutter'] for x in report['cards'].values()})}), flush=True)
