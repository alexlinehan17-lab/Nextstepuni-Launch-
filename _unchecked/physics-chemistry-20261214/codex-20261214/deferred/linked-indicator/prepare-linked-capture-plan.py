"""Bind future deferred captures to the approved linked candidate, preserving old proofs."""
from pathlib import Path
import copy
import hashlib
import json

J = Path(__file__).parent
D = J.parent
O = D.parent
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
write = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n')
trial = read(J / 'canonical-trial.json')
assert trial['status'].startswith('Canonical proposal passed')
assert read(J / 'scorer-preflight.json')['status'].startswith('Three actual-scorer tests passed')
assert sha(J / 'authored.json') == trial['authoredSha256']
cards = {c['id']: c for c in read(J / 'authored.json')}
removed = set(trial['removedDraftIds'])
new = trial['newCard']
sample_bindings = {}
for name in ['PCDEFERRED', 'PCDEFERREDDARK']:
    original = O / 'capture-samples' / (name + '.json')
    sample = read(original)
    assert len(sample['cards']) == 52
    assert {c['card'] for c in sample['cards']} & removed == removed
    first = copy.deepcopy(next(c for c in sample['cards'] if c['card'] in removed))
    first.update(card=new, why='Alex-approved linked indicator pair: exact asks, correct3+3, reversed3, exclusive routes')
    sample['cards'] = [c for c in sample['cards'] if c['card'] not in removed] + [first]
    sample['cards'].sort(key=lambda c: c['card'])
    assert len(sample['cards']) == len({c['card'] for c in sample['cards']}) == 51
    assert {c['card'] for c in sample['cards']} <= cards.keys()
    sample['what'] = '2022 deferred Physics and Chemistry: all33 figures,12 source cuts and high-risk scoring/context controls, including the approved linked6-mark indicator card.'
    target = J / (name + '.json')
    write(target, sample)
    sample_bindings[name] = {'path': str(target), 'sha256': sha(target), 'priorSha256': sha(original)}
plan = read(D / 'capture-plan.json')
plan.update(status='Prepared for approved143-card candidate; not captured', cards=51, deviceThemeViews=204,
            sourceCardsSha256=sha(J / 'authored.json'), sourceCardsPath=str(J / 'authored.json'),
            previousSourceCardsSha256=trial['priorCardsSha256'],
            pending='Generate after PR7 and complete independent filings; verify final compiled card identities before copying these samples or capturing.',
            sourceHashUpdateReason='Alex approved one linked6-mark indicator card replacing two unreleased3-mark drafts; all142other cards and all33figure bytes are unchanged.',
            samples=sample_bindings, approvalSha256=trial['approvalSha256'])
old = 'pc-2022-hl-deferred-q10-b-i / q10-b-ii'
assert sum(i['card'] == old for i in plan['targetedInteractionsStillOwed']) == 1
for interaction in plan['targetedInteractionsStillOwed']:
    if interaction['card'] == old:
        interaction.update(card=new, action='On laptop and phone in both themes, reveal both exact asks; select one correct indicator for3of6, both for6of6, clear, select the reversed-pair route for3of6, verify the correct route is not added, switch back to6of6 and reset. Capture partial/full/reversed states and verify visible selected controls and grade guidance.')
write(J / 'capture-plan.json', plan)
checkpoint = {
    'status': 'Approved linked candidate supersedes the old deferred144-card draft for future work; not generated or released',
    'authoredPath': str(J / 'authored.json'), 'authoredSha256': sha(J / 'authored.json'),
    'ledgerPath': str(J / 'pc_2022_hl_deferred.py'), 'ledgerSha256': sha(J / 'pc_2022_hl_deferred.py'),
    'readerPatchPath': str(J / 'reader-linked-indicator.patch'),
    'readerPatchSha256': sha(J / 'reader-linked-indicator.patch'),
    'capturePlanPath': str(J / 'capture-plan.json'), 'capturePlanSha256': sha(J / 'capture-plan.json'),
    'filingPacketPath': str(O / 'independent-filings/deferred-linked/deferred-second-reading-input.json'),
    'filingPacketSha256': sha(O / 'independent-filings/deferred-linked/deferred-second-reading-input.json'),
    'preservedHistoricalPath': str(D / 'review-cards-current.json'),
    'preservedHistoricalSha256': sha(D / 'review-cards-current.json'),
    'releaseOrder': 'PR6, PR7, then deferred; live fixes follow',
    'integration': 'Rebase the deferred controls and narrow linked reader method onto the post-PR7 reader. Regenerate the five-file source/census wiring against that base. Do not copy the whole trial reader. Canonical regeneration, filing integration, existing5 plus linked3 compiled tests, current-design captures and ordinary CI/merge/deploy gates remain required.'
}
write(D / 'CURRENT-CHECKPOINT.json', checkpoint)
print(json.dumps({'candidateCards': 143, 'sampleCards': 51, 'deviceThemeViews': 204, 'historical144Preserved': True}))
