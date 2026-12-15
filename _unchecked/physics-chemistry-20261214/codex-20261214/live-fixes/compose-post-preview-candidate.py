"""Prepare separate post-preview source inputs; never mutate frozen90ab or release data."""
from pathlib import Path
import copy
import hashlib
import json

L = Path(__file__).parent
C = L.parent / 'live-cut-review'
S = L / 'next-preview-generation-v2'
N = L / 'post-preview-candidate'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
write = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n')
plan = read(S / 'app-plan.json')
assert plan['commit'] == '90ab70798de64a201668c7244c4f01b0b77de357'
accepted_path = C / 'post-preview-source-accepted.json'
accepted = read(accepted_path)
required = {'pc-2025-hl-' + part for part in [
    'q10-b-iv', 'q11-b-iii', 'q3-b-i', 'q4-a-iii', 'q4-a-iv', 'q4-a-v',
    'q5-a-v', 'q5-a-vi', 'q6-b-i', 'q6-b-iv', 'q6-b-v', 'q6-c-v']}
required.add('pc-2025-ol-q1-h')
assert required <= accepted.keys(), 'Finish and personally accept the pending source proofs first'
inputs = {str(accepted_path): sha(accepted_path), str(S / 'app-plan.json'): sha(S / 'app-plan.json')}
amendments = {}
for cid, record in accepted.items():
    proposal = Path(record['proposal'])
    receipt_path = Path(record['receipt'])
    assert sha(proposal) == record['proposalSha256']
    assert sha(receipt_path) == record['receiptSha256']
    receipt = read(receipt_path)
    assert receipt['status'].startswith('Accepted')
    assert receipt['proposalSha256'] == sha(proposal)
    assert cid in receipt['cards']
    for name, digest in receipt['imageSha256'].items():
        assert sha(receipt_path.parent / name) == digest
    amendments[cid] = read(proposal)[cid]
    inputs[str(proposal)] = sha(proposal)
    inputs[str(receipt_path)] = sha(receipt_path)

# The only new authored-card delta has an independent canonical proof. Crop-only
# changes cannot import stale card bodies or alter any scoring field.
trial_path = L / 'post-preview-photons-trial.json'
trial = read(trial_path)
assert trial['status'].startswith('One canonical source-context delta passed')
assert trial['sittingCards'] == 173 and trial['unchangedCards'] == 172 and trial['scoringUnchanged']
base_path = L / 'combined-live-repairs-cards.json'
assert trial['baseCardsSha256'] == sha(base_path)
assert trial['readerSha256'] == sha(L / 'pc_all-combined-live-trial.py')
photon = trial['card']
proposal = C / 'post-preview-spectrum-photons-coils-proposed.json'
if trial['sourceProposalSha256'] != sha(proposal):
    amendment = read(C / 'post-preview-spectrum-photons-coils-boundary-amendment.json')
    prior = Path(amendment['priorProposal'])
    assert sha(prior) == amendment['priorSha256'] == trial['sourceProposalSha256']
    assert sha(proposal) == amendment['newSha256']
    assert amendment['onlyChangedCard'] == 'pc-2025-hl-q6-c-v'
    assert read(prior)[photon] == read(proposal)[photon]
    inputs[str(prior)] = sha(prior)
    p = C / 'post-preview-spectrum-photons-coils-boundary-amendment.json'
    inputs[str(p)] = sha(p)
base = read(base_path)
assert len(base) == 640 and base[photon] == trial['before']
combined = copy.deepcopy(base)
combined[photon] = copy.deepcopy(trial['after'])
assert {k for k in set(base[photon]) | set(combined[photon]) if base[photon].get(k) != combined[photon].get(k)} == {'stem', 'questionFigureKey', 'questionFigureIncludesPrompt'}
assert all(combined[cid] == card for cid, card in base.items() if cid != photon)

choices_path = L / 'app-refined-page-choices.json'
removals_path = L / 'live-final-picture-removals.json'
overrides_path = L / 'combined-live-repairs-ledger-overrides.json'
choices, removals, overrides = read(choices_path), read(removals_path), read(overrides_path)
assert len(choices) == 82 and len(removals) == 37
choices.update(copy.deepcopy(amendments))
assert photon not in removals and photon in choices
# The photon card already retains its original source attachment. Its old
# wide question figure is removed by the canonical ledger delta, not this map.
assert not set(removals) & set(choices)
delta_path = L / 'post-preview-photons-ledger-override.json'
delta = read(delta_path)
assert set(delta) == {'2025-hl'} and set(delta['2025-hl']) == {'Q6(b)(v)'}
overrides['2025-hl']['Q6(b)(v)'].update(copy.deepcopy(delta['2025-hl']['Q6(b)(v)']))
for p in [trial_path, base_path, choices_path, removals_path, overrides_path, delta_path]:
    inputs[str(p)] = sha(p)
outputs = {'page-choices.json': choices, 'picture-removals.json': removals,
           'expected-combined-cards.json': combined, 'ledger-overrides.json': overrides}
N.mkdir(exist_ok=True)
for name, data in outputs.items():
    target = N / name
    if target.exists():
        assert read(target) == data, 'Preserve an existing composed candidate before preparing a changed one'
    else:
        write(target, data)
receipt = {'status': 'Separate source candidate prepared; full generation, compiled tests and actual app review still owed',
           'previewBase': plan['commit'], 'inputs': inputs,
           'acceptedSourceAmendments': sorted(amendments), 'handCuts': len(choices), 'pictureRemovals': len(removals),
           'newCanonicalCardDeltas': [photon], 'preservedCanonicalCards': 639,
           'scoringFieldsUnchangedFromAcceptedPreview': True,
           'outputs': {name: sha(N / name) for name in outputs},
           'integration': 'Wait for all18 frozen90ab capture groups and personal review before changing the isolated preview. Regenerate through heavy.sh with these separate inputs; keep old diagnostics and proofs. This expectation covers only the640live cards. The earlier933-card canonical trial separately preserved149cards from2013HL and the historical144-card deferred proof; no deferred candidate is imported here. The real later release must preserve the approved143-card deferred candidate on its current reader, using narrow patches rather than copying the trial reader. No release/filing/shared-support gate is waived.'}
write(N / 'composition.json', receipt)
print(json.dumps({k: receipt[k] for k in ['status', 'handCuts', 'pictureRemovals', 'newCanonicalCardDeltas', 'preservedCanonicalCards']}))
