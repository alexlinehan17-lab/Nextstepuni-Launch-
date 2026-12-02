"""Apply one already source-reviewed new LCVP sitting; no shared code changes."""
from pathlib import Path
import datetime, hashlib, json, shutil, subprocess, sys
import fitz

ROOT = Path.cwd()
PLANS = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
REVIEW = PLANS / 'REVIEW/2026-11-29-lcvp-source-counts'
YEAR = int(sys.argv[1])
assert YEAR in range(2010, 2014)
assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'codex/lcvp-batch2-20261129'
assert not subprocess.check_output(['git', 'diff', '--name-only'], text=True).strip()
assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only'], text=True).strip()
BASE = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
OUT = ROOT / f'scripts/markbank/authoring/reviews/lcvp-batch2-20261129/{YEAR}'
assert not OUT.exists(), 'Do not overwrite an earlier application attempt'

def read(path): return json.loads(path.read_text())
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

patch_path = REVIEW / f'sitting-patches/{YEAR}-main.json'
patch = read(patch_path)
cards = patch['after']
ids = {c['id'] for c in cards}
assert not patch['before'] and not patch['retainedIds'] and not patch['deletionIds']
assert len(cards) == len(ids) == patch['countedAsks'] == {2010:48, 2011:45, 2012:47, 2013:41}[YEAR]
candidate = {c['id']:c for c in read(REVIEW / 'answer-source-review/2011-paper-scheme-differences/candidate-905.json')}
assert all(c == candidate[c['id']] for c in cards)
authored_path = ROOT / 'scripts/markbank/authored/lcvp.json'
before = read(authored_path)
assert not ids.intersection(c['id'] for c in before)
assert not any(c['year'] == YEAR for c in before)

reading_path = REVIEW / f'{YEAR}-main-reading.json'
reading = read(reading_path)
assert reading['asksCountedFromPapers'] == len(cards)
for source in reading['sources']:
    path = ROOT / source['path']
    assert sha(path) == source['sha256'], source['path']
    with fitz.open(path) as doc:
        assert len(doc) == source['pages']
        assert source['pagesRead'] == list(range(1, len(doc) + 1))

all_bindings = read(REVIEW / 'answer-source-review/2011-question-labels/bindings-with-source-label-repairs.json')
bindings = [b for b in all_bindings['bindings'] if b['cardId'] in ids]
census_path = REVIEW / f'ledger-source-census/sittings/{YEAR}-main.json'
census = read(census_path)
source_ids = {r['sourceAskId'] for r in census['rows']}
assert len(bindings) == len(source_ids) == len(ids)
assert {b['sourceAskId'] for b in bindings} == source_ids
assert sum(c['totalMarks'] for c in cards) == census['offeredMarks'] == 210
for b in bindings:
    c = candidate[b['cardId']]
    for field in ['conceptId', 'questionRef', 'questionText']:
        assert c[field] == b[field], (c['id'], field)
    assert c['totalMarks'] == b['marks']

filing_path = ROOT / 'scripts/atlas-model/filings/lcvp.json'
filing = read(filing_path)
decisions = read(REVIEW / 'coordinator-decisions-1917/filings-905-draft.json')
assert all(filing[k] == decisions[k] for k in ['v', 'subject', 'headingSource', 'groups'])
assert not ids.intersection(filing['asks'])
selected_filings = {cid:decisions['asks'][cid] for cid in sorted(ids)}
assert all(v[0] and v[1] in ['r1', 'r2', 'r3', 'rs', 'x', 'xa', 'j'] for v in selected_filings.values())
provenance = read(REVIEW / 'coordinator-decisions-1917/filing-provenance.json')

scheme_rel = f'examiner-reports/lcvp/schemes/{YEAR}-cl.md'
scheme_info = read(REVIEW / 'complete-draft-generator-2118/generator-result.json')['inputs'][scheme_rel]
scheme_source = Path(scheme_info['source'])
assert sha(scheme_source) == scheme_info['sha256']
assert not (ROOT / scheme_rel).exists()

OUT.mkdir(parents=True)
shutil.copyfile(patch_path, OUT / 'patch.json')
shutil.copyfile(reading_path, OUT / 'paper-reading.json')
shutil.copyfile(census_path, OUT / 'source-census.json')
write(OUT / 'bindings.json', bindings)
write(OUT / 'filings.json', selected_filings)
write(OUT / 'filing-provenance.json', {cid:provenance['origins'][cid] for cid in sorted(ids)})
for row in census['rows']:
    for evidence in row['evidence']:
        path = REVIEW / 'ledger-source-census' / evidence['copy']
        assert sha(path) == evidence['sha256']
        dest = OUT / evidence['copy']
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
shutil.copyfile(scheme_source, ROOT / scheme_rel)
authored_path.write_text(json.dumps(before + cards, ensure_ascii=False, indent=1) + '\n')
filing['asks'].update(selected_filings)
filing_path.write_text(json.dumps(filing, ensure_ascii=False, separators=(',', ':')) + '\n')
# Extend the explicit additions fixture from the source-bound identities. The
# original 314-card fingerprint remains unchanged in the preservation test.
fixture = ROOT / 'test/fixtures/lcvpOlderReviewed.ts'
existing = []
if fixture.exists():
    import re
    existing = re.findall(r"'((?:lcvp-)[^']+)'", fixture.read_text())
assert not ids.intersection(existing)
fixture.write_text('// Explicit identities from the separately read paper censuses.\n'
    + 'export const LCVP_OLDER_ADDED_IDS = [\n'
    + ''.join(f"  '{cid}',\n" for cid in sorted(existing + list(ids)))
    + '] as const;\n')
write(OUT / 'prepared.json', dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(), base=BASE,
    year=YEAR, sourceAsks=len(cards), newCards=len(cards), existingCardsUnchanged=len(before),
    allExistingIdsConceptsAndMarksPreserved=True, newFilings=len(selected_filings),
    patchSha256=sha(patch_path), originalReadingSha256=sha(reading_path),
    schemeTranscript=scheme_info, existingSourceReadingRevalidated=True, newReadingClaimed=False,
    backupEvidence='0146dee2a62fe38e044b53ad0f58370a3e340d34', generationAndApplicationChecksPending=True))
print(json.dumps(dict(year=YEAR, newCards=len(cards), newFilings=len(selected_filings), base=BASE)))
