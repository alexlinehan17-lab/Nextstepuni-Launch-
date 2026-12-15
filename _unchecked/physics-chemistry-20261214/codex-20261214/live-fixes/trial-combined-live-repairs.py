"""Compose accepted source/scoring work in memory. Never write production files.

This does not settle filing, whole-card caps, booklet cutter or app/release gates.
Its source baseline is the current PR6 reader; the future release must rebase the
result onto the final post-PR7/deferred reader and repeat its differential check.
"""
import ast
import copy
import difflib
import hashlib
import json
import pprint
import re
import shutil
import subprocess
import sys
import types
from pathlib import Path

O = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
D = O.parent / 'deferred'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
write = lambda p, value: p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
assert shutil.disk_usage(O).free >= 8 * 1024**3
reader = R / 'scripts/markbank/authoring/pc_all.py'
original = reader.read_text()
initial_tree = subprocess.check_output(['git', 'write-tree'], cwd=R, text=True).strip()
inputs = {}

def bound(name):
    path = O / name
    inputs[name] = sha(path)
    return read(path)

def apply_exact_patch(code, path):
    """Use complete hunk context, requiring exactly one original occurrence."""
    lines = path.read_text().splitlines(True)
    i = 0
    while i < len(lines):
        if not lines[i].startswith('@@ '):
            i += 1
            continue
        i += 1
        before, after = [], []
        while i < len(lines) and not lines[i].startswith('@@ '):
            line = lines[i]
            if line.startswith(' '):
                before.append(line[1:]); after.append(line[1:])
            elif line.startswith('-'):
                before.append(line[1:])
            elif line.startswith('+'):
                after.append(line[1:])
            elif not line.startswith('\\'):
                raise AssertionError(('Unexpected patch line', path, line))
            i += 1
        old, new = ''.join(before), ''.join(after)
        assert code.count(old) == 1, (path, old[:150])
        code = code.replace(old, new)
    return code

# Extract the five exact previously reviewed deferred edits without importing
# load_trial.py: calling it would rewrite its preserved deferred-controls.patch.
tree = ast.parse((D / 'load_trial.py').read_text())
function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'load')
pairs, old = [], None
for node in function.body:
    if not isinstance(node, ast.Assign) or len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
        continue
    name = node.targets[0].id
    if name not in ('old', 'new'):
        continue
    value = ast.literal_eval(node.value)
    if name == 'old':
        old = value
    else:
        assert old is not None
        pairs.append((old, value)); old = None
assert len(pairs) == 5
code = original
for old, new in pairs:
    assert code.count(old) == 1
    code = code.replace(old, new)
for name in ['reader-live-repairs.patch', 'reader-booklet-attachment.patch']:
    inputs[name] = sha(O / name)
    code = apply_exact_patch(code, O / name)

# The two restored multiline table cells must also reach the generated scheme
# proof. The first compiled-deck test caught their omission from that proof.
# Extend only the personally source-reviewed 2025 Ordinary Q12(b)(i) menu.
old_join = """                if r.get('joined') and self.year <= 2022:
                    self.md_extra.extend(opts)
"""
new_join = """                if r.get('joined') and (self.year <= 2022 or (
                        self.year == 2025 and self.level == 'ol' and not self.deferred
                        and u.label == 'Q12(b)(i)' and i == 1)):
                    self.md_extra.extend(opts)
"""
assert code.count(old_join) == 1
code = code.replace(old_join, new_join)

source = bound('live-final-ledger-overrides.json')
expected = {c['id']: c for c in bound('live-final-expected-cards.json')}
assert len(expected) == 640
overrides = copy.deepcopy(source)
scoring_ids = set()
for stem in ['live-scalar-awards', 'live-alternative-awards', 'live-precaution-awards', 'live-titration-scoring']:
    result = bound(stem + '-trial.json')
    assert 'accepted' in result['status'].lower() and not result['differences']
    cards = bound(stem + '-cards.json')
    assert not scoring_ids.intersection(cards)
    scoring_ids.update(cards)
    for cid, card in cards.items():
        assert card['totalMarks'] == expected[cid]['totalMarks']
        expected[cid]['rows'] = copy.deepcopy(card['rows'])
    deltas = result['ledgerOverrides']
    if stem == 'live-titration-scoring':
        deltas = {'2025-ol': deltas}
    for sitting, changes in deltas.items():
        for label, delta in changes.items():
            dest = overrides.setdefault(sitting, {}).setdefault(label, {})
            for key, value in delta.items():
                assert key == 'rows' or (key in dest and dest[key] == value), (sitting, label, key)
                dest[key] = copy.deepcopy(value)
