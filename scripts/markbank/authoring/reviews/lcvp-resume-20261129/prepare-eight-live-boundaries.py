"""Prepare review-only cards; never write canonical authoring or application files."""
from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json
import subprocess

here = Path(__file__).resolve().parent
out = here / 'eight-live-boundaries'
out.mkdir(exist_ok=True)
plans = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
read = lambda p: json.loads(p.read_text())
dump = lambda p, value: p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
sha = lambda b: hashlib.sha256(b).hexdigest()
pin = subprocess.check_output(['git', 'rev-parse', 'origin/main'], text=True).strip()
main_raw = subprocess.check_output(['git', 'show', pin + ':scripts/markbank/authored/lcvp.json'])
main = {c['id']: c for c in json.loads(main_raw)}
diagnosis = read(here / 'whole-subject-measurement/remaining-live-boundaries.json')
entries = {e['existingId']: e for e in diagnosis['entries']}
ids = ['lcvp-2015-cl-c1a', 'lcvp-2016-cl-b2a', 'lcvp-2017-cl-a5',
       'lcvp-2017-cl-c4a', 'lcvp-2018-cl-c1d', 'lcvp-2021-cl-a6i',
       'lcvp-2025-cl-b3ii', 'lcvp-2025-cl-c6c']
approved = read(here / 'approved-inputs/effective-approved-cards.json')
approved_ids = {c['id'] for c in approved}
fixed = 'The scheme prints no answer for this part.'
assert fixed in (plans / 'CARD-STANDARD.md').read_text()
before, after, pairs, filings = [], [], [], []

def notice(scope):
    return {'id': 'unprinted-answer', 'kind': 'criterion', 'verbatim': fixed,
            'marks': 0, 'unprinted': True, 'contextNote': 'Notice scope: ' + scope}

def unprinted(row, scope, permitted):
    old = row['verbatim']
    note = row.get('contextNote', '')
    prefix = 'Practice scope: ' + scope + '. '
    if note.startswith(prefix):
        note = note[len(prefix):]
    row.update(id='unprinted-answer', kind='criterion', verbatim=fixed,
               unprinted=True, permittedMarks=permitted)
    row['contextNote'] = ('Practice scope: ' + scope + '. Original criterion: ' + old + '. '
                          + note)
    return row

def scoped(card, ask, row, scope):
    c = copy.deepcopy(card)
    c.update(id=ask['id'], conceptId=ask['conceptId'], totalMarks=ask['marks'],
             questionRef=card['questionRef'] + ' — ' + scope,
             rows=[copy.deepcopy(row)])
    c['tariffModel'] = {'kind': 'fixed', 'notation': 'Original scheme allocation; practice scope: ' + scope + '.'}
    c['rows'][0]['contextNote'] = 'Practice scope: ' + scope + '. ' + c['rows'][0].get('contextNote', '')
    return c

