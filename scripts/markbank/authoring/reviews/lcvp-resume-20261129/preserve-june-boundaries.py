"""Preserve four source-boundary reviews without altering live cards."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import copy
import hashlib
import json
import shutil
import subprocess
import fitz

parser = argparse.ArgumentParser()
parser.add_argument('--plans', type=Path, required=True)
args = parser.parse_args()
here = Path(__file__).resolve().parent
git = lambda *a: subprocess.check_output(['git', *a])
main = git('rev-parse', 'origin/main').decode().strip()
live = {c['id']: c for c in json.loads(git('show', main + ':scripts/markbank/authored/lcvp.json'))}
approved = json.loads((here / 'approved-inputs/effective-approved-pairs.json').read_text())
approved_ids = {p['before']['id'] for p in approved}
old_index = json.loads((args.plans / 'REVIEW/2026-11-19-codex-third-reading-index/full-census-index.json').read_text())
selected = set(old_index['boundaryCases'])
assert not selected & approved_ids
configuration = {
    2023: {
        'pages': {'paper': [26, 30], 'scheme': [15, 16, 18]},
        'workingCount': 52,
        'cases': [
            {'id': 'lcvp-2023-cl-c4c', 'workingAsks': 4, 'workingMarks': [2, 2, 2, 2], 'reason': 'The paper names four fixed Ps. The scheme gives two marks for each P, with no marks for headings. Final 19 November named-item rule supports four asks.'},
            {'id': 'lcvp-2023-cl-c5d', 'workingAsks': 2, 'workingMarks': [3, 6], 'reason': 'The paper prints the employer-action question and a separate Explain your answers instruction. The scheme distinguishes one statement mark and two expansion marks for each of three answers.'},
        ],
    },
    2025: {
        'pages': {'paper': [10, 19], 'scheme': [6, 10]},
        'workingCount': 52,
        'cases': [
            {'id': 'lcvp-2025-cl-b1', 'workingAsks': 1, 'workingMarks': [6], 'reason': 'All four named SWOT categories are required, but the scheme prints only the unassigned vector (2+2+1+1). Retain a whole six-mark question unless the coordinator can establish category-specific allocation from the original source. Do not invent best-two scoring or preserve confidence-only hold wording.'},
            {'id': 'lcvp-2025-cl-c2b', 'workingAsks': 2, 'workingMarks': [3, 3], 'reason': 'The paper prints separate List and Explain instructions. The scheme gives 3@2m (1+1) and supplies some importance explanations; retain all printed material and scope the fixed missing-answer notice to the unsupplied explanations.'},
        ],
    },
}
for year, config in configuration.items():
    folder = args.plans / f'REVIEW/2026-11-19-lcvp-{year}-full-source-census'
    out = here / f'{year}-june-boundary-review'
    out.mkdir(exist_ok=True)
    copies = {}
    for name in ['census-root-frozen.json', 'census-second-reader.json', 'source-before-matching.json', 'reader-comparison.json', 'third-reader-input.json']:
        data = (folder / name).read_bytes()
        (out / name).write_bytes(data)
        copies[name] = hashlib.sha256(data).hexdigest()
    root = json.loads((folder / 'census-root-frozen.json').read_text())
    second = json.loads((folder / 'source-before-matching.json').read_text())
    sources = []
    for role, pages in config['pages'].items():
        kind = 'exampapers' if role == 'paper' else 'markingschemes'
        source = Path(f'paper-trail-corpus/{kind}/{year}/LC462CLP000EV.pdf')
        data = source.read_bytes()
        pdf = fitz.open(source)
        sources.append({'role': role, 'path': str(source), 'sha256': hashlib.sha256(data).hexdigest(), 'pagesReadThisReview': pages})
        for page in pages:
            (out / f'{role}-page-{page}.txt').write_text(pdf[page - 1].get_text())
    contacts = Path(f'tmp/lcvp-resume-20261129/{year}-main')
    shutil.copytree(contacts, out / 'contacts', dirs_exist_ok=True)
    for case in config['cases']:
        case['currentLiveCard'] = live[case['id']]
        case['previousDifference'] = next(c for c in old_index['cases'] if c['existingId'] == case['id'])
        case['includedIn128ApprovedAsks'] = False
        case['coordinatorDecision'] = None
        case['applicationChange'] = False
    report = {
        'reviewedAt': datetime.now(timezone.utc).isoformat(), 'year': year,
        'scope': 'Fresh original-page check of unresolved boundaries; earlier full-paper readings preserved with their original dates.',
        'observedMain': main,
        'originalFirstCount': len(root['rows']),
        'originalSecondCount': sum(len(r['asks']) for r in second['rows']),
        'workingSourceCountForCoordinatorReview': config['workingCount'],
        'offeredMarks': root['marksOffered'],
        'sources': sources, 'originalEvidenceHashes': copies,
        'cases': config['cases'],
        'visualReview': {'allContactSheetsSeen': True, 'count': len(list((out / 'contacts').glob('*.jpg')))},
        'limits': [
            'Working source counts are not coordinator decisions or authority to change live marks.',
            'None of these four cards is in the 128-ask approved correction set.',
            'Any new live-card split needs a concrete review payload and Alex approval before application under the 29 November instruction.',
            'QuestionTotal must retain the printed whole-question total; it must never be described as a confidence-only hold.',
        ],
    }
    (out / 'source-boundary-review.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(year, 'working source count', config['workingCount'], 'offered marks', root['marksOffered'], 'no live change')
