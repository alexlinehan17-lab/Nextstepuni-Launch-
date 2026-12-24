"""Check two new disclosures and the required unchanged first-batch reader output."""
import copy
import json
from pathlib import Path
import sys

sys.path.insert(0, 'scripts/markbank/authoring')
from clt_all import Sitting

lane = Path(__file__).parent
preview = lane / 'remaining-reviewed-preview'
proofs = []
for year, level, topic, part in [(2016, 'ol', 'Topic 6(i)', 'a'), (2015, 'hl', 'Topic 10(iv)', 'c')]:
    tag = f'{year}-{level}'
    sitting = Sitting(year, level)
    sitting.ledger = json.loads((preview / f'{tag}-ledger.json').read_text())
    asks = list(sitting.P.asks())
    ask = next(a for a in asks if a.key == (topic, None, part, None))
    draft = sitting._draft(ask, [a for a in asks if a.key[0] == topic])
    sitting._trace([draft])
    card = sitting._finish(draft)
    assert card and not sitting.flags
    note = draft['entry']['wordingNote']
    assert card['rows'][0]['contextNote'] == note['text']
    path = preview / f'{tag}-cards.json'
    cards = json.loads(path.read_text())
    old = next(c for c in cards if c['id'] == card['id'])
    comparison = copy.deepcopy(card)
    comparison['rows'][0].pop('contextNote')
    comparison['notes'] = old['notes']
    assert comparison == old, f'{card["id"]}: unexpected change outside the disclosure'
    for key in ['paperQuote', 'schemeQuote', 'text']:
        altered = copy.deepcopy(note)
        altered[key] = 'An invented source statement.'
        draft['entry']['wordingNote'] = altered
        sitting.flags = []
        assert sitting._finish(draft) is None
        assert any(flag[0] == 'context-untraced' for flag in sitting.flags)
    draft['entry']['wordingNote'] = note
    path.write_text(json.dumps([card if c['id'] == card['id'] else c for c in cards], ensure_ascii=False, indent=2) + '\n')
    proofs.append({'id': card['id'], 'disclosure': note['text'], 'sourceQuotesVerified': True,
                   'untracedQuotesRejected': True, 'questionGuidanceMetadataAndScoringUnchanged': True})

expected = json.loads((lane / 'batch1-published-draft.json').read_text())
actual = []
for year, level in [(2020, 'hl'), (2019, 'hl'), (2019, 'ol')]:
    sitting = Sitting(year, level)
    cards = sitting.cards()
    assert not sitting.flags and not sitting.S.problems
    assert len(cards) == len(list(sitting.P.asks()))
    actual.extend(cards)
assert len(actual) == 267 and {c['id']: c for c in actual} == {c['id']: c for c in expected}
(preview / 'wording-note-proof.json').write_text(json.dumps({
    'cases': proofs, 'firstBatchCardsExactlyUnchanged': 267,
    'authoredWritten': False, 'visualAccepted': False, 'releaseReady': False,
}, ensure_ascii=False, indent=2) + '\n')
print('PASS: two source-bound disclosures, six invalid-note rejections, and all 267 first-batch cards exactly unchanged.')
