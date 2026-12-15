"""Check five exact source refinements and the complete preceding copper-sulfate instruction."""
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
proposal = HERE / 'app-refinements-electrolysis-proposed.json'
assert cutsnap.check(str(proposal)) == 0
subprocess.run([sys.executable, str(HERE / 'draw.py'), 'app-refinements-electrolysis-review',
                '--prop', proposal.name, '--width', '700', '--maxh', '1500', '--cols', '1'], check=True)
out = HERE / 'app-refinements-electrolysis-review'
(out / 'receipt.json').write_text(json.dumps({
    'status': 'Ink-boundary checks passed; personal source-render inspection owed',
    'proposalSha256': hashlib.sha256(proposal.read_bytes()).hexdigest(),
    'cards': list(json.loads(proposal.read_text())),
    'imageSha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('sheet-*.png'))},
}, indent=2) + '\n')

sys.path.insert(0, str(R / 'scripts/markbank/authoring'))
import pc_all
base = {c['id']: c for c in json.loads((R / 'scripts/markbank/authored/physics-and-chemistry.json').read_text())
        if c['year'] == 2026 and c['level'] == 'higher'}
change = json.loads((LIVE / 'app-electrolyte-context-proposed.json').read_text())
assert hashlib.sha256(Path(change['sourcePdf']).read_bytes()).hexdigest() == change['sourceSha256']
cid = change['card']
assert base[cid] == change['before']
for label, delta in change['ledgerOverrides'].items():
    pc_all.ledger_for(2026, 'hl').LEDGER[label].update(copy.deepcopy(delta))
def no_write(*args, **kwargs):
    raise AssertionError('No production writes in the source trial.')
pc_all.Sitting.write = no_write
def cached(self, card, spec, which):
    fields = ['figureKey'] if which == 'solution' else ['questionFigureKey', 'questionFigureIncludesPrompt', 'labelKey']
    for field in fields:
        if field in base[card['id']]:
            card[field] = copy.deepcopy(base[card['id']][field])
pc_all.Sitting._figure = cached
s = pc_all.Sitting(2026, 'hl')
leaves, missing, bad = s.check_census()
actual = {c['id']: c for c in s.cards}
expected = copy.deepcopy(base)
expected[cid]['stem'] = ' '.join(change['ledgerOverrides']['Q10(b)(v)']['stem'])
report = {'status': 'Diagnostic', 'cards': len(actual), 'coveredParts': len(leaves),
          'added': sorted(actual.keys() - expected.keys()), 'missingCards': sorted(expected.keys() - actual.keys()),
          'differences': {k: {'expected': expected[k], 'actual': actual.get(k)} for k in expected if expected[k] != actual.get(k)},
          'censusMissing': missing, 'badTotals': bad, 'problems': s.problems,
          'ledgerOverrides': change['ledgerOverrides'], 'changedCard': cid,
          'changedField': 'One exact prior question restored in full instead of its tail fragment; all other fields and171 other cards exact'}
p = LIVE / 'app-electrolyte-context-trial.json'
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
assert actual == expected and not missing and not bad and not s.problems
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
report['status'] = 'Canonical in-memory trial accepted; full prior copper-sulfate instruction restored; all other fields exact; active preview unchanged'
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: report[k] for k in ['status', 'cards', 'coveredParts', 'changedCard']}))
