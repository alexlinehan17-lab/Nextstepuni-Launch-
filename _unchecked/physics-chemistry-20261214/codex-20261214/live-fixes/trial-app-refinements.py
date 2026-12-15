"""Read-only trial of four graph contexts and three source-figure bounds.

Run through heavy.sh. The active preview stays at its immutable capture commit.
"""
import copy
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = Path(json.loads((HERE / 'isolated-preview.json').read_text())['root'])
assert shutil.disk_usage(ROOT).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip() == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=ROOT, text=True).strip()
sys.path.insert(0, str(ROOT / 'scripts/markbank/authoring'))
import pc_all
import pc_paper

base = {c['id']: c for c in json.loads((ROOT / 'scripts/markbank/authored/physics-and-chemistry.json').read_text())}
changes = json.loads((HERE / 'app-context-refinements-proposed.json').read_text())
assert len(changes) == 4
paper = pc_paper.Paper(2025, 'hl')
ledger = pc_all.ledger_for(2025, 'hl')
normalize = lambda text: ' '.join(text.split())
def pieces(text):
    rest = normalize(text)
    found = []
    while rest:
        ends = [len(rest)] + [m.start() for m in reversed(list(re.finditer(' ', rest)))]
        for end in ends:
            value = paper.lift(rest[:end])
            if value and value[1] >= .95 and normalize(value[0]) == rest[:end]:
                found.append({'text': value[0], 'score': value[1], 'firstToken': value[2], 'lastToken': value[3]})
                rest = rest[end:].strip()
                break
        else:
            raise AssertionError(('Source words did not lift exactly', rest))
    return found

overrides, lifts = {}, {}
expected = {cid: copy.deepcopy(c) for cid,c in base.items() if c['year'] == 2025 and c['level'] == 'higher'}
for cid, change in changes.items():
    assert base[cid].get('stem', '') == change['beforeStem']
    proof = pieces(change['proposedStem'])
    label = base[cid]['questionRef'].split(' ', 2)[2]
    delta = {'stem': [p['text'] for p in proof], 'keepStem': True, 'glue': False}
    overrides[label] = delta
    ledger.LEDGER.setdefault(label, {}).update(copy.deepcopy(delta))
    lifts[cid] = proof
    expected[cid]['stem'] = change['proposedStem']

figure_receipt = json.loads((HERE.parent / 'live-cut-review/app-refinements-q11-review/question-figure-receipt.json').read_text())
assert figure_receipt['status'].startswith('Personally inspected')
for cid in figure_receipt['cards']:
    label = base[cid]['questionRef'].split(' ', 2)[2]
    figure = copy.deepcopy(ledger.LEDGER[label]['qfigure'])
    assert list(figure['rect']) == figure_receipt['oldRect'] and figure['page'] == 13
    figure['rect'] = figure_receipt['proposedRect']
    overrides.setdefault(label, {})['qfigure'] = figure
    ledger.LEDGER[label]['qfigure'] = figure

def no_write(*args, **kwargs):
    raise AssertionError('The app refinement trial cannot write a release.')
pc_all.Sitting.write = no_write
def figure_ref(self, card, spec, which):
    old = base[card['id']]
    fields = ['figureKey'] if which == 'solution' else ['questionFigureKey', 'questionFigureIncludesPrompt', 'labelKey']
    for field in fields:
        if field in old:
            card[field] = copy.deepcopy(old[field])
pc_all.Sitting._figure = figure_ref
sitting = pc_all.Sitting(2025, 'hl')
leaves, missing, bad = sitting.check_census()
actual = {c['id']: c for c in sitting.cards}
diff = {cid: {'expected': expected[cid], 'actual': actual.get(cid)}
        for cid in expected if expected[cid] != actual.get(cid)}
report = {'status': 'In-memory diagnostic; active preview unchanged', 'cards': len(actual),
          'added': sorted(actual.keys() - expected.keys()), 'missing': sorted(expected.keys() - actual.keys()),
          'differences': diff, 'censusMissing': missing, 'badTotals': bad, 'problems': sitting.problems,
          'contextChanges': len(changes), 'questionFigureBoundsChanges': len(figure_receipt['cards']),
          'sourceLifts': lifts, 'ledgerOverrides': overrides}
(HERE / 'app-refinement-trial.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
assert not diff and not report['added'] and not report['missing'] and not missing and not bad and not sitting.problems
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=ROOT, text=True).strip()
report['status'] = 'Exact source lifts and canonical in-memory generation accepted; no release/app files changed'
report['allOtherCardFields'] = 'exact'
report['coveredParts'] = len(leaves)
(HERE / 'app-refinement-trial.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k:report[k] for k in ['status','cards','contextChanges','questionFigureBoundsChanges','coveredParts','allOtherCardFields']}))
