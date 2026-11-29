"""Apply the existing final R7 ruling to three review-only live-card proposals."""
from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json
import subprocess

here = Path(__file__).resolve().parent
plans = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
out = here / 'three-ruling-boundaries'
out.mkdir(exist_ok=True)
read = lambda p: json.loads(p.read_text())
dump = lambda p, d: p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
sha = lambda b: hashlib.sha256(b).hexdigest()
pin = subprocess.check_output(['git', 'rev-parse', 'origin/main'], text=True).strip()
main = {c['id']: c for c in json.loads(subprocess.check_output(['git', 'show', pin + ':scripts/markbank/authored/lcvp.json']))}
diagnosis = read(here / 'whole-subject-measurement/remaining-live-boundaries.json')
entries = {e['existingId']: e for e in diagnosis['entries']}
approved_ids = {c['id'] for c in read(here / 'approved-inputs/effective-approved-cards.json')}
other_ids = {c['id'] for c in read(here / 'eight-live-boundaries/proposed-cards.json')}
fixed = 'The scheme prints no answer for this part.'
assert fixed in (plans / 'CARD-STANDARD.md').read_text()

# Preserve the actual final ruling, including its explicit generic-(1+1)
# precedent. Applying it is not a new independent or third-reader decision.
precedent_rel = 'REVIEW/2026-11-19-lcvp-2022-deferred-independent/third-reader-decision.json'
precedent_raw = (plans / precedent_rel).read_bytes()
(out / 'original-2022-deferred-third-reader-decision.json').write_bytes(precedent_raw)
precedent = json.loads(precedent_raw)
c6 = next(x for x in precedent['splitDifferences'] if x['id'] == 'C6(c)')
assert c6['decision']['cardMarks'] == [4, 4]
ruling_raw = (plans / 'REVIEW/2026-11-19-third-reader-decisions.md').read_bytes()
(out / 'original-final-subject-rulings.md').write_bytes(ruling_raw)

def notice(scope):
    return {'id': 'unprinted-answer', 'kind': 'criterion', 'verbatim': fixed,
            'marks': 0, 'unprinted': True, 'contextNote': 'Notice scope: ' + scope}

def card_part(b, index, marks, scope, row, concept=None):
    c = copy.deepcopy(b)
    c.update(id=b['id'] if index == 1 else b['id'] + '-' + str(index),
             conceptId=b['conceptId'] if index == 1 else concept or b['conceptId'] + '-r7-part-' + str(index),
             totalMarks=marks, questionRef=b['questionRef'] + ' — ' + scope,
             rows=[row], tariffModel={'kind': 'fixed', 'notation': 'Original scheme allocation; practice scope: ' + scope + '.'})
    row['contextNote'] = 'Practice scope: ' + scope + '. ' + row.get('contextNote', '')
    return c

def component_row(original, verbatim, total, each, note):
    row = copy.deepcopy(original)
    guidance = row['contextNote'].split('Complete original guidance: ', 1)[1]
    row.update(verbatim=verbatim, marks=total, permittedMarks=list(range(total + 1)),
               contextNote=note + ' Complete original guidance: ' + guidance)
    row['parts'] = [{'id': 'response-' + str(i), 'verbatim': 'Response ' + str(i),
                     'marks': each, 'permittedMarks': list(range(each + 1))} for i in range(1, 4)]
    return row

