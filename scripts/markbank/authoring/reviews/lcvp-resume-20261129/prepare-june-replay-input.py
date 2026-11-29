"""Preserve one source-counted, unpublished June sitting for later replay."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('year', type=int, choices=[2010, 2012, 2013])
year = parser.parse_args().year
here = Path(__file__).resolve().parent
out = here / f'{year}-replay-inputs'
out.mkdir(exist_ok=True)
read = lambda p: json.loads(p.read_text())
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda *a: subprocess.check_output(['git', *a])
def dump(name, obj):
    (out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
frozen = '8166f87df23e23d7f6f363ee910d4ec3cb32a77b'
prefix = f'docs/markbank/review/lcvp/2026-11-19/{year}/'
raw = git('show', frozen + ':' + prefix + 'candidate.json')
cards = json.loads(raw)
reading = read(here / f'{year}-main-reading.json')
assert len(cards) == reading['asksCountedFromPapers'] == {2010:48, 2012:47, 2013:41}[year]
assert sum(c['totalMarks'] for c in cards) == reading['allOptionsMarksOffered'] == 210
pin = git('rev-parse', 'origin/main').decode().strip()
main_ids = {c['id'] for c in json.loads(git('show', pin + ':scripts/markbank/authored/lcvp.json'))}
assert not {c['id'] for c in cards} & main_ids
for source in reading['sources']:
    assert sha(Path(source['path']).read_bytes()) == source['sha256']
    assert source['pagesRead'] == list(range(1,source['pages']+1))
candidate_path = out/f'candidate-{len(cards)}.json'
assert not candidate_path.exists() or candidate_path.read_bytes() == raw, 'A later source correction exists; do not overwrite it with the frozen draft'
candidate_path.write_bytes(raw)
filing_source = here / f'filing-review/{year}-original-filing-additions.json'
(out/'original-filing-additions.json').write_bytes(filing_source.read_bytes())
filings = read(filing_source)
assert len(filings['asks'])+len(filings['pending']) == len(cards)
fileids = {Path(s['path']).stem for s in reading['sources'] if s['role']=='paper'}
assert len(fileids)==1
dump('expected-paper-bindings.json', {str(year):{'fileid':next(iter(fileids)), 'sourcePDFs':[s['path'] for s in reading['sources'] if s['role']=='paper']}})
dump('preparation-proof.json', {'preparedAt':datetime.now(timezone.utc).isoformat(),'year':year,'asks':len(cards),'offeredMarks':210,'frozenDraftCommit':frozen,'frozenDraftPath':prefix+'candidate.json','candidateSha256':sha(raw),'candidateByteIdenticalToFrozenDraft':True,'allIdsAbsentFromMain':True,'observedMain':pin,'sourceReading':f'../{year}-main-reading.json','sourceHashesRechecked':reading['sources'],'filingMethodsPrepared':len(filings['asks']),'filingMethodsPending':filings['pending'],'applicationChanged':False,'limits':['Final filing evidence for pending cases remains with the coordinator.','No new carded progress, recording playback or release claim.','Actual builder verification follows separately.']})
(out/'README.md').write_text(f'''# {year} Link Modules replay input

The original full source reading counts **{len(cards)} asks / 210 offered marks**. Every available paper and scheme page was read; current source bytes still match that record. The preserved candidate is byte-identical to the frozen, unpublished draft. Every ID is absent from the checked main.

The original filing evidence is preserved: {len(filings['asks'])} methods prepared and {len(filings['pending'])} pending. This does not turn a recorded difference into agreement or create a new independent reading. The coordinator still settles the pending cases. No application card or canonical filing changed. Actual builder verification follows separately.
''')
print(json.dumps({'year':year,'asks':len(cards),'offeredMarks':210,'filingMethodsPrepared':len(filings['asks']),'filingMethodsPending':len(filings['pending']),'allIdsAbsentFromMain':True}))
