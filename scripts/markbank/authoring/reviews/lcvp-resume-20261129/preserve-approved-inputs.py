"""Preserve approved LCVP source packets without changing application data.

Run from the repository root. Original approvals are immutable. The imported
reader verifies each payload hash, every live before-card and total marks.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('--plans', type=Path, required=True)
args = parser.parse_args()
repo = Path.cwd()
out = Path(__file__).resolve().parent / 'approved-inputs'
source = args.plans / 'REVIEW/2026-11-19-lcvp-approved-integration'
spec = importlib.util.spec_from_file_location('frozen_approved_packets', source / 'approved_packets.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.P = args.plans.resolve()
module.LANE = repo
main, raw, before, byid, pairs, filings, packets = module.load_packets()
digest = lambda data: hashlib.sha256(data).hexdigest()
copied = {}

def save(relative, value):
    path = out / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def preserve(path, relative):
    target = out / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, target)
    assert path.read_bytes() == target.read_bytes()
    copied[str(relative)] = {'source': str(path), 'sha256': digest(target.read_bytes()), 'bytes': target.stat().st_size}

# Preserve the original reading/filing records with their original authors and
# timestamps. Copying them is not a new independent reading or fresh approval.
for packet in packets:
    folder = Path(packet['folder'])
    for path in sorted(folder.rglob('*')):
        if path.is_file() and path.suffix.lower() in {'.json', '.md', '.txt', '.py'}:
            preserve(path, Path('packets') / folder.name / path.relative_to(folder))

for name in ['approved_packets.py', 'approval-register.json', 'source-bindings.json', 'paper-ask-ledger.json', 'paper-ask-main-comparison.json']:
    preserve(source / name, Path('original-integration') / name)

recovery = args.plans / 'REVIEW/2026-11-20-lcvp-approved-builder-recovery'
for path in sorted(recovery.iterdir()):
    if path.is_file() and path.suffix in {'.json', '.md', '.txt', '.patch', '.mjs'}:
        preserve(path, Path('original-builder-diagnosis') / path.name)

wording = args.plans / 'REVIEW/2026-11-20-lcvp-two-source-wording-amendments'
for name in ['proposal.json', 'proposed-cards.json', 'approval-request.json', 'second-reader-exact-audit.json', 'SECOND-READER-AUDIT.md']:
    preserve(wording / name, Path('wording-review') / name)

bindings = json.loads((source / 'source-bindings.json').read_text())
assert {item['cardId'] for item in bindings} == set(filings)
years = []
for year in sorted({p['before']['year'] for p in pairs}):
    selected = [p for p in pairs if p['before']['year'] == year]
    after = [c for p in selected for c in p['after']]
    ids = {c['id'] for c in after}
    payload = {
        'year': year,
        'scope': 'Approved correction subset only; not the whole sitting denominator.',
        'beforeCards': len(selected),
        'resultingAsks': len(after),
        'sameMarks': sum(c['totalMarks'] for c in after),
        'pairs': selected,
        'filings': {key: value for key, value in filings.items() if key in ids},
        'sourceBindings': [b for b in bindings if b['cardId'] in ids],
        'appliedToApplication': False,
    }
    save(Path('sittings') / f'{year}.json', payload)
    years.append({key: payload[key] for key in ['year', 'beforeCards', 'resultingAsks', 'sameMarks']})

approved_after = [c for p in pairs for c in p['after']]
save(Path('effective-approved-cards.json'), approved_after)
save(Path('effective-approved-pairs.json'), pairs)
save(Path('effective-approved-filings.json'), filings)
save(Path('preservation-manifest.json'), {
    'main': main,
    'mainAuthoredSha256': digest(raw),
    'mainCards': len(before),
    'all81BeforeCardsMatchMain': True,
    'approvedBeforeCards': len(pairs),
    'approvedResultingAsks': len(approved_after),
    'sameMarks': sum(c['totalMarks'] for c in approved_after),
    'sittings': years,
    'files': copied,
    'appliedToApplication': False,
    'limits': [
        'This is preservation and current-main comparison, not whole-generator or UI clearance.',
        'Historical reading records retain their dates; no new independent-reader claim.',
        'The source wording drafts are preserved separately and are not applied to approved payloads.',
        'Shared criterion-parts validation, filing evidence and current source/UI checks remain to be resolved.',
    ],
})
print(json.dumps({'main': main, 'filesPreserved': len(copied), 'approvedAsks': len(approved_after), 'sameMarks': sum(c['totalMarks'] for c in approved_after), 'sittings': years}, indent=2))