assert len(scoring_ids) == 75
matching = bound('app-matching-table-rows-trial.json')
assert 'accepted' in matching['status'].lower() and not matching['differences']
card = bound('app-matching-table-card.json')
expected[card['id']]['rows'] = copy.deepcopy(card['rows'])
for label, delta in matching['ledgerOverrides'].items():
    overrides.setdefault('2025-ol', {}).setdefault(label, {}).update(copy.deepcopy(delta))

# Exact live row/recipe/award whitelists compose all four accepted trial sets.
# Existing 2013 Q9 and 2022 deferred guards keep their reviewed semantics.
awards, alone = {}, {}
for sitting, changes in overrides.items():
    year, level = sitting.split('-')
    for label, delta in changes.items():
        for index, recipe in enumerate(delta.get('rows', []), 1):
            options = recipe[-1] if isinstance(recipe[-1], dict) else {}
            if 'permittedMarks' in options:
                awards[int(year), level, label, index, recipe[0]] = options['permittedMarks']
            if options.get('alone'):
                alone.setdefault((int(year), level, label), {})[options['route']] = options['permittedMarks'][-1]
assert len(awards) == 75 and sum(map(len, alone.values())) == 9
anchor = 'def ledger_rows(u, spec, units=None, scheme=None):\n'
constants = ('# Source-reviewed live awards, 15 December 2026: exact row and recipe only.\n'
             'REVIEWED_LIVE_ROW_AWARDS = ' + pprint.pformat(awards, width=100, sort_dicts=True) + '\n'
             'REVIEWED_LIVE_ALONE_ROUTES = ' + pprint.pformat(alone, width=100, sort_dicts=True) + '\n\n\n')
assert code.count(anchor) == 1
code = code.replace(anchor, constants + anchor)
old = pairs[0][1]
new = """            reviewed_live = (scheme and not scheme.deferred
                             and REVIEWED_LIVE_ROW_AWARDS.get((scheme.year, scheme.level, home.label, len(rows), kind))
                             == opts['permittedMarks'])
            if not (reviewed_live or (scheme and ((scheme.year == 2013 and scheme.level == 'hl'
                    and not scheme.deferred and home.label == 'Q9(e)' and kind in ('pt', 'crit'))
                    or (scheme.deferred and scheme.year == 2022 and kind != 'any')))):
                raise ValueError(f'{home.label}: explicit partial awards require a reviewed source')
"""
assert code.count(old) == 1
code = code.replace(old, new)
old = """            if not (scheme and scheme.deferred and scheme.year == 2022 and opts.get('route')):
                raise ValueError(f'{home.label}: a partial-only route requires the 2022 deferred source and a route')
"""
new = """            allowed = (REVIEWED_LIVE_ALONE_ROUTES.get((scheme.year, scheme.level, home.label), {})
                       if scheme and not scheme.deferred else {})
            reviewed_live = (opts.get('route') in allowed
                             and rows[-1].get('marks') == allowed[opts['route']]
                             and rows[-1].get('permittedMarks') == [0, allowed[opts['route']]])
            if not (reviewed_live or (scheme and scheme.deferred and scheme.year == 2022 and opts.get('route'))):
                raise ValueError(f'{home.label}: a partial-only route requires a reviewed source and a route')
"""
assert code.count(old) == 1
code = code.replace(old, new)
old = """            valid_partial = (not alone or (self.deferred and self.year == 2022 and len(vals) == 1
                             and all(0 < routes[name] < next(iter(vals)) for name in alone)))
"""
new = """            allowed = REVIEWED_LIVE_ALONE_ROUTES.get((self.year, self.level, u.label), {}) if not self.deferred else {}
            valid_partial = (not alone or (len(vals) == 1
                             and all(0 < routes[name] < next(iter(vals)) for name in alone)
                             and ((self.deferred and self.year == 2022)
                                  or all(name in allowed and routes[name] == allowed[name] for name in alone))))
"""
assert code.count(old) == 1
code = code.replace(old, new)
compile(code, str(reader), 'exec')
sys.path[:0] = [str(D), str(reader.parent)]
import trial as deferred_source_trial
module = types.ModuleType('pc_combined_live_trial')
module.__file__ = str(reader)
exec(compile(code, str(reader), 'exec'), module.__dict__)
for sitting, changes in overrides.items():
    year, level = sitting.split('-')
    ledger = module.ledger_for(int(year), level)
    for label, delta in changes.items():
        ledger.LEDGER.setdefault(label, {}).update(copy.deepcopy(delta))