for id in ids:
    e = entries[id]
    b = copy.deepcopy(e['currentMainCard'])
    assert main[id] == b and id not in approved_ids
    year = b['year']
    reader_rel = (f'{year}-june-boundary-review/census-second-reader.json' if year == 2025
                  else f'whole-subject-measurement/earlier-full-readings/{year}/census-second-reader.json')
    second = [r for r in read(here / reader_rel)['rows'] if r.get('existingId') == id]
    asks = [a for r in second for a in r['asks']]
    assert [a['marks'] for a in asks] == e['workingAfterMarks']
    scopes = {
        'lcvp-2015-cl-c1a': ['Activity name', 'Activity outline'],
        'lcvp-2017-cl-a5': ['YES/NO', 'Justification'],
        'lcvp-2017-cl-c4a': ['Business name', 'Visit objectives'],
        'lcvp-2018-cl-c1d': ['Planning', 'Good managerial skills', 'Product development'],
        'lcvp-2021-cl-a6i': ['Skill', 'Quality'],
        'lcvp-2025-cl-b3ii': ['Suggestion', 'Action Plan'],
        'lcvp-2025-cl-c6c': ['Advantages', 'Disadvantages'],
    }
    amendments = []
    if year == 2016:
        prior = plans / 'REVIEW/2026-11-19-lcvp-2016-linked-split'
        assert read(prior / 'before-cards.json') == [b]
        original_bytes = (prior / 'proposed-cards.json').read_bytes()
        assert sha(original_bytes) == read(prior / 'approval-request.json')['frozenProposedCardsFileSha256']
        (out / 'original-2016-proposed-cards.json').write_bytes(original_bytes)
        (out / 'original-2016-approval-request.json').write_bytes((prior / 'approval-request.json').read_bytes())
        cards = json.loads(original_bytes)
        cards[1]['rows'].append(notice('The explanation of the benefit of “Corporate Social Responsibility aspect” is not printed. The named example and all other original guidance above remain.'))
        amendments.append('The 19 November pending proposal is preserved byte-for-byte. This separate version adds only a zero-mark missing-answer notice to its second card for the CSR explanation identified by the first reader. The second reader recorded no R4 omission; coordinator must settle that difference before final approval. Earlier approval request is not treated as answered or replaced.')
    else:
        cards = [scoped(b, ask, row, scope) for ask, row, scope in zip(asks, b['rows'], scopes[id])]
        assert len(cards) == len(asks)
        if id == 'lcvp-2015-cl-c1a':
            cards[0]['rows'][0] = unprinted(cards[0]['rows'][0], 'Activity name', [0, 2])
            cards[1]['rows'][0] = unprinted(cards[1]['rows'][0], 'Activity outline', [0, 1, 2])
        elif id == 'lcvp-2017-cl-a5':
            cards[1]['rows'].append(notice('No specific justification for a NO judgment is printed. YES/NO are both allowed; retain all five printed justification models.'))
        elif id == 'lcvp-2017-cl-c4a':
            cards[0]['rows'][0] = unprinted(cards[0]['rows'][0], 'Business name', [0, 1])
        elif id == 'lcvp-2021-cl-a6i':
            text = cards[0]['rows'][0]['contextNote']
            assert 'Communication' not in text
            cards[0]['rows'][0]['contextNote'] = text.replace('Complete original skill pool: ', 'Complete original skill pool: Communication | ')
            cards[0]['rows'].append(notice('The scheme names eight skills but prints no explanation of how Mark shows any of them in his interview.'))
            cards[1]['rows'].append(notice('The scheme names eight qualities but prints no explanation of how Mark shows any of them in his interview.'))
            amendments.append('Includes the separately submitted one-word Communication correction; no claim that its coordinator review or this 2+2 split is approved.')
        elif id == 'lcvp-2025-cl-b3ii':
            cards[1]['rows'][0] = unprinted(cards[1]['rows'][0], 'Action Plan', list(range(6)))
    assert cards[0]['id'] == b['id'] and cards[0]['conceptId'] == b['conceptId']
    assert sum(c['totalMarks'] for c in cards) == b['totalMarks']
    for index, c in enumerate(cards):
        if index:
            assert c['id'] not in main and c['id'] not in approved_ids
        for field in ['subjectId', 'topicId', 'level', 'year', 'section', 'stem', 'sourceMaterial', 'additionalSourceMaterials', 'videoMaterial']:
            assert c.get(field) == b.get(field), (id, field)
        if year != 2016:
            assert c['questionText'] == b['questionText']
        assert sum(r['marks'] for r in c['rows']) == c['totalMarks']
        assert all(r['verbatim'] == fixed for r in c['rows'] if r.get('unprinted'))
    # Preserve every choice model and context pool. Whole-answer notices replace
    # criterion labels only; the original label is retained in contextNote.
    model_text = json.dumps(cards, ensure_ascii=False)
    for row in b['rows']:
        for option in row.get('group', {}).get('options', []):
            assert option in model_text
    root = e['priorRootRowsUnchanged']
    assert len(root) == len(asks)
    filing_rows = []
    for a, r in zip(asks, root):
        agree = a['headingIds'] == r['headingIds']
        status = 'Earlier independent readers agree; source evidence retained for section 9 validation' if agree else 'Third reading required; no final heading selected'
        if id == 'lcvp-2025-cl-c6c':
            status += '; earlier selected-case filing disagreement also remains for coordinator reconciliation'
        f = {'cardId': a['id'], 'sourceAddress': a['sourceAddress'],
             'firstReaderHeadingIds': r['headingIds'], 'secondReaderHeadingIds': a['headingIds'],
             'secondReaderReason': a['headingReason'], 'status': status,
             'applied': False, 'canonicalFilingCreated': False}
        filing_rows.append(f)
        filings.append(f)
    pair = {'existingId': id, 'before': b, 'proposedAfter': cards,
            'sourceEvidence': {'firstReaderFile': e['priorRootEvidence'], 'firstReaderRows': root,
                               'secondReaderFile': reader_rel, 'secondReaderRows': second},
            'filingReview': filing_rows, 'amendmentsOrDependencies': amendments,
            'approval': 'Not approved; coordinator review first, then the required Alex decision on the concrete live-mark changes',
            'applicationChanged': False}
    pairs.append(pair)
    before.append(b)
    after.extend(cards)

