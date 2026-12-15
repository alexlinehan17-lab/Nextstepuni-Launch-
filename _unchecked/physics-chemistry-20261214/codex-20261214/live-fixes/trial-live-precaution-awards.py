"""One source-bounded precaution control repair. No production writes or figure regeneration."""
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
plan = read(O / 'live-precaution-awards-plan.json')
assert shutil.disk_usage(O).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == plan['previewCommit']
evidence = {}
for name, digest in plan['sourceEvidence'].items():
    p = O / 'scoring-source-review' / name
    assert sha(p) == digest
    packet = read(p)
    evidence.update(packet['units'])
    for spec in packet['sourcePdfs'].values():
        assert sha(Path(spec['path'])) == spec['sha256']
for cid, spec in plan['cards'].items():
    assert cid in evidence
    d = spec['sourceDecision']
    assert sha(O / 'scoring-source-review' / d['image']) == d['sourceImageSha256']

awards, alone = {}, {}
for cid, spec in plan['cards'].items():
    key = spec['year'], spec['level'], spec['label']
    for i, recipe in enumerate(spec['rowsRecipe'], 1):
        opts = recipe[-1] if isinstance(recipe[-1], dict) else {}
        if 'permittedMarks' in opts:
            awards[(*key, i, recipe[0])] = opts['permittedMarks']
    if spec.get('alone'):
        alone[key] = {spec['alternativeRoute']: spec['alternativeAward']}
assert len(awards) == 1 and len(alone) == 1
reader = R / 'scripts/markbank/authoring/pc_all.py'
original = reader.read_text()
constants = ('# Original schemes personally reviewed,15 December2026; exact rows/routes only.\n'
    'REVIEWED_LIVE_ROW_AWARDS = ' + pprint.pformat(awards, width=100, sort_dicts=True) + '\n'
    'REVIEWED_LIVE_ALONE_ROUTES = ' + pprint.pformat(alone, width=100, sort_dicts=True) + '\n\n\n')
anchor = 'def ledger_rows(u, spec, units=None, scheme=None):\n'
assert original.count(anchor) == 1
code = original.replace(anchor, constants + anchor)
old = """            if not (scheme and scheme.year == 2013 and scheme.level == 'hl'
                    and not scheme.deferred and home.label == 'Q9(e)' and kind in ('pt', 'crit')):
                raise ValueError(f'{home.label}: explicit partial awards require the reviewed 2013 Higher Q9(e) source')
"""
new = """            reviewed_live = (scheme and not scheme.deferred
                             and REVIEWED_LIVE_ROW_AWARDS.get((scheme.year, scheme.level, home.label, len(rows), kind))
                             == opts['permittedMarks'])
            if not (reviewed_live or (scheme and scheme.year == 2013 and scheme.level == 'hl'
                    and not scheme.deferred and home.label == 'Q9(e)' and kind in ('pt', 'crit'))):
                raise ValueError(f'{home.label}: explicit partial awards require an exact reviewed source row')
"""
assert code.count(old) == 1
code = code.replace(old, new)
old = """            rows[-1]['permittedMarks'] = permitted
    return rows
"""
new = """            rows[-1]['permittedMarks'] = permitted
        if opts.get('alone'):
            allowed = (REVIEWED_LIVE_ALONE_ROUTES.get((scheme.year, scheme.level, home.label), {})
                       if scheme and not scheme.deferred else {})
            if not (opts.get('route') in allowed and rows[-1].get('marks') == allowed[opts['route']]
                    and rows[-1].get('permittedMarks') == [0, allowed[opts['route']]]):
                raise ValueError(f'{home.label}: alone credit requires an exact reviewed source route')
            rows[-1]['alone'] = True
    return rows
"""
assert code.count(old) == 1
code = code.replace(old, new)
old = """            if 'permittedMarks' in r:
                row.update(kind='criterion', permittedMarks=r['permittedMarks'])
            if r.get('route'):
"""
new = """            if 'permittedMarks' in r:
                row.update(kind='criterion', permittedMarks=r['permittedMarks'])
            if r.get('alone'):
                row['alone'] = True
            if r.get('route'):
"""
assert code.count(old) == 1
code = code.replace(old, new)
old = """        if routes:
            vals = set(routes.values())
            if len(vals) != 1:
                self.problems.append(f'{u.label}: routes pay {routes}')
                return None, 0
            total += vals.pop()
"""
new = """        if routes:
            alone = {name for name in routes if all(r.get('alone') for r in out if r.get('route') == name)}
            vals = {value for name, value in routes.items() if name not in alone}
            allowed = REVIEWED_LIVE_ALONE_ROUTES.get((self.year, self.level, u.label), {}) if not self.deferred else {}
            valid_partial = (not alone or (len(vals) == 1 and all(
                name in allowed and routes[name] == allowed[name] and 0 < routes[name] < next(iter(vals))
                for name in alone)))
            if len(vals) != 1 or not valid_partial:
                self.problems.append(f'{u.label}: routes pay {routes}')
                return None, 0
            total += vals.pop()
"""
assert code.count(old) == 1
code = code.replace(old, new)
sys.path.insert(0, str(reader.parent))
module = types.ModuleType('pc_live_alternative_trial')
module.__file__ = str(reader)
exec(compile(code, str(reader), 'exec'), module.__dict__)
base = {c['id']: c for c in read(R / 'scripts/markbank/authored/physics-and-chemistry.json')
        if c['year'] in (2025, 2026)}
