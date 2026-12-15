"""Compose personally accepted source refinements over the frozen40-stack baseline.

OUT only. Individual canonical trials and visual receipts are prerequisites;
this cannot grant final combined generation, app or release acceptance.
"""
import copy
import hashlib
import json
from pathlib import Path

O = Path(__file__).parent
C = O.parent / 'live-cut-review'
B = O / 'source-composition-40-baseline'
R = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
write = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n')
for name, digest in read(B / 'manifest.json').items():
    assert sha(B / name) == digest, name

# Canonical trials prove six exact stem changes and one source attachment.
# Never import full cards over other accepted source/scoring work.
batches = [
    ('thermal-nuclear-circuit', 'app-thermal-nuclear-circuit'),
    ('interference-titration-gas', 'app-interference-titration-gas'),
    ('glass-block', None),
    ('electrical-gas-table', 'app-electrical-gas-table'),
    ('reaction-equations', None),
]
inputs, amendments, field_changes = {}, {}, {}
for crop, authoring in batches:
    proposal = C / f'app-refinements-{crop}-proposed.json'
    receipt_path = C / f'app-refinements-{crop}-review/receipt.json'
    receipt = read(receipt_path)
    assert receipt['status'].startswith('Accepted original-source refinement')
    assert receipt['proposalSha256'] == sha(proposal)
    for name, digest in receipt['imageSha256'].items():
        assert sha(receipt_path.parent / name) == digest
    new = read(proposal)
    assert set(new) == set(receipt['cards']) and not set(new) & set(amendments)
    amendments.update(new)
    inputs[str(proposal.relative_to(O.parent))] = sha(proposal)
    inputs[str(receipt_path.relative_to(O.parent))] = sha(receipt_path)
    if authoring:
        trial = read(O / f'{authoring}-trial.json')
        assert 'accepted' in trial['status'].lower()
        assert all(not trial[k] for k in ['differences', 'added', 'missingCards', 'censusMissing', 'badTotals', 'problems'])
        proposed = read(O / f'{authoring}-proposed.json')
        cards = read(O / f'{authoring}-cards.json')
        assert set(cards) == set(proposed['before']) == set(trial['changedCards'])
        for cid, card in cards.items():
            old = proposed['before'][cid]
            fields = {k for k in set(old) | set(card) if old.get(k) != card.get(k)}
            assert fields == ({'sourceMaterial'} if cid == 'pc-2026-ol-q5-b-i' else {'stem'})
            assert cid not in field_changes
            field_changes[cid] = {key: (old.get(key), card[key]) for key in fields}
        for suffix in ['trial', 'proposed', 'cards']:
            name = f'{authoring}-{suffix}.json'
            inputs['live-fixes/' + name] = sha(O / name)
assert len(amendments) == 27 and len(field_changes) == 7
accepted = read(C / 'app-refinements-source-accepted.json')
assert len(accepted) == 67
assert all(accepted[cid] == value for cid, value in amendments.items())

original = {c['id']: c for c in read(R / 'scripts/markbank/authored/physics-and-chemistry.json')
            if c['year'] in (2025, 2026)}
assert len(original) == 640
outputs, counts = {}, {}
for name in ['app-refined-expected-live-cards.json', 'live-final-expected-cards.json']:
    cards = read(B / name)
    assert len(cards) == 640 and {c['id'] for c in cards} == set(original)
    for card in cards:
        cid = card['id']
        for key, (before, after) in field_changes.get(cid, {}).items():
            assert card.get(key) == before
            card[key] = copy.deepcopy(after)
        for key in ['id', 'conceptId', 'rows', 'totalMarks', 'tariffModel', 'year', 'level']:
            assert card[key] == original[cid][key], (cid, key)
    outputs[name] = cards
    counts[name] = sum(c != original[c['id']] for c in cards)
choices = read(B / 'app-refined-page-choices.json')
choices.update(copy.deepcopy(amendments))
outputs['app-refined-page-choices.json'] = choices
assert all(choices[cid] == value for cid, value in accepted.items())
removals = read(O / 'live-final-picture-removals.json')
assert len(removals) in (37, 38)
removals.pop('pc-2026-ol-q5-b-i', None)
assert len(removals) == 37 and not set(removals) & set(choices)
outputs['live-final-picture-removals.json'] = removals

# All assertions above run before writing composed output.
for name, value in outputs.items():
    write(O / name, value)
app = read(B / 'app-refinement-composition.json')
app.update(textOrAttachmentRepairsFromOriginal=counts['app-refined-expected-live-cards.json'],
           unchangedCardsFromOriginal=640-counts['app-refined-expected-live-cards.json'],
           additionalStemDeltas=18, combinedHandCuts=len(choices), sourceRefinementStacks=67,
           combinedRemovals=37)
app['withdrawnPictureRemovals'].append('pc-2026-ol-q5-b-i')
original_choices = read(C / 'accepted-proposals.json')
app['additionalCutTargets'] = sorted(set(choices) - set(original_choices))
app['files'] = {name: sha(O / name) for name in ['app-refined-expected-live-cards.json', 'app-refined-page-choices.json']}
write(O / 'app-refinement-composition.json', app)
final = read(B / 'live-final-source-composition.json')
final.update(changedFromOriginal=counts['live-final-expected-cards.json'],
             unchangedFromOriginal=640-counts['live-final-expected-cards.json'],
             expectedCardsSha256=sha(O / 'live-final-expected-cards.json'),
             combinedHandCuts=len(choices), sourceRefinementStacks=67, combinedPictureRemovals=37)
final['latestSourceAmendmentInputs'] = inputs
write(O / 'live-final-source-composition.json', final)
prep = read(B / 'app-refinements-preparation-receipt.json')
prep.update(sourceStackRefinements=67, graphStemAdditions=8,
            otherExactPriorInstructionRepairs=4, sourceAttachmentsRestored=5)
prep['receipts'].update(inputs)
prep['receipts']['live-cut-review/app-refinements-source-accepted.json'] = sha(C / 'app-refinements-source-accepted.json')
write(O / 'app-refinements-preparation-receipt.json', prep)
report = {'status': 'Accepted individual source deltas composed; final generation/app/release gates remain',
          'inputs': inputs, 'sourceStacks': len(accepted), 'combinedCuts': len(choices),
          'newExactStemRepairs': sorted(cid for cid, fields in field_changes.items() if 'stem' in fields),
          'restoredSourceAttachments': ['pc-2026-ol-q5-b-i'], 'changedFromOriginal': counts,
          'removals': len(read(O / 'live-final-picture-removals.json')),
          'scoring': 'All existing rows/IDs/totals exact; scoring repairs are composed separately',
          'outputs': {name: sha(O / name) for name in outputs}}
write(O / 'next-source-composition.json', report)
print(json.dumps(report, indent=2))
