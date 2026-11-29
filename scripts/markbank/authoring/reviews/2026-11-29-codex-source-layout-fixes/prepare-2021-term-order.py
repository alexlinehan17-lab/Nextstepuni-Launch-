"""Prepare the reported 2021 B1 question-order repair outside the frozen lane."""
from pathlib import Path
import copy
import datetime
import hashlib
import json
import re
import fitz

P = Path(__file__).resolve().parent
O = P / 'lcvp-2021-followup'
O.mkdir(exist_ok=True)
R = P.parent / '2026-11-29-lcvp-source-counts'
C = R / 'ask-coverage-review'
def read(path): return json.loads(path.read_text())
def digest(data): return hashlib.sha256(data).hexdigest()
def write(name, value):
    path = O / name
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    return digest(path.read_bytes())

before = read(C / 'candidate-905-with-term-order-fix.json')
bindings = read(C / 'bindings-with-term-order-fix.json')
binding = next(b for b in bindings['bindings'] if b['cardId'] == 'lcvp-2021-cl-b1')
source = Path('/Users/alexlinehan/Documents/Nextstepuni-Launch-') / binding['paper']['path']
assert digest(source.read_bytes()) == binding['paper']['sha256']
with fitz.open(source) as doc:
    page = doc[10]
    text = re.sub(r'\s+', ' ', page.get_text()).strip()
    spans = [s for b in page.get_text('dict')['blocks'] if 'lines' in b
             for line in b['lines'] for s in line['spans']]

terms = ['(i) Market research', '(ii) To invest', '(iii) Diversification',
         '(iv) Unique selling point']
assert 'Explain three of the following terms' in text
for term in terms:
    assert term in text
question = 'Explain three of the following terms\n' + '\n'.join(terms)
after = copy.deepcopy(before)
card = next(c for c in after if c['id'] == binding['cardId'])
old = next(c for c in before if c['id'] == card['id'])
assert binding['questionText'] == old['questionText']
card['questionText'] = question
assert [k for k in card if card[k] != old[k]] == ['questionText']
assert len(after) == 905
assert sum(a == b for a, b in zip(before, after)) == 904
write('prepared-before.json', old)
write('prepared-after.json', card)
candidate_sha = write('candidate-905-with-both-term-order-fixes.json', after)
binding['questionText'] = question
binding['questionTextSha256'] = digest(question.encode())
bindings['candidateSha256'] = candidate_sha
bindings['termOrder2021Evidence'] = {
    'cardId': card['id'], 'page': 11, 'sourceSha256': binding['paper']['sha256'],
    'source': str(source), 'numberedOrder': terms,
    'originalReadingRetained': True,
    'visualReview': 'See separate visual-review.json; not inferred from native text.'}
write('bindings-with-both-term-order-fixes.json', bindings)
write('preparation-result.json', {
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'id': card['id'], 'onlyChangedField': 'questionText',
    'marks': card['totalMarks'], 'sameIdsConceptsAnswersMarks': True,
    'otherCardsIdentical': 904, 'sourceSha256': binding['paper']['sha256'],
    'candidateSha256': candidate_sha, 'applicationChanged': False,
    'independentReadingClaimed': False,
    'report': 'Card-faults agent 2, STATUS.md 20:04 UTC; source verification after seeing report.',
    'visualVerificationPending': not (O / 'visual-review.json').exists()})
print(json.dumps({'id': card['id'], 'sameMarks': card['totalMarks'],
                  'otherCardsIdentical': 904, 'candidateSha256': candidate_sha}))
