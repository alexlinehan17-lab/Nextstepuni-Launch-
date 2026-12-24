"""Refresh only the two allocation candidates whose disclosures changed."""
import copy
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, 'scripts/markbank/authoring')
from clt_all import Sitting

lane = Path(__file__).parent
preview = lane / 'remaining-reviewed-preview'
assert json.loads((preview / 'wording-note-proof.json').read_text())['firstBatchCardsExactlyUnchanged'] == 267
path = preview / 'published-allocation-candidates.json'
cards = json.loads(path.read_text())
updated = []
for year, level, topic, part in [(2016, 'ol', 'Topic 6(i)', 'a'), (2015, 'hl', 'Topic 10(iv)', 'c')]:
    tag = f'{year}-{level}'
    sitting = Sitting(year, level)
    sitting.ledger = json.loads((preview / f'{tag}-published-candidate-ledger.json').read_text())
    asks = list(sitting.P.asks())
    ask = next(a for a in asks if a.key == (topic, None, part, None))
    draft = sitting._draft(ask, [a for a in asks if a.key[0] == topic])
    sitting._trace([draft])
    card = sitting._finish(draft)
    assert card and not sitting.flags
    assert card['rows'][0]['contextNote'] == draft['entry']['wordingNote']['text']
    old = next(c for c in cards if c['id'] == card['id'])
    comparison = copy.deepcopy(card)
    comparison['rows'][0].pop('contextNote')
    comparison['notes'] = old['notes']
    assert comparison == old, card['id']
    updated.append(card)
module = Path('utils/markBankPublishedAllocations.mjs').resolve().as_uri()
subprocess.run(['node', '--input-type=module', '-e',
    f"import {{readFileSync}} from 'node:fs'; import {{isPublishedAllocationRow}} from {json.dumps(module)}; "
    "const cards=JSON.parse(readFileSync(0,'utf8')); if(cards.some(c=>!isPublishedAllocationRow(c.rows[0]))) throw Error('Rejected allocation');"],
    input=json.dumps(updated), text=True, check=True)
by_id = {c['id']: c for c in updated}
path.write_text(json.dumps([by_id.get(c['id'], c) for c in cards], ensure_ascii=False, indent=2) + '\n')
(preview / 'published-wording-note-proof.json').write_text(json.dumps({
    'ids': list(by_id), 'predicateAccepted': 2, 'originalGuidanceAndAwardsUnchanged': True,
    'other427SuccessfulCandidatesNotRepeated': True, 'authoredWritten': False, 'releaseReady': False,
}, indent=2) + '\n')
print('PASS: two published-allocation disclosures retained; original guidance/awards unchanged.')
