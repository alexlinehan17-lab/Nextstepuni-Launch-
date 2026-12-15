"""Compose accepted source inputs into one future ledger patch. OUT writes only.

This is preparation, not release/app acceptance. Apply only on the final live-fix
branch with the shared booklet reader/cutter changes and all review gates met.
"""
import copy
import difflib
import hashlib
import json
import pprint
import runpy
from pathlib import Path

O = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
read = lambda p: json.loads(p.read_text())
norm = lambda value: json.loads(json.dumps(value))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
inputs = ['ledger-lift-trial.json', 'app-refinement-trial.json',
          'app-photons-refinement-trial.json', 'booklet-authoring-trial.json',
          'live-final-expected-cards.json', 'app-titration-picture-removal-trial.json',
          'app-athlete-context-trial.json', 'app-pressure-graph-context-trial.json',
          'app-point-charge-context-trial.json', 'app-housing-picture-trial.json',
          'app-electrolyte-context-trial.json', 'app-2026-context-trial.json',
          'app-thermal-nuclear-circuit-trial.json', 'app-interference-titration-gas-trial.json',
          'next-source-composition.json', 'app-electrical-gas-table-trial.json']
lift = read(O / inputs[0])
assert not lift['misses']
overrides = copy.deepcopy(lift['overrides'])
graphs = read(O / inputs[1])
photons = read(O / inputs[2])
booklet = read(O / inputs[3])
picture = read(O / inputs[5])
extras = [read(O / name) for name in inputs[6:10]]
electrolyte = read(O / inputs[10])
context2026 = read(O / inputs[11])
later_hl = [read(O / name) for name in inputs[12:14]]
composition = read(O / inputs[14])
later_ol = read(O / inputs[15])
for result in (graphs, photons, booklet, picture, electrolyte, context2026, later_ol, *extras, *later_hl):
    assert 'accepted' in result['status'].lower(), result['status']
    assert not result['differences'] and not result['censusMissing'] and not result['badTotals'] and not result['problems']
for sitting, extra in [('2025-hl', graphs['ledgerOverrides']),
                       ('2025-hl', photons['ledgerOverride']),
                       ('2025-ol', picture['ledgerOverrides']),
                       ('2026-ol', booklet['ledgerOverrides']),
                       ('2026-hl', electrolyte['ledgerOverrides']),
                       ('2026-hl', context2026['ledgerOverrides']),
                       ('2026-ol', later_ol['ledgerOverrides'])] + [('2025-ol', result['ledgerOverrides']) for result in extras] + [('2026-hl', result['ledgerOverrides']) for result in later_hl]:
    for label, delta in extra.items():
        overrides.setdefault(sitting, {}).setdefault(label, {}).update(copy.deepcopy(delta))

allowed = {'stem', 'question', 'picture', 'topic', 'qfigure', 'glue',
           'keepStem', 'picturePage', 'referenceMaterials'}
minimal, baselines, patches = {}, {}, []
for sitting, rows in sorted(overrides.items()):
    name = 'pc_' + sitting.replace('-', '_') + '.py'
    path = R / 'scripts/markbank/authoring' / name
    original = path.read_text()
    ledger = runpy.run_path(str(path))['LEDGER']
    deltas = {}
    for label, spec in sorted(rows.items()):
        old = ledger.get(label, {})
        delta = {key: value for key, value in spec.items()
                 if key not in old or norm(old[key]) != norm(value)}
        assert set(delta) <= allowed, (sitting, label, 'Unexpected source/scoring change', set(delta) - allowed)
        if delta:
            deltas[label] = delta
    minimal[sitting] = deltas
    addition = ('\n# Source-reviewed live context and original-reference bindings, 15 December 2026.\n'
                '# All words are lifted from the original papers; published scoring is unchanged.\n')
    for label, delta in deltas.items():
        addition += f'LEDGER.setdefault({label!r}, {{}}).update(' + pprint.pformat(delta, width=100, sort_dicts=False) + ')\n'
    amended = original + addition
    compile(amended, str(path), 'exec')
    relative = 'scripts/markbank/authoring/' + name
    patches.extend(difflib.unified_diff(original.splitlines(True), amended.splitlines(True),
                                       fromfile='a/' + relative, tofile='b/' + relative))
    baselines[relative] = {'sha256': sha(path), 'changedLedgerEntries': len(deltas)}

expected = read(O / 'live-final-expected-cards.json')
if isinstance(expected, dict):
    expected = list(expected.values())
before = {c['id']: c for c in read(R / 'scripts/markbank/authored/physics-and-chemistry.json')
          if c['year'] in (2025, 2026)}
assert len(expected) == len(before) == 640
assert {c['id'] for c in expected} == set(before)
changed = []
for card in expected:
    prior = before[card['id']]
    for key in ('id', 'conceptId', 'rows', 'totalMarks', 'tariffModel', 'year', 'level'):
        assert card[key] == prior[key], (card['id'], key)
    if card != prior:
        changed.append(card['id'])
assert len(changed) == composition['changedFromOriginal']['live-final-expected-cards.json']
assert sha(O / 'live-final-expected-cards.json') == composition['outputs']['live-final-expected-cards.json']
out = O / 'live-final-ledger-overrides.json'
out.write_text(json.dumps(minimal, ensure_ascii=False, indent=2) + '\n')
patch = O / 'live-final-ledgers.patch'
patch.write_text(''.join(patches))
receipt = {'status': 'Source patch prepared only; shared support, final generation and app/release gates remain',
           'inputs': {name: sha(O / name) for name in inputs},
           'ledgerBaselines': baselines, 'changedLedgerEntries': sum(map(len, minimal.values())),
           'expectedCardChanges': len(changed), 'scoringFieldsUnchanged': True,
           'overridesSha256': sha(out), 'patchSha256': sha(patch),
           'sourceRefinementStacks': composition['sourceStacks'],
           'combinedHandCuts': composition['combinedCuts'],
           'limits': 'Replaces the earlier live-repair-ledgers.patch; do not apply both. Reader-live-repairs and reader-booklet-attachment remain separate tiny insertions rebased onto the final reader. The accepted source-composition receipt binds the crop refinements;37removals and2activefigure bounds remain separately source-bound. The old masked Q12(d)(iii) figure is superseded by a complete printed-source stack. Scoring/complete-row-text repairs remain separate from this source-only patch. Active preview unchanged.'}
(O / 'live-final-ledger-preparation.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2))
