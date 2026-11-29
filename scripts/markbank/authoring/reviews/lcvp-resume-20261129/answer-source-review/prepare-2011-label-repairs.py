"""Restore two unpublished question labels to their printed wording.

This does not change the quoted answer pools, mark allocations or live cards.
Use --render through heavy.sh to save the two original pages for visual review.
"""
from pathlib import Path
import copy
import datetime
import hashlib
import json
import re
import subprocess
import sys
import fitz

P = Path(__file__).resolve().parent
O = P / '2011-question-labels'
O.mkdir(exist_ok=True)
R = P.parent
previous = R.parent / '2026-11-29-codex-source-layout-fixes/lcvp-2021-followup'
repo = '/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119'
pin = '47fb0f0669d7877e9fd264c2c5b89f0b8b309072'
def read(p): return json.loads(p.read_text())
def sha(b): return hashlib.sha256(b).hexdigest()
def write(name, value):
    path = O / name
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    return sha(path.read_bytes())

cards = read(previous / 'candidate-905-with-both-term-order-fixes.json')
bindings = read(previous / 'bindings-with-both-term-order-fixes.json')
after = copy.deepcopy(cards)
sources = {b['cardId']: b for b in bindings['bindings']}
ids = ['lcvp-2011-cl-b2ii', 'lcvp-2011-cl-b3ii']
deck = subprocess.check_output(['git', '-C', repo, 'show', pin + ':components/MarkBank/cards/lcvp/common.ts']).decode()
assert all(cid not in deck for cid in ids), 'These draft label repairs must not modify live cards.'
changes = []
for cid, page_number in zip(ids, [10, 11]):
    old = next(c for c in cards if c['id'] == cid)
    card = next(c for c in after if c['id'] == cid)
    source = Path('/Users/alexlinehan/Documents/Nextstepuni-Launch-') / sources[cid]['paper']['path']
    assert sha(source.read_bytes()) == sources[cid]['paper']['sha256']
    with fitz.open(source) as doc:
        page = doc[page_number - 1]
        text = page.get_text()
        assert re.sub(r'\s+', ' ', card['questionText']).strip() in re.sub(r'\s+', ' ', text)
        (O / f'paper-page-{page_number}.txt').write_text(text)
        if '--render' in sys.argv:
            page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False).save(O / f'paper-page-{page_number}.png')
    card['rows'][0]['verbatim'] = card['questionText']
    # Prove that the single label is the entire delta, including nested fields.
    restored = copy.deepcopy(card)
    restored['rows'][0]['verbatim'] = old['rows'][0]['verbatim']
    assert restored == old
    changes.append(dict(id=cid, pointer='/rows/0/verbatim', before=old['rows'][0]['verbatim'],
        after=card['rows'][0]['verbatim'], totalMarks=card['totalMarks'],
        source=str(source), page=page_number, sha256=sources[cid]['paper']['sha256']))
assert sum(a == b for a, b in zip(cards, after)) == 903
write('before-two-cards.json', [c for c in cards if c['id'] in ids])
write('after-two-cards.json', [c for c in after if c['id'] in ids])
candidate_sha = write('candidate-905-with-source-label-repairs.json', after)
bindings['candidateSha256'] = candidate_sha
bindings['questionLabel2011Repair'] = 'Only two answer-side question labels restored; all bindings unchanged.'
write('bindings-with-source-label-repairs.json', bindings)
write('review.json', dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(), changes=changes,
    mainPin=pin, bothIdsAbsentFromMain=True, otherCardsIdentical=903,
    onlyChangedPointers=['/rows/0/verbatim'], sameMarks=sum(c['totalMarks'] for c in after if c['id'] in ids),
    candidateSha256=candidate_sha, answersAndAllOtherFieldsUnchanged=True,
    applicationChanged=False, visualReview='See separate visual-review.json when available.'))
print(json.dumps(dict(cards=2, sameMarks=sum(c['totalMarks'] for c in after if c['id'] in ids),
                     otherCardsIdentical=903, candidateSha256=candidate_sha)))
