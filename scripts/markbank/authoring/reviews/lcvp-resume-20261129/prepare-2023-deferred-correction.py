"""Preserve the original draft and split three printed, separately marked sections.

This is review-only source preparation, not live-card authoring or approval.
"""
from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json
import re
import subprocess

here = Path(__file__).resolve().parent
out = here / '2023-deferred-corrected-inputs'
out.mkdir(exist_ok=True)
frozen = '8166f87df23e23d7f6f363ee910d4ec3cb32a77b'
prefix = 'docs/markbank/review/lcvp/2026-11-19/2023-deferred/'
git = lambda *a: subprocess.check_output(['git', *a])
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda p: json.loads(p.read_text())
def dump(name, data):
    (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
raw = git('show', frozen + ':' + prefix + 'candidate.json')
original = json.loads(raw)
assert len(original) == 50 and sum(c['totalMarks'] for c in original) == 235
pin = git('rev-parse', 'origin/main').decode().strip()
main_ids = {c['id'] for c in json.loads(git('show', pin + ':scripts/markbank/authored/lcvp.json'))}
assert not main_ids.intersection(c['id'] for c in original)
before = next(c for c in original if c['id'] == 'lcvp-2023-cl-deferred-c4b')
assert len(before['rows']) == 1 and before['totalMarks'] == 6
oldrow = before['rows'][0]
assert oldrow['verbatim'] == 'The scheme prints no answer for this part.'
assert [p['marks'] for p in oldrow['parts']] == [2, 2, 2]
whole = oldrow['contextNote'].split('Complete original wording, models and allocation: ', 1)[1]
preamble, services = whole.split('1. Services Provided. ', 1)
services, finance = services.split('2. Finance ', 1)
finance, staffing = finance.split('3. Staffing ', 1)
text = (here / '2023-deferred-scheme-text.txt').read_text().split('=== PDF PAGE 15 ===', 1)[1].split('=== PDF PAGE 16 ===', 1)[0]
normal = re.sub(r'\s+', ' ', text).strip()
for chunk in [services, finance, staffing]:
    assert chunk.strip() in normal
parts = []
for i, (name, guidance) in enumerate(zip(['Services provided', 'Finance', 'Staffing'], [services, finance, staffing]), 1):
    card = copy.deepcopy(before)
    card.update(id=before['id'] if i == 1 else before['id'] + '-' + str(i),
                conceptId=before['conceptId'] if i == 1 else before['conceptId'] + '-r7-part-' + str(i),
                questionRef=before['questionRef'].replace(' — Deferred sitting', ' — ' + name + ' — Deferred sitting'), totalMarks=2)
    row = copy.deepcopy(oldrow)
    row.pop('parts')
    row.update(marks=2, permittedMarks=[0, 2], contextNote='Practice scope: ' + name + '. The scheme gives two or zero marks for this section, with no marks for headings. Use the same voluntary organisation in all three sections. Original allocation: 6 marks; 3 x 2m (0/2); No marks for headings. Original guiding questions: ' + guidance.strip())
    card['rows'] = [row]
    card['tariffModel'] = {'kind': 'fixed', 'notation': 'Original 2023 deferred allocation: 3 x 2m (0/2); practice scope: ' + name + '.'}
    assert card['id'] not in main_ids and card['questionText'] == before['questionText']
    assert card['stem'] == before['stem'] and card['sourceMaterial'] == before['sourceMaterial']
    parts.append(card)
cards = [part for c in original for part in (parts if c['id'] == before['id'] else [c])]
assert len(cards) == len({c['id'] for c in cards}) == 52
assert sum(c['totalMarks'] for c in cards) == 235
assert sum(c['totalMarks'] for c in parts) == before['totalMarks']
assert sum(c in original for c in cards) == 49
(out / 'original-50-draft.json').write_bytes(raw)
dump('candidate-52.json', cards)
filing_path = here / 'filing-review/2023-deferred-original-filing-additions.json'
(out / 'original-filing-additions.json').write_bytes(filing_path.read_bytes())
filing = read(filing_path)
old_filing = filing['asks'][before['id']]
dump('filing-preparation.json', {'originalC4bRecord':old_filing,'threePartProposals':[{'cardId':c['id'],'headingIds':old_filing[0],'originalWholeQuestionMethod':old_filing[1],'status':'Original whole-question evidence preserved; final section 9 record for each separate ask still required'} for c in parts], 'unchangedPendingMethods':filing['pending'],'appliedToCanonicalFilings':False})
reading = read(here / '2023-deferred-reading.json')
sources = []
for source in reading['sources']:
    path = Path(source['path'])
    assert sha(path.read_bytes()) == source['sha256']
    sources.append({'kind':'deferredexams' if source['role']=='paper' else 'deferredmarkingschemes','year':2023,'fileid':path.name,'path':str(path),'sha256':source['sha256']})
review = {'year':2023,'level':'common','sitting':'deferred','language':'ev','manualOriginalLeaves':43,'manualPaperAsks':52,'manualPricedTasks':52,'sources':sources,'visualSweep':{'paper':'Complete 40-page reading and all eleven paper/scheme contact sheets inspected on 29 November; original reading preserved at ../2023-deferred-reading.json. C4(b) names three separately marked sections on paper page 25.','writtenScheme':'Complete 20-page scheme read on 29 November; original page 15 gives 3 x 2m (0/2) and three separate guidance blocks. Existing final named-item rule applied; no new independent reading claimed.'},'tasks':[{'id':c['id'],'questionRef':c['questionRef']} for c in cards]}
dump('2023-cl-deferred-review.json', review)
transcript_raw = git('show', frozen + ':' + prefix + 'evidence/2023-cl-deferred.md')
(out / '2023-cl-deferred.md').write_bytes(transcript_raw)
extra = [{'path':'scripts/markbank/authoring/lcvp/2023-cl-deferred-review.json','sourcePath':str((out/'2023-cl-deferred-review.json').resolve()),'sha256':sha((out/'2023-cl-deferred-review.json').read_bytes())},{'path':'examiner-reports/lcvp/schemes/2023-cl-deferred.md','sourcePath':str((out/'2023-cl-deferred.md').resolve()),'sha256':sha(transcript_raw)}]
for source in sources:extra.append({'path':source['path'],'sourcePath':str(Path(source['path']).resolve()),'sha256':source['sha256']})
dump('generator-extra-inputs.json', {'files':extra})
dump('expected-paper-bindings.json', {'2023':{'fileid':'LC462CLP000EV-deferred','sourcePDFs':[source['path'] for source in sources if source['kind']=='deferredexams']}})
dump('correction-proof.json', {'preparedAt':datetime.now(timezone.utc).isoformat(),'frozenDraftCommit':frozen,'frozenDraftPath':prefix+'candidate.json','frozenDraftSha256':sha(raw),'observedMain':pin,'allDraftIdsAbsentFromMain':True,'beforeDraftCards':50,'sourceAsksAndCorrectedCards':52,'offeredMarksBeforeAndAfter':235,'otherDraftCardsUnchanged':49,'before':before,'after':parts,'rule':'Apply the final 19 November named-item rule: the paper names three sections and the scheme gives two marks to each.','sourcePages':{'paper':25,'scheme':15},'appliedToApplication':False,'limits':['No fresh independent reading or final filing claimed.','Two original deferred A4/A6 filing differences remain with the coordinator.','The deferred recording is not downloaded or verified.']})
(out/'README.md').write_text('''# 2023 deferred corrected source input

The complete source count is **52 asks / 235 offered marks**. The saved draft held Services provided, Finance and Staffing together in one six-mark card. The paper names all three sections and the scheme gives each two or zero marks. Applying the existing final named-item rule makes three two-mark cards. The other 49 cards stay byte-for-byte identical as parsed records, all original identities remain, and every candidate ID is absent from the checked main.

`candidate-52.json` retains the full question and organisation context. Each corrected section shows the fixed missing-answer line, its own exact printed guiding questions and its two-or-zero scoring control. No organisation-specific answer is supplied. `original-50-draft.json` preserves the former draft unchanged; `correction-proof.json` records the exact difference.

The source-review fixture binds all 52 asks to the original deferred paper and scheme hashes. Final section 9 filing records for the three asks and the earlier A4/A6 filing differences remain separate. This is source preparation only; no live card, canonical filing or application file changed. Actual builder verification follows separately.
''')
print(json.dumps({'asks':52,'offeredMarks':235,'otherCardsUnchanged':49,'allIdsAbsentFromMain':True,'applied':False}))
