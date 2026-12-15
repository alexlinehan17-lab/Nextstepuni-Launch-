"""Check only the newly applied summary/enjoyment source contradiction."""
import json
from pathlib import Path
import sys

sys.path.insert(0, 'scripts/markbank/authoring')
from clt_all import Sitting

lane = Path(__file__).parent
preview = lane / 'remaining-reviewed-preview'
decision = next(d for d in json.loads((preview / 'source-clarification-candidates.json').read_text())
                if d['id'] == 'clas-2016-ol-t7ivb')
sitting = Sitting(2016, 'ol')
sitting.ledger = json.loads((preview / '2016-ol-ledger.json').read_text())
asks = list(sitting.P.asks())
ask = next(a for a in asks if a.key == ('Topic 7(iv)', None, 'b', None))
draft = sitting._draft(ask, [a for a in asks if a.key[0] == ask.key[0]])
sitting._trace([draft])
card = sitting._finish(draft)
assert card and not sitting.flags
assert card['answerPresentation'] == 'reference' and card['tariffModel'] == {'kind': 'questionTotal'}
assert all(row['marks'] is None and not row.get('publishedAllocations') for row in card['rows'])
assert card['rows'][0]['contextNote'] == decision['contextNote']
assert card['questionText'] == decision['questionText']
assert card['rows'][0]['verbatim'] == decision['completeGuidance']
path = preview / '2016-ol-cards.json'
cards = json.loads(path.read_text())
old = next(c for c in cards if c['id'] == card['id'])
comparison = json.loads(json.dumps(card))
comparison['rows'][0].pop('contextNote')
comparison['notes'] = old['notes']
assert comparison == old, 'Only the reviewed disclosure and authoring note may change.'
path.write_text(json.dumps([card if c['id'] == card['id'] else c for c in cards], ensure_ascii=False, indent=2) + '\n')
(preview / '2016-source-conflict-proof.json').write_text(json.dumps({
    'id': card['id'], 'sourceFlags': 0, 'questionAndGuidanceUnchanged': True,
    'unscoredDisclosure': decision['contextNote'], 'authoredWritten': False, 'releaseReady': False,
}, ensure_ascii=False, indent=2) + '\n')
print('PASS: summary/enjoyment conflict remains original, disclosed and unscored; no authored change.')