before, after, pairs = [], [], []
for id in ['lcvp-2023-cl-c4c', 'lcvp-2023-cl-c5d', 'lcvp-2025-cl-c2b']:
    e = entries[id]
    b = copy.deepcopy(e['currentMainCard'])
    assert main[id] == b and id not in approved_ids and id not in other_ids
    second_rel = f"{b['year']}-june-boundary-review/census-second-reader.json"
    second = [r for r in read(here / second_rel)['rows'] if r.get('existingId') == id]
    assert len(second) == 1
    if id.endswith('c4c'):
        # The paper names Promotion before Place. Retain the matching original
        # row rather than assigning names from the existing row order.
        names = ['Product/service', 'Price', 'Promotion', 'Place']
        rows = {r['verbatim']: r for r in b['rows']}
        cards = [card_part(b, i, 2, name, copy.deepcopy(rows[name])) for i, name in enumerate(names, 1)]
        cards[0]['rows'].append(notice('The scheme gives generic Product/service guidance but no specific application to the chosen business. All printed guidance above remains.'))
        rule = 'The paper names four fixed Ps and the scheme gives two marks to each. This is the final named-item rule, not a printed choice.'
    elif id.endswith('c5d'):
        original = b['rows'][0]
        cards = [
            card_part(b, 1, 3, 'Statements', component_row(original, 'Statement', 3, 1,
                'The scheme gives marks for three statements, one each. Printed full allocation: 3 answers; 3 x 3 marks (1+1+1); Statement & 2 expansions. Use the same three choices in both asks.')),
            card_part(b, 2, 6, 'Expansions', component_row(original, '2 expansions', 6, 2,
                'The scheme gives marks for two expansions for each of the same three statements, one mark per expansion. Printed full allocation: 3 answers; 3 x 3 marks (1+1+1); Statement & 2 expansions. The statements are assessed in the companion ask.')),
        ]
        cards[1]['rows'].append(notice('Unprinted explanations of how the selected actions attract employees. All fifteen action options remain; option 6 prints the purpose “to fill in house positions”, which is retained and is not two developed expansions.'))
        rule = 'The paper prints a question about employer actions and a separate Explain your answers instruction; the scheme explicitly names Statement & 2 expansions.'
    else:
        original = b['rows'][0]
        cards = [
            card_part(b, 1, 3, 'Characteristics', component_row(original,
                'List three characteristics that employers look for in potential employees.', 3, 1,
                'The scheme gives marks for three characteristic/explanation pairs at 3@2m (1+1). This ask scores the three named characteristics, one each. Keep the same choices for the explanation ask.')),
            card_part(b, 2, 3, 'Importance', component_row(original,
                'Explain why you think each is important.', 3, 1,
                'The scheme gives marks for three characteristic/explanation pairs at 3@2m (1+1). This ask scores the importance explanations for the same three choices, one each. All printed names and explanations remain as context.')),
        ]
        cards[1]['rows'].append(notice('No importance explanation is printed for Adaptability or Reliable/punctual; Problem solving abilities/how they handle challenges describes the skill without an importance reason. The printed explanations for the other choices remain.'))
        rule = 'Separate List and Explain sentences with paired (1+1) models: apply the final 2022 deferred C6(c) precedent, which expressly split the analogous State and Outline sentences despite unlabelled component figures.'
    assert [c['totalMarks'] for c in cards] == e['workingAfterMarks']
    assert sum(c['totalMarks'] for c in cards) == b['totalMarks']
    for index, c in enumerate(cards):
        assert c['questionText'] == b['questionText']
        assert sum(r['marks'] for r in c['rows']) == c['totalMarks']
        for field in ['subjectId', 'topicId', 'level', 'year', 'section', 'stem', 'sourceMaterial', 'additionalSourceMaterials', 'videoMaterial']:
            assert c.get(field) == b.get(field)
        if index:
            assert c['id'] not in main and c['id'] not in approved_ids and c['id'] not in other_ids
        else:
            assert c['conceptId'] == b['conceptId']
    if id.endswith('c4c'):
        for row in b['rows']:
            assert row['contextNote'] in json.dumps(cards, ensure_ascii=False)
    else:
        pool = b['rows'][0]['contextNote'].split('Complete original guidance: ', 1)[1]
        assert all(pool in c['rows'][0]['contextNote'] for c in cards)
    pairs.append({'existingId': id, 'before': b, 'proposedAfter': cards,
                  'ruleApplication': rule, 'earlierFirstReaderRows': e['priorRootRowsUnchanged'],
                  'earlierSecondReaderFile': second_rel, 'earlierSecondReaderRows': second,
                  'filingStatus': 'Original reader differences preserved; section 9 final filings remain required before integration',
                  'liveMarkApproval': 'Required from Alex under the 29 November instruction; not requested by this file or inferred from the source ruling',
                  'applied': False})
    before.append(b)
    after.extend(cards)
assert len(before) == 3 and len(after) == 8
assert sum(c['totalMarks'] for c in before) == sum(c['totalMarks'] for c in after) == 23
assert len({c['id'] for c in after}) == 8
dump(out / 'before-cards.json', before)
dump(out / 'proposed-cards.json', after)
bindings = {}
for pair in pairs:
    paths = sorted({x['path'] for r in pair['earlierSecondReaderRows'] for x in r['originalPaperPages']})
    fileids = sorted({Path(x).stem for x in paths})
    assert len(fileids) == 1
    bindings[str(pair['before']['year'])] = {'fileid': fileids[0], 'sourcePDFs': paths}
dump(out / 'expected-paper-bindings.json', bindings)
dump(out / 'proposal.json', {'preparedAt': datetime.now(timezone.utc).isoformat(), 'observedMain': pin,
     'existingCards': 3, 'proposedAsks': 8, 'totalMarksUnchanged': 23, 'pairs': pairs,
     'precedent': {'file': precedent_rel, 'sha256': sha(precedent_raw), 'exactC6cDecision': c6},
     'finalSubjectRulingsSha256': sha(ruling_raw), 'applied': False,
     'limits': ['Application of an existing final ruling, not a new independent or third-reader source reading.',
                'Existing source counts and historical reader differences are not rewritten.',
                'Live-mark approval and final section 9 filings remain separate requirements.']})
(out / 'README.md').write_text('''# Three further live-card splits under the existing final ruling

These review-only proposals turn three current cards into eight asks, preserving **23 marks**:

| Card | Current marks | Proposed marks |
| --- | ---: | --- |
| 2023 C4(c), marketing mix | 8 | 2 + 2 + 2 + 2 |
| 2023 C5(d), attracting employees | 9 | 3 + 6 |
| 2025 C2(b), characteristics and importance | 6 | 3 + 3 |

The final 19 November ruling already settles the boundary rule. Its 2022 deferred C6(c) decision explicitly splits separate State and Outline sentences into 4 + 4 from `4 x 2 (1+1)`, even though the figures have no component labels. The same structure supports the separate List and Explain sentences in 2025 C2(b). Named fixed items with their own marks cover the four Ps. The employer question separately prints its explanation instruction and names Statement & 2 expansions in the scheme.

`proposal.json` retains exact before/after cards, all earlier reader differences and the original final precedent. Questions, live identities, source bindings, complete model pools and combined marks are preserved. Fixed notices identify missing explanations; no model answer is supplied by Codex. The marketing Ps follow paper order, explicitly matching Promotion and Place to their original rows.

This applies the existing rule; it does not invent a new independent reading or approve live changes. Alex's live-mark approval and final section 9 filings remain required. No canonical card, filing or application file has changed. Actual builder and browser verification follow separately.
''')
print(json.dumps({'fromLiveCards': 3, 'proposedAsks': 8, 'sameMarks': 23, 'applied': False}))
