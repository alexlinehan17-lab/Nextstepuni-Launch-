"""Check fixed real exports and a labelled prospective union of submitted tasks."""
from copy import deepcopy
from pathlib import Path
import datetime
import hashlib
import json
import re
import subprocess

from check_russian_reviewed_tasks import check

root = Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119')
packet = Path(__file__).resolve().parent
out = packet / 'submitted-final-batches'
out.mkdir(exist_ok=True)
pins = {
    'base-main': 'a7ff7d6b1eb90b0247e5a1313cfbcce2dae5dcf8',
    'batch6': '4368ac1b6b10d24523ced435c378d16f0e2844f8',
    'batch7': 'a2fcfca015c8461a672245ae12e104b20488b9e0',
    'batch8': 'a58ac986e63d852eaae6ce4b60c6d28dec88c633',
    'batch9': '43f3ddf3e1ba5203e4eecf99be056856f55e3f35',
}
binding_raw = (packet / 'task-bindings.json').read_bytes()
bindings = json.loads(binding_raw)
amendment_raw = (packet.parent / 'batch9/source-task-binding-amendment.json').read_bytes()
amendment = json.loads(amendment_raw)
assert hashlib.sha256(binding_raw).hexdigest() == amendment['originalIndexSha256']
amended = deepcopy(bindings['tasks'])
matching = [i for i, task in enumerate(amended) if task['id'] == amendment['before']['id']]
assert len(matching) == 1 and amended[matching[0]] == amendment['before']
amended[matching[0]] = amendment['after']
before_expected, after_expected = deepcopy(amendment['before']), deepcopy(amendment['after'])
before_expected['expected'].pop('questionText')
after_expected['expected'].pop('questionText')
assert before_expected == after_expected
assert amendment['after']['expected']['questionText'] == amendment['before']['expected']['questionText'].replace('\uf0d8', '➢')

def write(name, value):
    (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

captures, results = {}, {}
for label, pin in pins.items():
    power = subprocess.check_output(['pmset', '-g', 'batt'], text=True)
    charge = re.search(r'(\d+)%', power)
    assert 'AC Power' in power or (charge and int(charge[1]) > 25), power
    subprocess.run(['node', str(packet / 'capture-russian-cards.cjs'), str(root), pin, str(out / label)], check=True)
    cards = json.loads((out / label / 'cards.json').read_text())
    captures[label] = {c['id']: c for c in cards}
    assert len(captures[label]) == len(cards)
    result = check(cards, amended if label == 'batch9' else bindings['tasks'], bindings['sittings'])
    assert not result['orphans'] and not result['duplicates']
    write(label + '/result.json', result)
    results[label] = {k: result[k] for k in ['countedAsks', 'coveredAsks', 'openAsks', 'gapCards']}

base = captures['base-main']
combined = deepcopy(base)
applied = {}
for label in ['batch6', 'batch7', 'batch8', 'batch9']:
    cards = captures[label]
    assert set(base) <= set(cards), (label, 'lost original id')
    for cid, card in cards.items():
        if cid in base:
            assert card['conceptId'] == base[cid]['conceptId'], (label, cid)
        if base.get(cid) == card:
            continue
        if cid in applied:
            assert combined[cid] == card, (cid, 'conflicting submitted task fields')
        combined[cid] = card
        applied.setdefault(cid, []).append(label)
prospective = check(list(combined.values()), amended, bindings['sittings'])
assert prospective['coveredAsks'] == 560 and prospective['openAsks'] == 0
assert not prospective['orphans'] and not prospective['duplicates']
write('prospective-union-cards.json', list(combined.values()))
write('prospective-union-result.json', prospective)
write('explicit-font-binding-amendment.json', amendment)
write('summary.json', {
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'fixedPins': pins, 'actualExportResults': results,
    'originalBindingSha256': hashlib.sha256(binding_raw).hexdigest(),
    'fontAmendmentSha256': hashlib.sha256(amendment_raw).hexdigest(),
    'submittedChangedTaskFields': applied,
    'prospectiveUnion': {k: prospective[k] for k in ['countedAsks', 'coveredAsks', 'openAsks']},
    'prospectiveUnionIsMergedRuntime': False,
    'wholeSubjectCompletion': False,
    'scope': 'Thirteen older sittings and exact task identity/boundary fields only. The union is a read-only projection, not a merged, live, answer, heading, recording or scoring verification.',
})
print(json.dumps({'actual': results, 'prospectiveUnion': '560/560 source asks; not merged or live'}, indent=2), flush=True)
