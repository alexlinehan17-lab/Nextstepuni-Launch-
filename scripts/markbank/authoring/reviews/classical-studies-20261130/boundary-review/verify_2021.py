"""Verify source-bound review records without authoring or recounting cards.

Run from the repository root through the shared tools/heavy.sh wrapper.
This verifies provenance and preservation, not independent source judgement.
"""
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import fitz
from PIL import Image

root = Path.cwd()
d = Path(__file__).resolve().parent
r = d.parent
base = 'f763c7dc5282d400086516ef0827f991c1e171c8'
sha = lambda b: hashlib.sha256(b).hexdigest()
read = lambda p: json.loads(p.read_text())
git_bytes = lambda ref, p: subprocess.check_output(['git', 'show', f'{ref}:{p}'], cwd=root)
norm = lambda t: re.sub(r'\s+', ' ', t).strip()
m = read(r / 'existing-card-source-map.json')
batch = read(d / '2021.json')
manifest = read(d / '2021-source-pages.json')
progress = read(d / 'progress.json')
cards = {c['id']: c for c in read(root / 'scripts/markbank/authored/classical-studies.json')}
tasks = {t['id']: t for t in m['tasks']}
joins = {c['id']: c for c in m['cards']}

for entry in m['inputFiles'] + m['ledgerInputs']:
    raw = (root / entry['path']).read_bytes()
    assert sha(raw) == entry['sha256'], entry['path']
    assert raw == git_bytes(base, entry['path']), entry['path']
assert len(m['ledgerInputs']) == 32

retained = rendered = 0
pdfs = {}
for page in manifest:
    path = root / page['pdfPath']
    if page['pdfPath'] not in pdfs:
        assert sha(path.read_bytes()) == page['pdfSha256'], str(path)
        pdfs[page['pdfPath']] = fitz.open(path)
    img_path = d / page['image']
    assert sha(img_path.read_bytes()) == page['imageSha256'], str(img_path)
    assert page['visuallyReviewed'] is True
    origin = page['renderOrigin']
    if origin['kind'] == 'retained-source-review-image':
        assert img_path.read_bytes() == git_bytes(origin['commit'], origin['path'])
        retained += 1
    else:
        assert origin['kind'] == 'new-selected-page-render'
        scale = origin['dpi'] / 72
        pix = pdfs[page['pdfPath']][page['pdfPage'] - 1].get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
        image = Image.open(img_path).convert('RGB')
        assert image.size == (pix.width, pix.height)
        assert image.tobytes() == pix.samples, str(img_path)
        rendered += 1

assert len(batch['records']) == 15
for rec in batch['records']:
    cid = rec['id']
    assert rec['before'] == cards[cid], cid
    assert rec['firstReadingTasks'] == [tasks[t['id']] for t in joins[cid]['candidateTasks']], cid
    proposal = rec['proposal']
    assert proposal['preserveConceptId'] == cards[cid]['conceptId']
    assert rec['paperAndSchemeAggregateMarks'] == proposal['aggregateMarks'] == cards[cid]['totalMarks']
    for role, field, target in [('paper', 'paperPages', 'paperText'), ('scheme', 'schemePages', 'schemeText'), ('illustrations', 'illustrationPages', 'illustrationText')]:
        expected = [p for p in read(r / rec['sitting'] / (role + '-pages.json')) if p['pdfPage'] in rec[field]]
        assert rec[target] == expected, (cid, target)
        assert len(expected) == len(rec[field]), (cid, field)
    assert norm(proposal['printedAllocation']) in norm(' '.join(p['text'] for p in rec['schemeText'])), cid
    if 'sharedAllocation' in proposal:
        shared = proposal['sharedAllocation']
        assert sum(shared['allocations']) == shared['totalMarks'] == cards[cid]['totalMarks'], cid
    else:
        assert sum(p['marks'] for p in proposal['parts']) == cards[cid]['totalMarks'], cid
    expected_images = [p['image'] for p in manifest if p['sitting'] == rec['sitting'] and p['pdfPage'] in rec[{'paper': 'paperPages', 'scheme': 'schemePages', 'illustrations': 'illustrationPages'}[p['role']]]]
    assert rec['sourceImages'] == expected_images, cid