assert len(before) == 8 and len(after) == 17
assert sum(c['totalMarks'] for c in before) == sum(c['totalMarks'] for c in after) == 44
assert len({c['id'] for c in after}) == len(after)
deferred = [e['existingId'] for e in diagnosis['entries'] if e['existingId'] not in ids]
assert deferred == ['lcvp-2023-cl-c4c', 'lcvp-2023-cl-c5d', 'lcvp-2025-cl-c2b']
dump(out / 'before-cards.json', before)
dump(out / 'proposed-cards.json', after)
dump(out / 'proposal.json', {'preparedAt': datetime.now(timezone.utc).isoformat(), 'observedMain': pin,
     'mainAuthoredSha256': sha(main_raw), 'status': 'Coordinator source/filing review; no approval requested by this file',
     'existingCards': 8, 'proposedAsks': 17, 'totalMarksUnchanged': 44, 'pairs': pairs,
     'remainingCountDecisionsOutsideThisPayload': deferred, 'applied': False,
     'limits': ['No new independent reading is claimed. Earlier readers, their exact evidence and differences are preserved.',
                'No new card is filed by this packet. Unsettled headings need the required third reading.',
                'No live card, canonical authored input, shared code or generated application file is changed.',
                'Source images and complete dated PDF readings are in the adjacent pushed source packets. No recording playback or fresh SEC archive review is claimed.']})
dump(out / 'filing-review.json', filings)
dump(out / 'preparation-check.json', {'observedMain': pin, 'allBeforeCardsMatchMain': True,
     'allExistingIdsAndConceptsPreserved': True, 'newIdsAbsentFromMainAndApprovedPayload': True,
     'same44Marks': True, 'allSourcesAndMediaBindingsUnchanged': True, 'originalChoiceModelsPreserved': True,
     'exactQuestionTextPreservedExceptAlreadyPending2016LiteralParts': True,
     'beforeCardsSha256': sha((out / 'before-cards.json').read_bytes()),
     'proposedCardsSha256': sha((out / 'proposed-cards.json').read_bytes()),
     'notClaimed': ['actual builder validation', 'browser review', 'final filings', 'Alex approval', 'application integration']})
lines = ['# Eight source-backed live-card splits — review only', '',
         'These eight existing cards contain 17 asks according to both preserved full source readings. The combined maximum stays **44 marks**. Existing IDs and concept IDs remain on the first ask; nine proposed IDs are absent from main and the earlier approved payload. No live card has changed.', '',
         '| Existing card | Current marks | Proposed marks |', '| --- | ---: | --- |']
for pair in pairs:
    lines.append(f"| `{pair['existingId']}` | {pair['before']['totalMarks']} | " + ' + '.join(str(c['totalMarks']) for c in pair['proposedAfter']) + ' |')
lines += ['', 'Questions retain the complete original wording and source context. A practice-scope label identifies the part being scored, following the earlier approved treatment. Every existing source/video reference and every choice model is retained. The 2016 proposal keeps its original literal subquestions and shared manual linkage instruction; no automatic cross-card penalty is invented.', '',
          'The fixed missing-answer line is used where the scheme gives only a criterion or leaves an explanation unprinted. In 2016 the first reader identified a missing CSR explanation while the second did not; the proposed zero-mark notice is an explicit amendment to the untouched 19 November pending proposal, for coordinator resolution. The 2021 skill list also incorporates the separately submitted printed word “Communication”.', '',
          '`proposal.json` contains exact before/after cards and the original source-page text. `filing-review.json` preserves each reader’s headings and identifies differences. It is not a canonical filing. The older 2025 C6(c) filing disagreement remains explicit even though the later full readers agreed.', '',
          'The three count disputes — 2023 C4(c), 2023 C5(d) and 2025 C2(b) — are outside this payload. Their exact evidence remains in the adjacent whole-subject and June boundary packets.', '',
          'Next: coordinator settles source/filing differences, then the completed proposal can go to Alex for the live-mark decision required by his 29 November instruction. No duplicate approval is inferred for the earlier pending 2016 proposal. A passing preparation check is not a builder, browser, Atlas or release check.', '']
(out / 'README.md').write_text('\n'.join(lines))
print(json.dumps({'prepared': len(after), 'fromLiveCards': len(before), 'sameMarks': 44, 'applied': False, 'observedMain': pin}))