def no_write(*args, **kwargs):
    raise AssertionError('The combined trial cannot write production data')

module.Sitting.write = no_write
root_cards = read(R / 'scripts/markbank/authored/physics-and-chemistry.json')
regression = {c['id']: c for c in root_cards if c['year'] == 2013 and c['level'] == 'higher'}
deferred = {c['id']: c for c in read(D / 'review-cards-current.json')}
figure_cache = {**expected, **regression, **deferred}

def cached(self, card, spec, which):
    fields = ['figureKey'] if which == 'solution' else ['questionFigureKey', 'questionFigureIncludesPrompt', 'labelKey']
    for field in fields:
        if field in figure_cache[card['id']]:
            card[field] = copy.deepcopy(figure_cache[card['id']][field])

module.Sitting._figure = cached
actual, censuses = {}, {}
for year, level, is_deferred in [(2025, 'hl', False), (2025, 'ol', False),
                                 (2026, 'hl', False), (2026, 'ol', False),
                                 (2013, 'hl', False), (2022, 'hl', True)]:
    sitting = module.Sitting(year, level, deferred=is_deferred)
    leaves, missing, bad = sitting.check_census()
    key = f'{year}-{level}' + ('-deferred' if is_deferred else '')
    if (year, level, is_deferred) == (2025, 'ol', False):
        matching_options = expected['pc-2025-ol-q12-b-i']['rows'][0]['group']['options']
        assert len(matching_options) == 7 and all(option in sitting.md_extra for option in matching_options)
    actual.update({c['id']: c for c in sitting.cards})
    censuses[key] = {'cards': len(sitting.cards), 'coveredParts': len(leaves),
                     'missing': missing, 'badTotals': bad, 'problems': sitting.problems}
all_expected = {**expected, **regression, **deferred}
report = {'status': 'Diagnostic', 'readerBaseSha256': sha(reader), 'inputs': inputs,
          'generatedReaderSha256': hashlib.sha256(code.encode()).hexdigest(),
          'trialScriptSha256': sha(Path(__file__)),
          'cards': len(actual), 'liveCards': len(expected), 'scoringControlCards': len(scoring_ids),
          'matchingTextCards': 1, 'regression2013Cards': len(regression), 'deferredCards': len(deferred),
          'censuses': censuses, 'added': sorted(actual.keys() - all_expected.keys()),
          'missingCards': sorted(all_expected.keys() - actual.keys()),
          'differences': {cid: {'expected': card, 'actual': actual.get(cid)}
                          for cid, card in all_expected.items() if card != actual.get(cid)},
          'limits': 'In-memory composition only. Figures reuse reviewed metadata, not regenerated PNGs. Whole-card caps and two graph-rule interpretations remain pending with shared owner. Final filing, booklet cutter, compiled deck, revised app views and release gates remain.'}
write(O / 'combined-live-repairs-trial.json', report)
assert actual == all_expected, 'Inspect combined-live-repairs-trial.json'
assert all(not c['missing'] and not c['badTotals'] and not c['problems'] for c in censuses.values())
assert sha(reader) == report['readerBaseSha256']
assert subprocess.check_output(['git', 'write-tree'], cwd=R, text=True).strip() == initial_tree
report['status'] = 'Combined canonical in-memory trial accepted; source/scoring compose; 2013 and deferred cards exact'
write(O / 'combined-live-repairs-trial.json', report)
write(O / 'combined-live-repairs-cards.json', expected)
write(O / 'combined-live-repairs-ledger-overrides.json', overrides)
(O / 'pc_all-combined-live-trial.py').write_text(code)
(O / 'reader-combined-live-trial.patch').write_text(''.join(difflib.unified_diff(
    original.splitlines(True), code.splitlines(True), fromfile='a/scripts/markbank/authoring/pc_all.py',
    tofile='b/scripts/markbank/authoring/pc_all.py')))
print(json.dumps({key: report[key] for key in ['status', 'cards', 'liveCards', 'scoringControlCards',
                                            'regression2013Cards', 'deferredCards', 'censuses']}))
