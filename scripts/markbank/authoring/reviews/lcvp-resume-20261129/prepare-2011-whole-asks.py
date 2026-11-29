"""Correct two non-live over-splits using the final coordinator rule."""
from pathlib import Path
import copy
import hashlib
import json
import subprocess

here = Path(__file__).resolve().parent
frozen = '8166f87df23e23d7f6f363ee910d4ec3cb32a77b'
prefix = 'docs/markbank/review/lcvp/2026-11-19/2011/'
git = lambda *args: subprocess.check_output(['git', *args])
raw = git('show', frozen + ':' + prefix + 'candidate.json')
original = json.loads(raw)
filing_raw = git('show', frozen + ':' + prefix + 'filing-additions.json')
filings = json.loads(filing_raw)
main = git('rev-parse', 'origin/main').decode().strip()
live = json.loads(git('show', main + ':scripts/markbank/authored/lcvp.json'))
assert not {c['id'] for c in original} & {c['id'] for c in live}
assert len(original) == 47 and sum(c['totalMarks'] for c in original) == 210
by = {c['id']: c for c in original}
paper = (here / '2011-paper-text.txt').read_text()
changes = []
combined = {}
omitted = set()
for suffix, question, pages in [
    ('b1', 'State and explain three enterprising characteristics/skills shown by Sara.', [9, 7]),
    ('c1b', 'State and explain three qualities/skills relevant to this career.', [14, 11]),
]:
    assert question in paper
    first = by[f'lcvp-2011-cl-{suffix}']
    second = by[first['id'] + '-2']
    assert first['totalMarks'] == second['totalMarks'] == 3
    assert first['topicId'] == second['topicId']
    assert first['stem'] == second['stem']
    assert filings['asks'][first['id']] == filings['asks'][second['id']]
    card = copy.deepcopy(first)
    card['totalMarks'] = 6
    card['questionText'] = question
    card['questionRef'] = first['questionRef'].split(' — ')[0]
    card['rows'] = copy.deepcopy(first['rows'] + second['rows'])
    assert len({r['id'] for r in card['rows']}) == len(card['rows'])
    assert sum(r['marks'] for r in card['rows']) == 6
    assert card['id'] == first['id'] and card['conceptId'] == first['conceptId']
    combined[card['id']] = card
    omitted.add(second['id'])
    changes.append({'before': [first, second], 'after': card, 'paperPage': pages[0], 'schemePage': pages[1], 'liveIdsAffected': []})
cards = [combined.get(c['id'], c) for c in original if c['id'] not in omitted]
assert len(cards) == 45 and sum(c['totalMarks'] for c in cards) == 210
assert all(c == by[c['id']] for c in cards if c['id'] not in combined)
out = here / '2011-corrected-inputs'
out.mkdir(exist_ok=True)
save = lambda name, obj: (out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
(out / 'original-47-draft.json').write_bytes(raw)
(out / 'original-filing-additions.json').write_bytes(filing_raw)
save('candidate-45.json', cards)
save('filing-additions-45.json', {
    'asks': {cid: item for cid, item in filings['asks'].items() if cid not in omitted},
    'omittedUnusedDraftIds': sorted(omitted),
    'methodEvidence': 'original-filing-additions.json; each combined pair had the same recorded method and heading',
    'appliedToCanonicalFilings': False,
})
save('correction-proof.json', {
    'frozenDraftCommit': frozen, 'frozenDraftPath': prefix + 'candidate.json',
    'frozenDraftSha256': hashlib.sha256(raw).hexdigest(),
    'observedMain': main, 'allDraftIdsAbsentFromMain': True,
    'beforeDraftCards': 47, 'sourceAsksAndCorrectedCards': 45,
    'offeredMarksBeforeAndAfter': 210, 'untouchedOtherDraftCards': 43,
    'rule': 'Final 19 November coordinator ruling: one state-and-explain instruction stays one card; internal 1+1 marks do not create another instruction.',
    'changes': changes,
    'appliedToApplication': False,
    'limits': ['Source-input correction only; generator, browser and source-route checks remain.', 'No live identity, concept or marks changed.', 'All original rows, accepted text, scoring parts, notes and the scoped missing-answer constant are preserved exactly.'],
})
print('2011 corrected input: 45 asks, 210 marks, 43 other cards unchanged; all IDs absent from main.')
