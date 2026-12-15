"""Build the next isolated source/scoring preview after the first capture finishes.

Run via heavy.sh. This worktree and its commits must never be merged. Four
booklet bindings and shared conditional-cap work stay outside this preview.
Final release must rebase the small accepted changes onto its current reader.
"""
import copy
import difflib
import hashlib
import json
import os
import pprint
import re
import shutil
import subprocess
import sys
from pathlib import Path

O = Path(__file__).parent
R = Path(json.loads((O / 'isolated-preview.json').read_text())['root'])
RECOVERY = '--recover-scheme-proof' in sys.argv
S = O / ('next-preview-generation-v2' if RECOVERY else 'next-preview-generation')
C = O.parent / 'live-cut-review'
BASE = '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
write = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n')
g = lambda *args: subprocess.check_output(['git', *args], cwd=R, text=True).strip()
assert R.name == 'pc-live-preview-20261215'
assert g('branch', '--show-current') == 'wip/pc-live-preview-20261215'
assert g('rev-parse', 'HEAD') == BASE
os.chdir(R)

def resource_guard():
    assert shutil.disk_usage(R).free >= 8 * 1024**3
    battery = subprocess.check_output(['pmset', '-g', 'batt'], text=True)
    charge = re.search(r'(\d+)%', battery)
    assert 'AC Power' in battery or (charge and int(charge.group(1)) >= 30)

resource_guard()
chunks = read(O / 'preview-generation/capture-chunks.json')
assert len(chunks) == 18
for i, ids in enumerate(chunks):
    done = read(O / 'preview-generation' / f'capture-group-{i:02}.done.json')
    assert done['cards'] == ids and done['group'] == i
pairs = read(O / 'app-review/pairs.json')
assert len(pairs) == 274
assert all(row.get('finding') and row['status'] != 'Personal visual inspection owed' for row in pairs.values())

trial = read(O / 'combined-live-repairs-trial.json')
assert trial['status'].startswith('Combined canonical in-memory trial accepted')
assert not trial['differences'] and not trial['added'] and not trial['missingCards']
for name, digest in trial['inputs'].items():
    assert sha(O / name) == digest, ('Stale combined trial', name)
reader_path = O / 'pc_all-combined-live-trial.py'
assert sha(reader_path) == trial['generatedReaderSha256']
composition = read(O / 'next-source-composition.json')
assert composition['sourceStacks'] == len(read(C / 'app-refinements-source-accepted.json'))
for name, digest in composition['outputs'].items():
    assert sha(O / name) == digest
assert composition['sourceStacks'] >= 65

S.mkdir(exist_ok=True)
bound_names = ['combined-live-repairs-trial.json', 'combined-live-repairs-cards.json',
               'combined-live-repairs-ledger-overrides.json', 'pc_all-combined-live-trial.py',
               'app-refined-page-choices.json', 'live-final-picture-removals.json',
               'next-source-composition.json', 'physicsChemistryLiveAwards.test.ts',
               'physicsChemistry2025TitrationAwards.test.ts']
inputs = {name: sha(O / name) for name in bound_names}
if RECOVERY:
    recovery = read(O / 'scheme-proof-recovery.json')
    inputs['scheme-proof-recovery.json'] = sha(O / 'scheme-proof-recovery.json')

def initial_state_guard():
    if RECOVERY:
        patch = subprocess.check_output(['git', 'diff', '--binary', 'HEAD'], cwd=R)
        assert hashlib.sha256(patch).hexdigest() == recovery['startingTrackedDiffSha256']
        assert all(sha(R / path) == digest for path, digest in recovery['startingFileHashes'].items())
    else:
        assert not g('diff', '--name-only', 'HEAD'), 'Preview must start clean'

if (S / 'inputs.json').exists():
    assert read(S / 'inputs.json') == inputs, 'Inputs changed; retain this run and use a new reviewed generation directory'
else:
    initial_state_guard()
    write(S / 'inputs.json', inputs)

def run(name, args):
    resource_guard()
    marker = S / (name + '.done.json')
    if marker.exists():
        assert read(marker)['inputs'] == inputs
        return
    print('Starting', name, flush=True)
    with (S / (name + '.log')).open('w') as stream:
        subprocess.run(args, cwd=R, stdout=stream, stderr=subprocess.STDOUT, check=True)
    write(marker, {'command': args, 'inputs': inputs, 'logSha256': sha(S / (name + '.log'))})

