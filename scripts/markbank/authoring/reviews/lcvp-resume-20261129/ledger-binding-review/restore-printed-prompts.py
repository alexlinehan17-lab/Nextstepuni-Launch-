#!/usr/bin/env python3
"""Restore four unpublished prompts from the exact saved papers; review data only."""
from pathlib import Path
from datetime import datetime, timezone
import copy, hashlib, json, re, shutil, subprocess, unicodedata
import fitz

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
APP = Path('/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119')
MAIN = '98fe2418c11aea96a560b38b4ea35c7d0a258b35'
sha = lambda b: hashlib.sha256(b).hexdigest()
norm = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', s)).strip()
def dump(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

raw = (ROOT / 'post-refresh-complete-input-index/candidate-905-review-only.json').read_bytes()
assert sha(raw) == 'f5c9b696d28c79df2176dbe317c771df5a0f929a82eb769d5374d2053e27e1c9'
old = json.loads(raw)
new = copy.deepcopy(old)
fixes = {
    'lcvp-2022-cl-deferred-b3i': 'Describe one positive and one negative effect for an enterprise moving to selling online.',
    'lcvp-2022-cl-deferred-b3i-2': 'Describe one positive and one negative effect for an enterprise moving to selling online.',
    'lcvp-2023-cl-deferred-c6b': 'Outline two skills and two qualities of an entrepreneur that you are familiar with.',
    'lcvp-2023-cl-deferred-c6b-2': 'Outline two skills and two qualities of an entrepreneur that you are familiar with.',
}
manifest = json.loads((ROOT / 'ledger-source-census/original-pdf-hashes.json').read_text())
main = json.loads(subprocess.check_output(['git', 'show', MAIN + ':scripts/markbank/authored/lcvp.json'], cwd=APP))
assert not set(fixes).intersection(c['id'] for c in main)
proof = []
for card in new:
    if card['id'] not in fixes:
        continue
    before = copy.deepcopy(card)
    card['questionText'] = fixes[card['id']]
    sitting = str(card['year']) + '-deferred'
    page = 13 if card['year'] == 2022 else 31
    source = next(s for s in json.loads((ROOT / 'ledger-source-census/sittings' / (sitting + '.json')).read_text())['sources'] if s['role'] == 'paper')
    path = Path(manifest[source['path']]['verifiedLocalPath'])
    assert sha(path.read_bytes()) == source['sha256']
    with fitz.open(path) as pdf:
        text = pdf[page - 1].get_text(sort=False)
    assert norm(card['questionText']) in norm(text)
    image = ROOT / (sitting + '-contacts') / ('paper-02.jpg' if card['year'] == 2022 else 'paper-06.jpg')
    image_copy = OUT / (sitting + '-original-question-contact.jpg')
    shutil.copyfile(image, image_copy)
    (OUT / (sitting + '-original-question.txt')).write_text(text)
    assert {k: v for k, v in card.items() if k != 'questionText'} == {k: v for k, v in before.items() if k != 'questionText'}
    proof.append({'id': card['id'], 'beforeQuestionText': before['questionText'], 'afterQuestionText': card['questionText'],
                  'sourcePdf': source['path'], 'sourcePdfSha256': source['sha256'], 'physicalPage': page,
                  'originalImageViewed': image_copy.name, 'originalImageSha256': sha(image_copy.read_bytes()),
                  'questionRefPreserved': card['questionRef'], 'sameMarks': card['totalMarks'], 'onlyChangedField': 'questionText'})
assert len(proof) == 4 and sum(a == b for a, b in zip(old, new)) == 901
dump('original-four-prompts.json', [c for c in old if c['id'] in fixes])
dump('candidate-905-source-prompts.json', new)
for year, expected in [(2022, 48), (2023, 52)]:
    subset = [c for c in new if c['year'] == year and '-deferred-' in c['id']]
    assert len(subset) == expected
    dump(f'{year}-deferred-candidate.json', subset)
result = {'reviewedAt': datetime.now(timezone.utc).isoformat(), 'originalCandidateSha256': sha(raw),
          'correctedCandidateSha256': sha((OUT / 'candidate-905-source-prompts.json').read_bytes()),
          'changedCards': 4, 'otherCardsUnchanged': 901, 'onlyChangedField': 'questionText',
          'allFourIdsAbsentFromMainPin': MAIN, 'identitiesMarksAnswersAndReferencesUnchanged': True,
          'applicationChanged': False, 'sourceImagesViewedNow': True, 'corrections': proof,
          'limits': ['Prepared source correction only; frozen submitted heads untouched.',
                     'Actual builder and browser acceptance of this changed draft remain required after shared fixes land.']}
dump('source-question-corrections.json', result)
print(json.dumps({k: v for k, v in result.items() if k != 'corrections'}, indent=2))