assert len(base) == 640
expected = copy.deepcopy(base)
overrides = {}
for cid, spec in plan['cards'].items():
    assert base[cid]['rows'] == evidence[cid]['currentRows']
    assert base[cid]['totalMarks'] == spec['unchangedTotal']
    expected[cid]['rows'] = copy.deepcopy(spec['expectedRows'])
    delta = {'rows': copy.deepcopy(spec['rowsRecipe'])}
    overrides.setdefault(f"{spec['year']}-{spec['level']}", {})[spec['label']] = delta
    module.ledger_for(spec['year'], spec['level']).LEDGER.setdefault(spec['label'], {}).update(delta)
def no_write(*args, **kwargs):
    raise AssertionError('The alternative-award trial cannot write production data')
module.Sitting.write = no_write
def cached(self, card, spec, which):
    fields = ['figureKey'] if which == 'solution' else ['questionFigureKey', 'questionFigureIncludesPrompt', 'labelKey']
    for field in fields:
        if field in base[card['id']]:
            card[field] = copy.deepcopy(base[card['id']][field])
module.Sitting._figure = cached
actual, censuses = {}, {}
for year, level in [(2025, 'hl'), (2025, 'ol'), (2026, 'hl'), (2026, 'ol')]:
    s = module.Sitting(year, level)
    leaves, missing, bad = s.check_census()
    actual.update({c['id']: c for c in s.cards})
    censuses[f'{year}-{level}'] = {'cards': len(s.cards), 'coveredParts': len(leaves),
                                 'missing': missing, 'badTotals': bad, 'problems': s.problems}
report = {'status': 'Diagnostic', 'planSha256': sha(O / 'live-precaution-awards-plan.json'),
    'readerBaseSha256': sha(reader), 'cards': len(actual), 'censuses': censuses,
    'added': sorted(actual.keys() - expected.keys()), 'missingCards': sorted(expected.keys() - actual.keys()),
    'differences': {cid: {'expected': expected[cid], 'actual': actual.get(cid)} for cid in expected if expected[cid] != actual.get(cid)},
    'ledgerOverrides': overrides, 'changedCards': sorted(plan['cards']),
    'limits': 'Canonical in-memory trial only;639 unrelated cards,all identities/totals must remain exact. Rebase precise guards onto final reader retaining deferred/titration/scalar support. Actual scorer, compiled-deck and app acceptance remain required.'}
out = O / 'live-precaution-awards-trial.json'
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
assert actual == expected, 'Inspect live-precaution-awards-trial.json differences'
assert all(not c['missing'] and not c['badTotals'] and not c['problems'] for c in censuses.values())
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
report['status'] = 'Canonical in-memory trial accepted;1 exact award repair;639 other cards and all totals unchanged'
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
(O / 'live-precaution-awards-cards.json').write_text(json.dumps({cid: actual[cid] for cid in sorted(plan['cards'])}, ensure_ascii=False, indent=2) + '\n')
(O / 'reader-live-precaution-awards.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True), code.splitlines(True),
    fromfile='a/scripts/markbank/authoring/pc_all.py', tofile='b/scripts/markbank/authoring/pc_all.py')))
print(json.dumps({k: report[k] for k in ['status', 'cards', 'censuses']}))
