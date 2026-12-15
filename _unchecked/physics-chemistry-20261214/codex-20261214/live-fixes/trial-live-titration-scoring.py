"""Source-bound in-memory trial for two published partial awards. OUT only.

Run through heavy.sh. Rebase the resulting subject-reader clauses onto the final
post-deferred reader; never replace that reader with this preview-based copy.
"""
import copy
import difflib
import hashlib
import json
import shutil
import subprocess
import sys
import types
from pathlib import Path
import fitz

O = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/pc-live-preview-20261215')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert shutil.disk_usage(R).free >= 8 * 1024**3
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
proof = json.loads((O / 'live-scoring-findings.json').read_text())
assert proof['status'].startswith('Original scheme page18 personally inspected')
assert sha(Path(proof['sourcePdf'])) == proof['sourceSha256']
assert sha(Path(proof['sourceImage']['path'])) == proof['sourceImage']['sha256']
with fitz.open(proof['sourcePdf']) as document:
    formula_rule = document[17].get_text('text', clip=fitz.Rect(198, 156, 484, 173)).strip()
assert formula_rule == '[award 4 marks for formula if not other marks awarded]'

reader = R / 'scripts/markbank/authoring/pc_all.py'
original = reader.read_text()
code = original
old = """            if not (scheme and scheme.year == 2013 and scheme.level == 'hl'
                    and not scheme.deferred and home.label == 'Q9(e)' and kind in ('pt', 'crit')):
                raise ValueError(f'{home.label}: explicit partial awards require the reviewed 2013 Higher Q9(e) source')
"""
new = """            if not (scheme and not scheme.deferred and (
                    (scheme.year == 2013 and scheme.level == 'hl' and home.label == 'Q9(e)' and kind in ('pt', 'crit'))
                    or (scheme.year == 2025 and scheme.level == 'ol'
                        and home.label in ('Q10(c)(iii)', 'Q10(c)(iv)') and kind in ('pt', 'crit', 'region')))):
                raise ValueError(f'{home.label}: explicit partial awards require a reviewed source')
"""
assert code.count(old) == 1
code = code.replace(old, new)
old = """            rows[-1]['permittedMarks'] = permitted
    return rows
"""
new = """            rows[-1]['permittedMarks'] = permitted
        if opts.get('alone'):
            if not (scheme and not scheme.deferred and scheme.year == 2025 and scheme.level == 'ol'
                    and home.label == 'Q10(c)(iii)' and opts.get('route')):
                raise ValueError(f'{home.label}: formula-only credit requires the reviewed 2025 Ordinary source')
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
            valid_partial = (not alone or (not self.deferred and self.year == 2025 and self.level == 'ol'
                             and u.label == 'Q10(c)(iii)' and len(vals) == 1
                             and all(0 < routes[name] < next(iter(vals)) for name in alone)))
            if len(vals) != 1 or not valid_partial:
                self.problems.append(f'{u.label}: routes pay {routes}')
                return None, 0
            total += vals.pop()
"""
assert code.count(old) == 1
code = code.replace(old, new)

sys.path.insert(0, str(reader.parent))
module = types.ModuleType('pc_titration_scoring_trial')
module.__file__ = str(reader)
exec(compile(code, str(reader), 'exec'), module.__dict__)
base = {c['id']: c for c in json.loads((R / 'scripts/markbank/authored/physics-and-chemistry.json').read_text())
        if c['year'] == 2025 and c['level'] == 'ordinary'}
ledger = module.ledger_for(2025, 'ol')
rows = copy.deepcopy(ledger.LEDGER['Q10(c)(iii)']['rows'])
source_note = ('The paper assigns 0.18 M to hydrochloric acid, while the scheme places M with 19.4 '
               'and 0.18 with 25 in its substitution. The printed substitution and 0.23 M result are retained here.')
for index, value in enumerate(rows):
    row = list(value)
    if not isinstance(row[-1], dict):
        row.append({})
    row[-1]['route'] = 'worked calculation'
    if index == 0:
        row[-1]['note'] = source_note
    rows[index] = row
