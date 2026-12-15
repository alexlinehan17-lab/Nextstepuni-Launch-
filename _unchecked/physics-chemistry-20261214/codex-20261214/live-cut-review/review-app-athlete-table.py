"""Check four source refinements and three full printed long-jump contexts."""
import copy
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import cutsnap

HERE = Path(__file__).parent
LIVE = HERE.parent / 'live-fixes'
R = Path(json.loads((LIVE / 'isolated-preview.json').read_text())['root'])
assert shutil.disk_usage(HERE).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
proposal = HERE / 'app-refinements-athlete-table-proposed.json'
assert cutsnap.check(str(proposal)) == 0
subprocess.run([sys.executable, str(HERE / 'draw.py'), 'app-refinements-athlete-table-review',
                '--prop', proposal.name, '--width', '700', '--maxh', '1500', '--cols', '1'], check=True)
out = HERE / 'app-refinements-athlete-table-review'
(out / 'receipt.json').write_text(json.dumps({
    'status': 'Ink-boundary checks passed; personal source-render inspection owed',
    'proposalSha256': hashlib.sha256(proposal.read_bytes()).hexdigest(),
    'cards': list(json.loads(proposal.read_text())),
    'imageSha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('sheet-*.png'))},
}, indent=2) + '\n')

sys.path.insert(0, str(R / 'scripts/markbank/authoring'))
import pc_all
base = {c['id']: c for c in json.loads((R / 'scripts/markbank/authored/physics-and-chemistry.json').read_text())
        if c['year'] == 2025 and c['level'] == 'ordinary'}
change = json.loads((LIVE / 'app-athlete-context-proposed.json').read_text())
assert hashlib.sha256(Path(change['sourcePdf']).read_bytes()).hexdigest() == change['sourceSha256']
assert hashlib.sha256(Path(change['sourceImage']).read_bytes()).hexdigest() == change['sourceImageSha256']
for label, delta in change['ledgerOverrides'].items():
    pc_all.ledger_for(2025, 'ol').LEDGER[label].update(copy.deepcopy(delta))
def no_write(*args, **kwargs):
    raise AssertionError('No production writes in the source trial.')
pc_all.Sitting.write = no_write
def cached(self, card, spec, which):
    fields = ['figureKey'] if which == 'solution' else ['questionFigureKey', 'questionFigureIncludesPrompt', 'labelKey']
    for field in fields:
        if field in base[card['id']]:
            card[field] = copy.deepcopy(base[card['id']][field])
pc_all.Sitting._figure = cached
s = pc_all.Sitting(2025, 'ol')
leaves, missing, bad = s.check_census()
actual = {c['id']: c for c in s.cards}
expected = copy.deepcopy(base)
changed = []
for label, delta in change['ledgerOverrides'].items():
    cid = next(k for k, card in base.items() if card['questionRef'].endswith(label))
    expected[cid]['stem'] = ' '.join(delta['stem'])
    material = copy.deepcopy(base['pc-2025-ol-q12-a-i']['sourceMaterial'])
    material['pages'] = [3]
    expected[cid]['sourceMaterial'] = material
    changed.append(cid)
report = {'status': 'Diagnostic', 'cards': len(actual), 'coveredParts': len(leaves),
          'added': sorted(actual.keys() - expected.keys()), 'missingCards': sorted(expected.keys() - actual.keys()),
          'differences': {k: {'expected': expected[k], 'actual': actual.get(k)} for k in expected if expected[k] != actual.get(k)},
          'censusMissing': missing, 'badTotals': bad, 'problems': s.problems,
          'ledgerOverrides': change['ledgerOverrides'], 'changedCards': changed,
          'changedFields': 'Three exact original stems and source-page attachments only; 144 other cards and all rows/totals exact'}
p = LIVE / 'app-athlete-context-trial.json'
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
assert actual == expected and not missing and not bad and not s.problems
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
report['status'] = 'Canonical in-memory trial accepted; full source context restored; all other fields exact; active preview unchanged'
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: report[k] for k in ['status', 'cards', 'coveredParts', 'changedCards']}))