booklet_ids = set(read(O / 'booklet-card-deltas-proposed.json')['cards'])
assert len(booklet_ids) == 4
auth = 'scripts/markbank/authored/physics-and-chemistry.json'
base_cards = {c['id']: c for c in json.loads(g('show', BASE + ':' + auth))}
live_expected = read(O / 'combined-live-repairs-cards.json')
assert len(live_expected) == 640
for cid in booklet_ids:
    assert 'additionalSourceMaterials' in live_expected[cid]
    live_expected[cid].pop('additionalSourceMaterials')
    if 'additionalSourceMaterials' in base_cards[cid]:
        live_expected[cid]['additionalSourceMaterials'] = copy.deepcopy(base_cards[cid]['additionalSourceMaterials'])
expected = {**base_cards, **live_expected}

if not (S / 'patches.done.json').exists():
    initial_state_guard()
    overrides = read(O / 'combined-live-repairs-ledger-overrides.json')
    for spec in overrides.get('2026-ol', {}).values():
        spec.pop('referenceMaterials', None)
    replacements = {'scripts/markbank/authoring/pc_all.py': reader_path.read_text()}
    for sitting, changes in ([] if RECOVERY else overrides.items()):
        relative = 'scripts/markbank/authoring/pc_' + sitting.replace('-', '_') + '.py'
        original = (R / relative).read_text()
        added = '\n# Isolated reviewed source/scoring preview; never merge this preview branch.\n'
        for label, delta in sorted(changes.items()):
            if delta:
                added += f'LEDGER.setdefault({label!r}, {{}}).update(' + pprint.pformat(delta, width=100, sort_dicts=False) + ')\n'
        replacements[relative] = original + added
    patch = []
    for relative, after in replacements.items():
        compile(after, str(R / relative), 'exec')
        before = (R / relative).read_text()
        patch.extend(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                         fromfile='a/' + relative, tofile='b/' + relative))
    patch_path = S / 'isolated-authoring.patch'
    patch_path.write_text(''.join(patch))
    subprocess.run(['git', 'apply', '--check', str(patch_path)], cwd=R, check=True)
    subprocess.run(['git', 'apply', str(patch_path)], cwd=R, check=True)
    write(S / 'patches.done.json', {'inputs': inputs, 'patchSha256': sha(patch_path),
                                  'purpose': 'This exact preview only; rebase small changes for release'})

for year in [2025, 2026]:
    for level in ['hl', 'ol']:
        if RECOVERY and (year, level) != (2025, 'ol'):
            # The only reader change adds the two source-read table-cell strings
            # to 2025OL's scheme proof. Other successful writers are retained;
            # every actual authored card is still compared below.
            prior = O / 'next-preview-generation' / f'writer-{year}-{level}.done.json'
            assert sha(prior) == recovery['retainedWriterProofs'][prior.name]
            continue
        run(f'writer-{year}-{level}', [sys.executable, 'scripts/markbank/authoring/pc_all.py', str(year), level, '--write'])
actual = {c['id']: c for c in read(R / auth)}
assert actual == expected and len(actual) == 4209, 'Fresh writer differs from accepted combined trial'
assert all(actual[cid] == card for cid, card in base_cards.items() if card['year'] not in (2025, 2026))
manifest = read(R / 'components/MarkBank/figures-physics-and-chemistry.json')
formula = read(O / 'formula-figure-review/receipt.json')['pc-2025-ol-q2-a-iv']
reaction = read(C / 'app-refinements-q11-review/question-figure-receipt.json')
for cid, digest in [('pc-2025-ol-q2-a-iv', formula['imageSha256'])] + [(cid, reaction['imageSha256']) for cid in reaction['cards']]:
    figure = manifest[actual[cid]['questionFigureKey']]
    assert sha(R / 'public' / figure['src'].lstrip('/')) == digest, ('Regenerated source figure mismatch', cid)
run('deck', ['node', 'scripts/markbank/build-deck.mjs', auth])
assert re.search(r'built 4209 cards, dropped 0\b', (S / 'deck.log').read_text()), 'Deck omitted an authored card'
js = "import {pathToFileURL} from 'node:url'; const ids=[]; for(const p of process.argv.slice(1)) ids.push(...(await import(pathToFileURL(p).href)).CARDS.map(c=>c.id)); process.stdout.write(JSON.stringify(ids));"
decks = [R / f'components/MarkBank/cards/physics-and-chemistry/{level}.ts' for level in ['higher', 'ordinary']]
deck_ids = json.loads(subprocess.check_output(['node', '--experimental-strip-types', '--input-type=module', '-e', js, *map(str, decks)], cwd=R, text=True))
assert len(deck_ids) == len(set(deck_ids)) == 4209 and set(deck_ids) == set(actual)
write(S / 'deck-preservation.json', {'cards': 4209, 'dropped': 0, 'allAuthoredIdsPresent': True, 'inputs': inputs})

