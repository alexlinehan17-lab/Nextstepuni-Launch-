"""Trial removal of a complete dangling image-reference sentence only."""
import copy
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


LIVE = Path(__file__).parent
HERE = LIVE.parent / 'live-cut-review'
R = Path(json.loads((LIVE / 'isolated-preview.json').read_text())['root'])
assert shutil.disk_usage(HERE).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
sys.path.insert(0, str(R / 'scripts/markbank/authoring'))
import pc_all
base = {c['id']: c for c in json.loads((R / 'scripts/markbank/authored/physics-and-chemistry.json').read_text())
        if c['year'] == 2025 and c['level'] == 'ordinary'}
change = json.loads((LIVE / 'app-point-charge-context-proposed.json').read_text())
assert hashlib.sha256(Path(change['sourceImage']).read_bytes()).hexdigest() == change['sourceImageSha256']
cid = change['card']
assert base[cid] == change['before']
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
expected[cid]['stem'] = ' '.join(change['ledgerOverrides']['Q5(a)(iv)']['stem'])
report = {'status': 'Diagnostic', 'cards': len(actual), 'coveredParts': len(leaves),
          'added': sorted(actual.keys() - expected.keys()), 'missingCards': sorted(expected.keys() - actual.keys()),
          'differences': {k: {'expected': expected[k], 'actual': actual.get(k)} for k in expected if expected[k] != actual.get(k)},
          'censusMissing': missing, 'badTotals': bad, 'problems': s.problems,
          'ledgerOverrides': change['ledgerOverrides'], 'changedCard': cid,
          'changedField': 'One complete dangling image-reference sentence removed; exact force sentence/own ask, all marks/rows and146 other cards unchanged'}
p = LIVE / 'app-point-charge-context-trial.json'
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
assert actual == expected and not missing and not bad and not s.problems
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
report['status'] = 'Canonical in-memory trial accepted; complete irrelevant image-reference sentence removed; all other fields exact; active preview unchanged'
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
(LIVE / 'app-point-charge-context-card.json').write_text(json.dumps(actual[cid], ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: report[k] for k in ['status', 'cards', 'coveredParts', 'changedCard']}))
