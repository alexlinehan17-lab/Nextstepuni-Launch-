"""Preserve and verify dated source readings, without editing the application.

Run through tools/heavy.sh. This reuses earlier readings with their original
dates; hash verification is not described as a fresh reading or approval.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import shutil
import subprocess
import fitz

parser = argparse.ArgumentParser()
parser.add_argument('--plans', type=Path, required=True)
args = parser.parse_args()
root = Path.cwd()
here = Path(__file__).resolve().parent
out = here / 'whole-subject-measurement'
out.mkdir(exist_ok=True)
sha = lambda data: hashlib.sha256(data).hexdigest()
read = lambda path: json.loads(path.read_text())
ledger = read(here / 'approved-inputs/original-integration/paper-ask-ledger.json')
preserved = {}
verified_sources = {}
rows = []

def preserve(source, target, expected):
    data = source.read_bytes()
    assert sha(data) == expected, str(source)
    target = out / target
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    preserved[str(target.relative_to(out))] = {'source': str(source), 'sha256': expected}
    return target

def verify_source(entry):
    raw_path = entry['path']
    rel = Path('paper-trail-corpus') / raw_path.split('paper-trail-corpus/', 1)[1]
    path = root / rel
    assert sha(path.read_bytes()) == entry['sha256'], str(path)
    pages = len(fitz.open(path))
    verified_sources[str(rel)] = {'sha256': entry['sha256'], 'pages': pages}
    return pages

for item in ledger:
    year = item['year']
    evidence = item['independentEvidence']
    copies = {}
    for key in ['root', 'secondSourceBeforeMatching', 'secondMatched']:
        source = Path(evidence[key])
        target = Path('earlier-full-readings') / str(year) / source.name
        copies[key] = preserve(source, target, evidence[key + 'Sha256'])
    first = read(copies['root'])
    for source in item['sources']:
        pages = verify_source(source)
        if source['kind'] == 'case':
            # 2016's separate two-page Glenor supplement repeats the case in
            # the full paper. Its text was read separately on 29 November;
            # it contains a cover and the case, with no extra questions.
            assert year == 2016 and pages == 2
            continue
        field = 'paperPagesRead' if source['kind'] == 'exampapers' else 'schemePagesRead'
        assert first[field] == list(range(1, pages + 1)), (year, field)
    assert first['count'] == item['sourceAsks']
    rows.append({'year': year, 'sitting': 'main', 'asks': item['sourceAsks'],
                 'offeredMarks': item['marksOffered'], 'status': 'Earlier full source count; original PDFs unchanged',
                 'originalReadAt': first['at'], 'evidence': str(copies['root'].relative_to(here)),
                 'unreadAvailablePapers': 0})

for year in [2023, 2025]:
    folder = here / f'{year}-june-boundary-review'
    review = read(folder / 'source-boundary-review.json')
    for name, expected in review['originalEvidenceHashes'].items():
        assert sha((folder / name).read_bytes()) == expected, name
    first = read(folder / 'census-root-frozen.json')
    for source in review['sources']:
        pages = verify_source(source)
        field = 'paperPagesRead' if source['role'] == 'paper' else 'schemePagesRead'
        assert first[field] == list(range(1, pages + 1))
    rows.append({'year': year, 'sitting': 'main', 'asks': review['workingSourceCountForCoordinatorReview'],
                 'offeredMarks': review['offeredMarks'], 'status': 'Working count; coordinator boundary review remains',
                 'originalReadAt': first['at'], 'boundaryReadAt': review['reviewedAt'],
                 'evidence': str((folder / 'source-boundary-review.json').relative_to(here)),
                 'unreadAvailablePapers': 0})

for year, sitting in [(2010, 'main'), (2011, 'main'), (2012, 'main'), (2013, 'main'), (2022, 'deferred'), (2023, 'deferred')]:
    file = here / f'{year}-{sitting}-reading.json'
    item = read(file)
    for source in item['sources']:
        pages = verify_source(source)
        assert source['pagesRead'] == list(range(1, pages + 1))
    rows.append({'year': year, 'sitting': sitting, 'asks': item['asksCountedFromPapers'],
                 'offeredMarks': item['allOptionsMarksOffered'],
                 'status': 'Working count; C4(b) coordinator review remains' if (year, sitting) == (2023, 'deferred') else 'Fresh full source recount',
                 'originalReadAt': item['reviewedAt'], 'evidence': file.name, 'unreadAvailablePapers': 0})

file = root / 'scripts/markbank/authoring/lcvp/2014-release-evidence.json'
item = read(file)
for source in item['sources']:
    pages = verify_source(source)
    assert source['physicalPagesReadForThisAudit'] == list(range(1, pages + 1))
assert item['paperAsks'] == 45
rows.append({'year': 2014, 'sitting': 'main', 'asks': 45, 'offeredMarks': 210,
             'status': 'Authored in PR #386; source reading and 29 November filing checks preserved',
             'evidence': str(file.relative_to(root)), 'unreadAvailablePapers': 0})

# The newly completed 2026 full reading confirms, rather than replaces silently,
# the older frozen count. It has its own dated source and image evidence.
fresh = read(here / '2026-main-reading.json')
assert fresh['asksCountedFromPapers'] == next(r['asks'] for r in rows if r['year'] == 2026)
for source in fresh['sources']:
    assert source['pagesRead'] == list(range(1, verify_source(source) + 1))
next(r for r in rows if r['year'] == 2026)['freshConfirmation'] = '2026-main-reading.json'

rows.sort(key=lambda row: (row['year'], row['sitting'] != 'main'))
assert len(rows) == 19 and len({(r['year'], r['sitting']) for r in rows}) == 19
main = subprocess.check_output(['git', 'rev-parse', 'origin/main'], text=True).strip()
authored_raw = subprocess.check_output(['git', 'show', main + ':scripts/markbank/authored/lcvp.json'])
authored = json.loads(authored_raw)
pairs = read(here / 'approved-inputs/effective-approved-pairs.json')
by_id = {c['id']: c for c in authored}
for pair in pairs:
    assert by_id[pair['before']['id']] == pair['before']
for row in rows:
    baseline = [c for c in authored if c['year'] == row['year'] and (c.get('sitting', 'main') == row['sitting'])]
    approved = [p for p in pairs if p['before']['year'] == row['year']] if row['sitting'] == 'main' else []
    row['existingAuthoredCards'] = len(baseline)
    row['cardsAfterPreservedApprovedSubset'] = len(baseline) + sum(len(p['after']) - 1 for p in approved)
    row['comparisonLimit'] = 'Card counts are diagnostics only, not asks carded or completion. Neither the pending 2014 nor future drafts are on this main pin.'

summary = {
    'checkedAt': datetime.now(timezone.utc).isoformat(), 'observedMain': main,
    'scope': 'All 17 June English written papers 2010–2026 and the available 2022/2023 deferred papers. Source reading coverage is distinct from settled counts, card coverage, filings, and playback.',
    'workingAsksCounted': sum(r['asks'] for r in rows),
    'workingJuneAsks': sum(r['asks'] for r in rows if r['sitting'] == 'main'),
    'workingDeferredAsks': sum(r['asks'] for r in rows if r['sitting'] == 'deferred'),
    'availableSittings': 19, 'unreadAvailablePapers': sum(r['unreadAvailablePapers'] for r in rows),
    'unsettledCountSittings': ['2023-main', '2025-main', '2023-deferred'],
    'coordinatorLegacyDenominator': 730,
    'legacyDifferenceIsNotNewlyCardedProgress': sum(r['asks'] for r in rows) - 730,
    'archiveScopeLimit': 'Saved 9 November 2024/2025 deferred lists have no LCVP entry; see deferred-listing-evidence.json. This is dated archive evidence, not a fresh SEC completeness claim.',
    'liveAuthoredSha256': sha(authored_raw), 'approvedBeforeCardsStillMatchMain': True,
    'sittings': rows, 'verifiedSources': verified_sources, 'preservedReadings': preserved,
    'applicationChanged': False,
}
assert summary['workingAsksCounted'] == 905
(out / 'measurement.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
lines = ['# Link Modules source measurement', '',
         'Working denominator: **905 asks** — 805 June and 100 deferred — across 19 available English written sittings. All have complete dated source-reading records, and their original PDF hashes are verified here. The 2023 June, 2025 June and 2023 deferred boundaries remain with the coordinator; 905 is therefore a working total, not a final reconciled denominator.', '',
         'This consolidates earlier full readings without changing their authors, dates or conclusions. Fresh 29 November older/deferred readings and the complete 2026 rereading are separately identified. No rereading, independent reader or approval is invented by this check. The old 730 figure differs by 175; that difference is measurement, not newly carded progress.', '',
         '| Sitting | Asks counted | Reading / decision state |', '|---|---:|---|']
lines += [f"| {r['year']} {r['sitting']} | {r['asks']} | {r['status']} |" for r in rows]
lines += ['', 'The saved 9 November archive lists contain no Link Modules entry for deferred 2024/2025. Recordings remain with the audio owner. Neither source reading coverage nor a matching card total certifies individual asks, answer text, marks, filings, Atlas links or playback. PR #386 still authors only 2014 (45/45); no application data changes here.', '']
(out / 'README.md').write_text('\n'.join(lines))
print(json.dumps({k: summary[k] for k in ['workingAsksCounted', 'workingJuneAsks', 'workingDeferredAsks', 'availableSittings', 'unreadAvailablePapers', 'unsettledCountSittings']}))