if not (S / 'choices.done.json').exists():
    path = R / 'scripts/markbank/pictures/page-choices.json'
    choices = read(path)
    refinements = read(O / 'app-refined-page-choices.json')
    removals = read(O / 'live-final-picture-removals.json')
    assert not set(refinements) & set(removals)
    choices.update(refinements)
    for cid in removals:
        choices.pop(cid, None)
    # This retained formula PNG is the only source question figure that replaces
    # a cut stack. The former masked2026Q12figure was withdrawn in source review.
    choices.pop('pc-2025-ol-q2-a-iv', None)
    write(path, choices)
    write(S / 'choices.done.json', {'inputs': inputs, 'sha256': sha(path),
                                   'refinements': len(refinements), 'removals': len(removals)})
run('pictures', [sys.executable, 'scripts/markbank/pictures/build.py', '--subject', 'physics-and-chemistry',
                 '--jobs', '1', '--report', str(S / 'picture-report.json')])
run('picture-verify', [sys.executable, 'scripts/markbank/pictures/verify.py'])

def expanded(cuts):
    return {cid: {'printedWords': cid in cuts.get('printedWords', []),
                  'entries': [[entry[0], [cuts['cuts'][i] for i in entry[1]],
                               {page: cuts['previews'][i] for page, i in entry[2].items()} if len(entry) > 2 else {}]
                              for entry in entries]}
            for cid, entries in cuts['cards'].items()}

cut_path = 'components/MarkBank/cards/pictures/physics-and-chemistry.json'
before_cuts = expanded(json.loads(g('show', BASE + ':' + cut_path)))
after_cuts = expanded(read(R / cut_path))
source_targets = set(read(O / 'app-refined-page-choices.json')) | set(read(O / 'live-final-picture-removals.json'))
source_targets.update(reaction['cards'])
source_targets.add('pc-2025-ol-q2-a-iv')
unexpected = [cid for cid in set(before_cuts) | set(after_cuts)
              if cid not in source_targets and before_cuts.get(cid) != after_cuts.get(cid)]
write(S / 'cut-comparison.json', {'unexpectedChanges': unexpected, 'allowedSourceTargets': sorted(source_targets)})
assert not unexpected, 'Unrelated source cuts changed'
for name, digest in read(O / 'app-review/preview-content-bindings.json')['uiFileHashes'].items():
    assert sha(R / name) == digest, ('Unexpected shared UI change', name)

tests = ['physicsChemistryLiveAwards.test.ts', 'physicsChemistry2025TitrationAwards.test.ts']
for name in tests:
    destination = R / 'test' / name
    if destination.exists():
        assert destination.read_bytes() == (O / name).read_bytes()
    else:
        destination.write_bytes((O / name).read_bytes())
run('compiled-awards', ['node_modules/.bin/vitest', 'run', *['test/' + n for n in tests],
                       '--maxWorkers=1'])
paths = [auth, 'components/MarkBank/cards/physics-and-chemistry/higher.ts',
         'components/MarkBank/cards/physics-and-chemistry/ordinary.ts',
         'components/MarkBank/cards/pictures/physics-and-chemistry.json',
         'components/MarkBank/figures-physics-and-chemistry.json',
         'examiner-reports/physics-and-chemistry/schemes/2025-ol.md']
write(S / 'generation-complete.json', {'purpose': 'Isolated app preview only; NEVER MERGE',
      'baseCommit': BASE, 'cards': len(actual), 'liveCards': 640,
      'changedFromPreviousPreview': sum(actual[cid] != card for cid, card in base_cards.items()),
      'sourceHashes': {p: sha(R / p) for p in paths}, 'inputs': inputs,
      'excludedBookletBindings': sorted(booklet_ids),
      'limits': 'Conditional caps, filing, four booklet views and final release/main integration remain. Actual source/control views and a separate explicit review commit are still owed.'})
print('Fresh isolated preview generated and compiled awards checked; app/release gates remain.', flush=True)