# The unpriced demand must survive as a real required answer, never zero or R4.
vase = next(c for c in batch['records'] if c['id'] == 'clas-2021-hl-t8iib')
assert vase['proposal']['parts'][1]['marks'] is None
assert vase['proposal']['unitCount'] is None
assert vase['proposal']['aggregateMarks'] == 10
assert 'Activity' in vase['proposal']['requiredAspects']
assert 'They are playing a game' in norm(' '.join(p['text'] for p in vase['schemeText']))
assert sum(c['before']['totalMarks'] for c in batch['records']) == 300

prior_paths = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', base, str(d.relative_to(root))], text=True, cwd=root).splitlines()
for path in prior_paths:
    if Path(path).name not in ('README.md', 'progress.json'):
        assert (root / path).read_bytes() == git_bytes(base, path), path

all_records = [rec for f in progress['batches'] for rec in read(d / f)['records']]
all_ids = [c['id'] for c in all_records]
expected_ids = {c['id'] for c in m['cards'] if len(c['candidateTasks']) > 1}
assert len(all_ids) == len(set(all_ids)) == len(expected_ids) == 50
assert set(all_ids) == expected_ids
assert progress['remainingReferences'] == 0 and progress['remainingCardIds'] == []
assert progress['reviewedReferences'] == 50
assert sum(len(c['firstReadingTasks']) for c in all_records) == progress['firstReaderCandidateTasksAtReviewedReferences'] == 132
resolved = [c for c in all_records if c['proposal']['unitCount'] is not None]
assert len(resolved) == progress['referencesWithProposedGrouping'] == 42
assert sum(c['proposal']['unitCount'] for c in resolved) == progress['proposedPracticeUnitsAtResolvedReferences'] == 85
allocation_ids = {c['id'] for c in all_records if c['proposal']['kind'] == 'allocation-unresolved'}
assert allocation_ids == set(progress['allocationUnresolvedIds']) and len(allocation_ids) == 7
assert progress['referencesWithBoundaryOrAllocationUnresolved'] == len(all_records) - len(resolved) == 8
assert progress['proposedPracticeUnitsAtReviewedReferences'] is None
assert progress['independentReviewComplete'] is False
assert progress['completionClaim'] is False
assert sum(len(read(d / read(d / f)['sourcePageManifest'])) for f in progress['batches']) == progress['sourcePagesReviewed'] == 95

# No application, shared reader, test or frozen ledger change may enter this checkpoint.
changed = subprocess.check_output(['git', 'diff', '--name-only', base], text=True, cwd=root).splitlines()
allowed_docs = {str((r / 'EXISTING-CARD-SOURCE-REVIEW.md').relative_to(root))}
assert all(p.startswith(str(d.relative_to(root)) + '/') or p in allowed_docs for p in changed), changed
report = {
    'checkedAt': datetime.now(timezone.utc).isoformat(), 'status': 'passed', 'sourceReviewBase': base,
    'sourcePagesVerified': len(manifest), 'retainedImagesVerifiedAgainstGit': retained,
    'newSelectedPageRendersVerified': rendered, 'sourcePdfHashesVerified': len(pdfs),
    'applicationInputsUnchanged': m['inputFiles'], 'firstReadingRecordsUnchanged': m['ledgerInputs'],
    'exactBeforeCardsCandidateJoinsAndSourceTextsMatch': True,
    'printedAllocationQuotesMatch': True, 'aggregateSourceMarksPreserved': 300,
    'unpricedActivityRetainedWithoutInventedMark': True, 'priorBatchRecordsUnchanged': True,
    'reviewedReferencesCumulative': 50, 'remainingReferences': 0,
    'proposedGroupings': 42, 'proposedUnitsAtGroupedReferences': 85,
    'allocationDecisionsOpen': 7, 'unpricedBoundaryDecisionsOpen': 1,
    'noFinalUnitCountClaimed': True, 'fullWorklistPartitionVerified': True,
    'liveCardsChanged': 0, 'independentReviewClaim': False, 'completionClaim': False
}
(d / '2021-integrity.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: v for k, v in report.items() if k not in ('applicationInputsUnchanged', 'firstReadingRecordsUnchanged')}))
