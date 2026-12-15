"""Six precise source stacks and three guarded in-memory context repairs. OUT only."""
import copy
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import cutsnap

O = Path(__file__).parent
L = O.parent / 'live-fixes'
R = Path(json.loads((L / 'isolated-preview.json').read_text())['root'])
assert shutil.disk_usage(O).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
proposal = O / 'app-refinements-2026-context-proposed.json'
assert cutsnap.check(str(proposal)) == 0
subprocess.run([sys.executable, str(O / 'draw.py'), 'app-refinements-2026-context-review',
    '--prop', proposal.name, '--width', '700', '--maxh', '1500', '--cols', '1'], check=True)
out = O / 'app-refinements-2026-context-review'
(out / 'receipt.json').write_text(json.dumps({
    'status': 'Ink-boundary checks passed; personal source-render inspection owed',
    'proposalSha256': hashlib.sha256(proposal.read_bytes()).hexdigest(),
    'cards': list(json.loads(proposal.read_text())),
    'imageSha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('sheet-*.png')},
}, indent=2) + '\n')

change = json.loads((L / 'app-2026-context-proposed.json').read_text())
assert hashlib.sha256(Path(change['sourcePdf']).read_bytes()).hexdigest() == change['sourceSha256']
sys.path.insert(0, str(R / 'scripts/markbank/authoring'))
import pc_all
base = {c['id']: c for c in json.loads((R / 'scripts/markbank/authored/physics-and-chemistry.json').read_text())
        if c['year'] == 2026 and c['level'] == 'higher'}
assert {cid: base[cid] for cid in change['before']} == change['before']
ledger = pc_all.ledger_for(2026, 'hl')
for label, delta in change['ledgerOverrides'].items():
    ledger.LEDGER.setdefault(label, {}).update(copy.deepcopy(delta))
def no_write(*args, **kwargs):
    raise AssertionError('No production writes in the source trial')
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
for cid, page in [('pc-2026-hl-q3-b-i', 4), ('pc-2026-hl-q12-d-iii', 15)]:
    expected[cid]['sourceMaterial'] = copy.deepcopy(base['pc-2026-hl-q3-b-iv']['sourceMaterial'])
    expected[cid]['sourceMaterial']['pages'] = [page]
expected['pc-2026-hl-q3-b-iv']['stem'] = ' '.join(change['ledgerOverrides']['Q3(b)(iv)']['stem'])
expected['pc-2026-hl-q12-d-iii'].pop('questionFigureKey')
expected['pc-2026-hl-q12-d-iii'].pop('questionFigureIncludesPrompt')
report = {'status': 'Diagnostic', 'cards': len(actual), 'coveredParts': len(leaves),
    'added': sorted(actual.keys() - expected.keys()), 'missingCards': sorted(expected.keys() - actual.keys()),
    'differences': {cid: {'expected': card, 'actual': actual.get(cid)} for cid, card in expected.items() if card != actual.get(cid)},
    'censusMissing': missing, 'badTotals': bad, 'problems': s.problems,
    'ledgerOverrides': change['ledgerOverrides'], 'changedCards': list(change['before']),
    'limits': 'Source-only trial;169 other cards and all rows/totals exact. Whole printed stack replaces the previously masked Q12(d)(iii) figure. Active preview unchanged; final canonical generation and revised app views owed.'}
p = L / 'app-2026-context-trial.json'
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
assert actual == expected and not missing and not bad and not s.problems
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
report['status'] = 'Canonical in-memory trial accepted;3 exact source-context repairs;169 other cards and all scoring unchanged'
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
(L / 'app-2026-context-cards.json').write_text(json.dumps({cid: actual[cid] for cid in change['before']}, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: report[k] for k in ['status', 'cards', 'coveredParts', 'changedCards']}))
