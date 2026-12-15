"""Source-bound scalar award trial; OUT artifacts only, no production writer."""
import copy
import difflib
import hashlib
import json
import pprint
import shutil
import subprocess
import sys
import types
from pathlib import Path

O = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/pc-live-preview-20261215')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())
plan = read(O / 'live-scalar-awards-plan.json')
assert shutil.disk_usage(O).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == plan['previewCommit']
evidence = {}
for name, digest in plan['sourceEvidence'].items():
    path = O / 'scoring-source-review' / name
    assert sha(path) == digest
    packet = read(path)
    evidence.update(packet['units'])
    for spec in packet['sourcePdfs'].values():
        assert sha(Path(spec['path'])) == spec['sha256']
for cid, decision in plan['cards'].items():
    assert cid in evidence
    assert sha(O / 'scoring-source-review' / decision['image']) == decision['sourceImageSha256']

reader = R / 'scripts/markbank/authoring/pc_all.py'
original = reader.read_text()
allowed = {}
for cid, decision in plan['cards'].items():
    _, year, level, *_ = cid.split('-')
    label = decision['sourceUnit'].split(' ', 2)[2]
    allowed[int(year), level, label] = decision['permittedMarks']
assert len(allowed) == len(plan['cards']) == 63
constant = ('# Original schemes personally reviewed, 15 December 2026. Exact scalar awards only.\n'
            'REVIEWED_LIVE_SCALAR_AWARDS = ' + pprint.pformat(allowed, width=100, sort_dicts=True) + '\n\n\n')
anchor = 'def ledger_rows(u, spec, units=None, scheme=None):\n'
assert original.count(anchor) == 1
code = original.replace(anchor, constant + anchor)
old = """            if not (scheme and scheme.year == 2013 and scheme.level == 'hl'
                    and not scheme.deferred and home.label == 'Q9(e)' and kind in ('pt', 'crit')):
                raise ValueError(f'{home.label}: explicit partial awards require the reviewed 2013 Higher Q9(e) source')
"""
new = """            reviewed_live = (scheme and not scheme.deferred
                             and kind in ('pt', 'crit', 'ask')
                             and REVIEWED_LIVE_SCALAR_AWARDS.get((scheme.year, scheme.level, home.label))
                             == opts['permittedMarks'])
            if not (reviewed_live or (scheme and scheme.year == 2013 and scheme.level == 'hl'
                    and not scheme.deferred and home.label == 'Q9(e)' and kind in ('pt', 'crit'))):
                raise ValueError(f'{home.label}: explicit partial awards require an exact reviewed source')
"""
assert code.count(old) == 1
code = code.replace(old, new)
sys.path.insert(0, str(reader.parent))
module = types.ModuleType('pc_live_scalar_trial')
module.__file__ = str(reader)
exec(compile(code, str(reader), 'exec'), module.__dict__)
base = {c['id']: c for c in read(R / 'scripts/markbank/authored/physics-and-chemistry.json')
        if c['year'] in (2025, 2026)}
assert len(base) == 640
expected = copy.deepcopy(base)
overrides = {}
for cid, decision in plan['cards'].items():
    card = base[cid]
    assert card['rows'] == evidence[cid]['currentRows']
    assert len(card['rows']) == 1 and card['rows'][0]['id'] == decision['row'] == 'r1'
    _, year, level, *_ = cid.split('-')
    label = decision['sourceUnit'].split(' ', 2)[2]
    ledger = module.ledger_for(int(year), level)
    spec = ledger.LEDGER.get(label, {})
    recipe = copy.deepcopy(spec.get('rows', [['pt', 0, card['rows'][0]['marks'], {'note': 0}]]))
    assert len(recipe) == 1
    recipe[0] = list(recipe[0])
    if not isinstance(recipe[0][-1], dict):
        recipe[0].append({})
    recipe[0][-1]['permittedMarks'] = decision['permittedMarks']
    row = expected[cid]['rows'][0]
    row.update(kind='criterion', permittedMarks=decision['permittedMarks'])
    if decision.get('appendSourceNote'):
        note = decision['appendSourceNote']
        assert note in [answer['text'] for answer in evidence[cid]['answers']]
        assert isinstance(recipe[0][-1].get('note'), str)
        recipe[0][-1]['note'] += ' ' + note
        row['contextNote'] += ' ' + note
    overrides.setdefault(f'{year}-{level}', {})[label] = {'rows': recipe}
    ledger.LEDGER.setdefault(label, {}).update(rows=recipe)

def no_write(*args, **kwargs):
    raise AssertionError('The scalar source trial cannot write production data.')

module.Sitting.write = no_write

def cached(self, card, spec, which):
    fields = ['figureKey'] if which == 'solution' else ['questionFigureKey', 'questionFigureIncludesPrompt', 'labelKey']
    for field in fields:
        if field in base[card['id']]:
            card[field] = copy.deepcopy(base[card['id']][field])

module.Sitting._figure = cached
actual, censuses = {}, {}
for year, level in [(2025, 'hl'), (2025, 'ol'), (2026, 'hl'), (2026, 'ol')]:
    sitting = module.Sitting(year, level)
    leaves, missing, bad = sitting.check_census()
    actual.update({card['id']: card for card in sitting.cards})
    censuses[f'{year}-{level}'] = {'cards': len(sitting.cards), 'coveredParts': len(leaves),
                                  'missing': missing, 'badTotals': bad, 'problems': sitting.problems}
report = {'status': 'Diagnostic', 'planSha256': sha(O / 'live-scalar-awards-plan.json'),
          'readerBaseSha256': sha(reader), 'cards': len(actual), 'censuses': censuses,
          'added': sorted(actual.keys() - expected.keys()), 'missingCards': sorted(expected.keys() - actual.keys()),
          'differences': {cid: {'expected': expected[cid], 'actual': actual.get(cid)}
                          for cid in expected if expected[cid] != actual.get(cid)},
          'ledgerOverrides': overrides, 'changedCards': sorted(plan['cards']),
          'limits': 'Canonical in-memory trial only. Rebase exact source guards onto final post-deferred reader; compose with titration controls, never replace that reader. Actual scorer, compiled deck, app and release gates remain.'}
out = O / 'live-scalar-awards-trial.json'
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
assert actual == expected, 'Inspect live-scalar-awards-trial.json differences'
assert all(not c['missing'] and not c['badTotals'] and not c['problems'] for c in censuses.values())
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
report['status'] = 'Canonical in-memory trial accepted;63 exact scalar controls;577 other cards and all totals unchanged'
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
(O / 'live-scalar-awards-cards.json').write_text(json.dumps({cid: actual[cid] for cid in sorted(plan['cards'])}, ensure_ascii=False, indent=2) + '\n')
(O / 'reader-live-scalar-awards.patch').write_text(''.join(difflib.unified_diff(
    original.splitlines(True), code.splitlines(True),
    fromfile='a/scripts/markbank/authoring/pc_all.py', tofile='b/scripts/markbank/authoring/pc_all.py')))
print(json.dumps({key: report[key] for key in ['status', 'cards', 'censuses']}))
