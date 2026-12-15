"""Bind the committed isolated preview and prepare changed-source/control captures.

This compares actual generated data and assets. It never grants visual acceptance.
Unchanged printed-page dialogs need not be reopened for a scoring-only repair.
"""
import copy
import hashlib
import json
import subprocess
from pathlib import Path

O = Path(__file__).resolve().parent
R = Path(json.loads((O / 'isolated-preview.json').read_text())['root'])
S = O / 'next-preview-generation-v2'
BASE = '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
stable = lambda value: hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
write = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n')
g = lambda *a: subprocess.check_output(['git', *a], cwd=R, text=True).strip()
head = g('rev-parse', 'HEAD')
assert head != BASE and read(S / 'review-commit.json')['commit'] == head
assert not g('diff', '--name-only', 'HEAD')
generation = read(S / 'generation-complete.json')
for path, digest in generation['sourceHashes'].items():
    assert sha(R / path) == digest, path
ui = read(O / 'app-review/preview-content-bindings.json')['uiFileHashes']
assert all(sha(R / path) == digest for path, digest in ui.items())
js = "import {pathToFileURL} from 'node:url'; const cards=[]; for(const p of process.argv.slice(1)) cards.push(...(await import(pathToFileURL(p).href)).CARDS); process.stdout.write(JSON.stringify(cards));"
paths = [R / f'components/MarkBank/cards/physics-and-chemistry/{level}.ts' for level in ['higher', 'ordinary']]
result = subprocess.run(['node', '--experimental-strip-types', '--input-type=module', '-e', js, *map(str, paths)], cwd=R, capture_output=True, text=True, check=True)
cards = {c['id']: c for c in json.loads(result.stdout)}
old = read(O / 'app-review/preview-content-bindings.json')['cards']
cutpath = 'components/MarkBank/cards/pictures/physics-and-chemistry.json'
before = json.loads(g('show', BASE + ':' + cutpath))
after = read(R / cutpath)

def question(card, cuts, old_figures=None):
    payload = copy.deepcopy(card)
    # These fields render after reveal. Total marks and every other field stay bound.
    payload.pop('rows', None)
    payload.pop('figure', None)
    entries = []
    for entry in cuts['cards'].get(card['id'], []):
        entries.append({'source': entry[0], 'cuts': [cuts['cuts'][i] for i in entry[1]],
                        'previews': {page: cuts['previews'][i] for page, i in entry[2].items()} if len(entry) > 2 else {}})
    figures = {}
    if card.get('questionFigure', {}).get('src', '').startswith('/'):
        figures = (old_figures or {}).get('questionFigure') if old_figures is not None else {
            'src': card['questionFigure']['src'], 'sha256': sha(R / 'public' / card['questionFigure']['src'].lstrip('/'))}
    return {'card': payload, 'cuts': entries, 'printedWords': card['id'] in cuts.get('printedWords', []), 'questionFigure': figures}

scalar = read(O / 'scalar-app-interaction-cases.json')['cases']
control_ids = set(scalar)
for name in ['live-alternative-awards-cards.json', 'live-precaution-awards-cards.json', 'live-titration-scoring-cards.json']:
    control_ids.update(read(O / name))
control_ids.add('pc-2025-ol-q12-b-i')
sample_ids = {c['card'] for c in read(O.parent / 'capture-samples/PCLIVE.json')['cards']}
booklet = set(read(O / 'booklet-card-deltas-proposed.json')['cards'])
targets = (sample_ids | control_ids) - booklet
pairs = read(O / 'app-review/pairs.json')
tasks, bindings, reuse_candidates = {}, {}, {}
for cid in sorted(targets):
    assert cid in cards
    current = question(cards[cid], after)
    bindings[cid] = {'questionSha256': stable(current), 'question': current, 'generatedCardSha256': stable(cards[cid])}
    previous = question(old[cid]['generatedCard'], before, old[cid]['figures']) if cid in old else None
    same = previous is not None and current == previous
    previous_pairs = [pairs.get(package + '-' + cid) for package in ['PCLIVEPREVIEW', 'PCLIVEPREVIEWDARK']]
    accepted = same and all(p and p['status'].startswith('Accepted on actual preview') for p in previous_pairs)
    if accepted:
        reuse_candidates[cid] = {'questionSha256': stable(current), 'oldPairs': {p['package']: p['pairSha256'] for p in previous_pairs},
                                 'status': 'Exact question/asset/rendering match; recorded personal observations remain available, no new automatic visual acceptance'}
    if not accepted or cid in control_ids:
        prior_card = old[cid]['generatedCard'] if cid in old else {}
        source_fields = ['sourceMaterial', 'additionalSourceMaterials']
        open_page = bool(cards[cid].get('sourceMaterial') or cards[cid].get('additionalSourceMaterials')) and any(
            cards[cid].get(field) != prior_card.get(field) for field in source_fields)
        tasks[cid] = {'level': cards[cid]['level'], 'captureQuestion': not accepted,
                      'controls': 'scalar' if cid in scalar else 'route-or-table' if cid in control_ids else None,
                      'scalar': scalar.get(cid), 'questionSha256': stable(current),
                      'controlCard': {'totalMarks': cards[cid]['totalMarks'], 'rows': cards[cid]['rows']} if cid in control_ids else None,
                      'generatedCardSha256': stable(cards[cid]), 'openSourcePage': open_page,
                      'sourcePage': 'New or changed attachment: capture the opened original page.' if open_page else 'Attachment identity unchanged or absent; do not reopen for a scoring-only check.'}
chunks = [list(tasks)[i:i+8] for i in range(0, len(tasks), 8)]
plan = {'status': 'Prepared only; personal review and complex control interactions remain', 'commit': head,
        'generationSha256': sha(S / 'generation-complete.json'), 'uiFileHashes': ui,
        'tasks': tasks, 'chunks': chunks, 'bindings': bindings, 'reuseCandidates': reuse_candidates,
        'excludedBookletCards': sorted(booklet), 'scalarCasesSha256': sha(O / 'scalar-app-interaction-cases.json')}
destination = S / 'app-plan.json'
if destination.exists():
    assert read(destination) == plan, 'Do not silently replace a bound capture plan'
else:
    write(destination, plan)
print(json.dumps({'tasks': len(tasks), 'questionCaptures': sum(t['captureQuestion'] for t in tasks.values()),
                  'scalarCases': len(scalar), 'complexControlCards': sum(t['controls'] == 'route-or-table' for t in tasks.values()),
                  'exactQuestionReuseCandidates': len(reuse_candidates), 'groups': len(chunks)}))
