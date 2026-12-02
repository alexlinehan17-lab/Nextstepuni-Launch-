"""Fingerprint the exact combined files; retain the reviewed per-paper ledgers.

This is not a new paper census. metadata-resolution.json identifies the immutable
source readings replayed for the disjoint Russian/LCVP changes. Arabic retains its
own completed-snapshot measurement, including its openly unfinished older years.
"""
import json
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root / 'scripts/markbank/authoring'))
from reconcile import content_hash, refs_hash  # noqa: E402

path = root / 'scripts/markbank/coverage-baseline.json'
baseline = json.loads(path.read_text())
for subject in ('russian', 'lcvp', 'arabic'):
    baseline[subject]['contentHash'] = content_hash(subject)
    baseline[subject]['refsHash'] = refs_hash(subject)
path.write_text(json.dumps(baseline, indent=2, sort_keys=True) + '\n')
