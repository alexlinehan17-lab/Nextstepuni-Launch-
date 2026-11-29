"""Apply the coordinator's 29 Nov 21:00 ruling to review inputs only."""
from pathlib import Path
import copy
import datetime
import hashlib
import json

root = Path(__file__).resolve().parent
source = root / 'answer-source-review/2011-question-labels/candidate-905-with-source-label-repairs.json'
out = root / 'singleton-ruling-2100'
out.mkdir(exist_ok=True)
before = json.loads(source.read_text())
after = copy.deepcopy(before)
changes = []
changed_ids = set()
for old, card in zip(before, after):
    for index, row in enumerate(card['rows']):
        if len(row.get('parts', [])) != 1:
            continue
        part = row['parts'][0]
        assert part['marks'] == row['marks'], (card['id'], row['id'])
        assert part['permittedMarks'] == row['permittedMarks'], (card['id'], row['id'])
        # The sole component's wording remains in the row or its context.
        assert part['verbatim'].casefold() in (row['verbatim'] + ' ' + row.get('contextNote', '')).casefold()
        changes.append({'id': card['id'], 'rowId': row['id'], 'pointer': f'/rows/{index}/parts',
                        'removed': copy.deepcopy(row['parts']), 'rowMarks': row['marks'],
                        'permittedMarks': row['permittedMarks'], 'remainingLabel': row['verbatim']})
        del row['parts']
        changed_ids.add(card['id'])
    reconstructed = copy.deepcopy(card)
    for index, row in enumerate(old['rows']):
        if len(row.get('parts', [])) == 1:
            reconstructed['rows'][index]['parts'] = copy.deepcopy(row['parts'])
    assert reconstructed == old, card['id']
assert len(before) == len(after) == 905
assert len(changes) == 52 and len(changed_ids) == 21
assert not any(len(row.get('parts', [])) == 1 for card in after for row in card['rows'])
write = lambda name, value: (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
selected = [c for c in after if c['id'] in changed_ids]
write('candidate-905.json', after)
write('candidate-21.json', selected)
write('before-21.json', [c for c in before if c['id'] in changed_ids])
write('review.json', {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'ruling': 'Coordinator STATUS.md 29 November 21:00 UTC, item 1',
    'input': str(source), 'inputSha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'cardsChanged': 21, 'rowsSimplified': 52, 'otherCardsIdentical': 884,
    'changes': changes, 'onlyPartsRemoved': True, 'allOtherFieldsIdentical': True,
    'totalMarksUnchanged': True, 'selectedCardMarks': sum(c['totalMarks'] for c in selected),
    'rowMarksAndPermittedStepsIdentical': True,
    'removedWordingAlreadyInRowOrContext': True,
    'applicationChanged': False, 'pendingSourceWordingProposalsIncluded': False,
    'scope': 'Prepared inputs only; builder and actual-screen verification are separate.'})
(out / 'README.md').write_text('''# Remove redundant single components

The coordinator's 29 November 21:00 ruling directs the removal of `parts` from 52 single-component rows on 21 prepared cards. Each component repeats its row's marks and scoring steps. This change removes only those 52 fields. Every other field is identical; the other 884 cards are identical. The removed labels already occur in their row or context, including the two research type/example cards.

`candidate-905.json` is the next prepared input, retaining the earlier source-label corrections and all approved marks. `candidate-21.json` and `before-21.json` isolate the affected cards. No application or shared code is changed. The pending 2020 C4(d) and 2023 C1(c) wording proposals are not included.
''')
print(json.dumps({'cardsChanged': 21, 'rowsSimplified': 52, 'selectedMarks': sum(c['totalMarks'] for c in selected), 'otherCardsIdentical': 884}))