assert len(rows) == 3
rows.append(['region', 18, [[198, 156, 484, 173]], 4,
             {'route': 'formula only', 'alone': True, 'permittedMarks': [0, 4]}])
partial = copy.deepcopy(ledger.LEDGER['Q10(c)(iv)']['rows'])
assert len(partial) == 1
partial[0] = list(partial[0])
assert isinstance(partial[0][-1], dict)
partial[0][-1]['permittedMarks'] = [0, 3, 6]
overrides = {'Q10(c)(iii)': {'rows': rows}, 'Q10(c)(iv)': {'rows': partial, 'picture': False}}
for label, delta in overrides.items():
    ledger.LEDGER[label].update(copy.deepcopy(delta))

def no_write(*args, **kwargs):
    raise AssertionError('The scoring trial never writes a release.')
module.Sitting.write = no_write
def cached(self, card, spec, which):
    fields = ['figureKey'] if which == 'solution' else ['questionFigureKey', 'questionFigureIncludesPrompt', 'labelKey']
    for field in fields:
        if field in base[card['id']]:
            card[field] = copy.deepcopy(base[card['id']][field])
module.Sitting._figure = cached
s = module.Sitting(2025, 'ol')
leaves, missing, bad = s.check_census()
actual = {c['id']: c for c in s.cards}
expected = copy.deepcopy(base)
first = expected['pc-2025-ol-q10-c-iii']
for row in first['rows']:
    row['route'] = 'worked calculation'
first['rows'][0]['contextNote'] = source_note
first['rows'].append({'id': 'r4', 'kind': 'criterion', 'verbatim': formula_rule, 'marks': 4,
                      'permittedMarks': [0, 4], 'alone': True, 'route': 'formula only'})
second = expected['pc-2025-ol-q10-c-iv']
second.pop('sourceMaterial')
second['rows'][0].update(kind='criterion', permittedMarks=[0, 3, 6])
differences = {cid: {'expected': c, 'actual': actual.get(cid)} for cid, c in expected.items() if c != actual.get(cid)}
report = {'status': 'Diagnostic', 'cards': len(actual), 'coveredParts': len(leaves),
          'added': sorted(actual.keys() - expected.keys()), 'missingCards': sorted(expected.keys() - actual.keys()),
          'differences': differences, 'censusMissing': missing, 'badTotals': bad, 'problems': s.problems,
          'ledgerOverrides': overrides, 'sourcePdfSha256': proof['sourceSha256'],
          'sourceImageSha256': proof['sourceImage']['sha256'], 'readerBaseSha256': sha(reader),
          'limits': 'In-memory authoring only; actual scorer tests and revised app controls remain required. Rebase the reviewed 2025 gates onto post-deferred controls; do not overwrite that reader or broaden its source gates.'}
p = O / 'live-titration-scoring-trial.json'
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
assert actual == expected and not missing and not bad and not s.problems
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=R, text=True).strip()
changed = ['pc-2025-ol-q10-c-iii', 'pc-2025-ol-q10-c-iv']
for cid in changed:
    for field in ('id', 'conceptId', 'questionText', 'totalMarks', 'tariffModel', 'year', 'level'):
        assert actual[cid][field] == base[cid][field], (cid, field)
(O / 'live-titration-scoring-cards.json').write_text(json.dumps({cid: actual[cid] for cid in changed}, ensure_ascii=False, indent=2) + '\n')
(O / 'reader-live-titration-controls.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True), code.splitlines(True),
    fromfile='a/scripts/markbank/authoring/pc_all.py', tofile='b/scripts/markbank/authoring/pc_all.py')))
report.update(status='Canonical in-memory source/scoring trial accepted; two cards only; final scorer/app/release gates owed',
              otherCardsExact=145, identityAndTotalsUnchanged=True)
p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: report[k] for k in ['status', 'cards', 'coveredParts', 'otherCardsExact', 'identityAndTotalsUnchanged']}))
