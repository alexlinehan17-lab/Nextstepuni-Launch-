"""Preserve the complete source-counted 2022 deferred fixture without app writes."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess

here = Path(__file__).resolve().parent
out = here / '2022-deferred-replay-inputs'
out.mkdir(exist_ok=True)
frozen = '8166f87df23e23d7f6f363ee910d4ec3cb32a77b'
prefix = 'docs/markbank/review/lcvp/2026-11-19/2022-deferred/'
git = lambda *a: subprocess.check_output(['git', *a])
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda p: json.loads(p.read_text())
def dump(name, obj):
    (out/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n')
raw = git('show', frozen+':'+prefix+'candidate.json')
cards = json.loads(raw)
reading = read(here/'2022-deferred-reading.json')
assert len(cards)==reading['asksCountedFromPapers']==48
assert sum(c['totalMarks'] for c in cards)==reading['allOptionsMarksOffered']==230
pin = git('rev-parse','origin/main').decode().strip()
main_ids = {c['id'] for c in json.loads(git('show',pin+':scripts/markbank/authored/lcvp.json'))}
assert not main_ids.intersection(c['id'] for c in cards)
(out/'candidate-48.json').write_bytes(raw)
filing_raw=git('show',frozen+':'+prefix+'filing-additions.json')
(out/'original-filing-additions.json').write_bytes(filing_raw)
filings=json.loads(filing_raw)
assert len(filings['asks'])==48 and not filings['pending']
sources=[]
for source in reading['sources']:
    path=Path(source['path']);assert sha(path.read_bytes())==source['sha256']
    assert source['pagesRead']==list(range(1,source['pages']+1))
    sources.append({'kind':'deferredexams' if source['role']=='paper' else 'deferredmarkingschemes','year':2022,'fileid':path.name,'path':str(path),'sha256':source['sha256']})
review={'year':2022,'level':'common','sitting':'deferred','language':'ev','manualOriginalLeaves':reading['printedLeafLabels'],'manualPaperAsks':48,'manualPricedTasks':48,'sources':sources,'visualSweep':{'paper':'Complete 40-page paper read on 29 November; eleven source contact sheets inspected. See ../2022-deferred-reading.json for the original record and all pages.','writtenScheme':'Complete 20-page scheme read on 29 November; exact source hashes unchanged. The previously settled third-reader split and original model letter are preserved.'},'tasks':[{'id':c['id'],'questionRef':c['questionRef']} for c in cards]}
dump('2022-cl-deferred-review.json',review)
transcript=git('show',frozen+':'+prefix+'evidence/2022-cl-deferred.md');(out/'2022-cl-deferred.md').write_bytes(transcript)
extra=[]
for name,target in [('2022-cl-deferred-review.json','scripts/markbank/authoring/lcvp/2022-cl-deferred-review.json'),('2022-cl-deferred.md','examiner-reports/lcvp/schemes/2022-cl-deferred.md')]:
    extra.append({'path':target,'sourcePath':str((out/name).resolve()),'sha256':sha((out/name).read_bytes())})
for source in sources:extra.append({'path':source['path'],'sourcePath':str(Path(source['path']).resolve()),'sha256':source['sha256']})
dump('generator-extra-inputs.json',{'files':extra})
dump('expected-paper-bindings.json',{'2022':{'fileid':'LC462CLP000EV-deferred','sourcePDFs':[s['path'] for s in sources if s['kind']=='deferredexams']}})
dump('preparation-proof.json',{'preparedAt':datetime.now(timezone.utc).isoformat(),'frozenDraftCommit':frozen,'frozenDraftPath':prefix+'candidate.json','candidateSha256':sha(raw),'candidateByteIdenticalToFrozenDraft':True,'asks':48,'offeredMarks':230,'observedMain':pin,'allIdsAbsentFromMain':True,'sourceReading':'../2022-deferred-reading.json','sourceHashesRechecked':sources,'filingMethodsPrepared':48,'filingMethodsPending':0,'appliedToApplication':False,'limits':['No actual builder run repeated while the known shared deferred recognizer omits LCVP.','No recording identity, playback or release claim.','Final integration must carry these filings with the new cards.']})
(out/'README.md').write_text('''# 2022 deferred Link Modules replay input

The full source reading counts **48 asks / 230 offered marks**. Every available paper and scheme page was read; current source hashes match. The candidate is byte-identical to the frozen unpublished draft, including the complete model letter and the final third-reader split. All IDs are absent from main. Original method evidence for all 48 filings is preserved.

The fixture source review binds every ask to its own original deferred paper and scheme. No application card or canonical filing changed. No builder run is repeated while the known shared deferred recognizer still omits LCVP; the actual 2023 failure and coordinator diagnosis are preserved in `../2023-deferred-corrected-inputs/`. Both sittings need that repair before their actual verification. The exact deferred recording remains unverified; no recording was downloaded or played.
''')
print(json.dumps({'asks':48,'offeredMarks':230,'filingMethodsPrepared':48,'allIdsAbsentFromMain':True,'applicationChanged':False}))
