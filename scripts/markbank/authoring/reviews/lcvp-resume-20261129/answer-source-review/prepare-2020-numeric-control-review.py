"""Prepare a source-only direction repair for coordinator review; never apply it.

The 2020 scheme prints a numeric split, not named Benefit/Explanation components.
All mark values, permitted scores, component IDs and source answers are preserved.
"""
from pathlib import Path
import copy
import datetime
import hashlib
import json
import re
import subprocess
import fitz

P = Path(__file__).resolve().parent
O = P / '2020-c4d-control-review'
O.mkdir(exist_ok=True)
repo = '/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119'
pin = '47fb0f0669d7877e9fd264c2c5b89f0b8b309072'
source = Path('/Users/alexlinehan/Documents/Nextstepuni-Launch-/paper-trail-corpus/markingschemes/2020/LC462CLP000EV.pdf')
manifest = json.loads((P.parent / 'ledger-source-census/original-pdf-hashes.json').read_text())
rel = 'paper-trail-corpus/markingschemes/2020/LC462CLP000EV.pdf'
assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest[rel]['sha256']
with fitz.open(source) as document:
    page = document[15]
    raw_source = page.get_text()
    page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False).save(O / 'scheme-page-16.png')
    body = re.sub(r'\s+', ' ', raw_source.split('(d)', 1)[1]).strip()
    allocation = 'Three valid benefits 3 x 3 marks (1m + (0/2))'
    assert allocation in body
    assert 'explanation' not in body.casefold()
(O / 'scheme-page-16.txt').write_text(raw_source)
raw = subprocess.check_output(['git', '-C', repo, 'show', pin + ':scripts/markbank/authored/lcvp.json'])
before = next(c for c in json.loads(raw) if c['id'] == 'lcvp-2020-cl-c4d')
prepared = next(c for c in json.loads((P / '2011-question-labels/candidate-905-with-source-label-repairs.json').read_text()) if c['id'] == before['id'])
assert before == prepared
after = copy.deepcopy(before)
assert len(after['rows']) == 3 and after['totalMarks'] == 9
changes = []
for i, row in enumerate(after['rows']):
    assert [(p['marks'], p['permittedMarks']) for p in row['parts']] == [(1, [0, 1]), (2, [0, 2])]
    for j, label in enumerate(['1m', '(0/2)']):
        changes.append(dict(pointer=f'/rows/{i}/parts/{j}/verbatim',
                            before=row['parts'][j]['verbatim'], after=label))
        row['parts'][j]['verbatim'] = label
    replacement = body if i == 0 else allocation
    changes.append(dict(pointer=f'/rows/{i}/contextNote', before=row['contextNote'], after=replacement))
    row['contextNote'] = replacement
restored = copy.deepcopy(after)
for change in changes:
    value = restored
    parts = change['pointer'].strip('/').split('/')
    for key in parts[:-1]: value = value[int(key)] if isinstance(value, list) else value[key]
    value[parts[-1]] = change['before']
assert restored == before
# Every literal model from the old complete pool remains in the copied scheme block.
pool = before['rows'][0]['contextNote'].split('Complete original pool:', 1)[1].strip().split(' | ')
assert len(pool) == 5
assert all(re.sub(r'\s+', ' ', item).strip() in body for item in pool)
for filename, data in [('live-before.json', before), ('proposed-after.json', after),
                       ('before-rows.json', before['rows']), ('after-rows.json', after['rows'])]:
    (O / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
review = dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(), id=before['id'], mainPin=pin,
    source=rel, sourceSha256=manifest[rel]['sha256'], physicalPage=16, printedPage=16,
    authoringFileSha256=hashlib.sha256(raw).hexdigest(), changes=changes,
    idConceptMarksAndPermittedScoresUnchanged=True, totalMarks=9,
    fiveOriginalAnswerModelsRetained=True, allOtherFieldsIdentical=True,
    currentPreparedDraftIdenticalToLiveBefore=True, applicationChanged=False,
    integratedIntoLatestCandidate=False,
    reviewStatus='Coordinator review under the 20 November live-card answer-text ruling; no mark approval requested.',
    rationale='The printed numeric split is retained without assigning an unprinted semantic name to either component. No answer or extra rule is written.')
(O / 'review.json').write_text(json.dumps(review, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(dict(id=before['id'], unchangedMarks=9, originalModelsRetained=5,
                     changedStrings=len(changes), applicationChanged=False)))
