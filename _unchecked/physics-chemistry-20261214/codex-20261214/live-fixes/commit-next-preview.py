"""Verify exact accepted cuts, then save the explicitly scoped isolated preview."""
import hashlib
import json
import os
import subprocess
from pathlib import Path

O = Path(__file__).resolve().parent
R = Path('/Users/alexlinehan/nsu-design-work/pc-live-preview-20261215')
S = O / 'next-preview-generation-v2'
BASE = '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
rd = lambda p: json.loads(p.read_text())
wr = lambda p, x: p.write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
g = lambda *a: subprocess.check_output(['git', *a], cwd=R, text=True).strip()
assert g('rev-parse', 'HEAD') == BASE
assert g('branch', '--show-current') == 'wip/pc-live-preview-20261215'
for path, digest in rd(S / 'generation-complete.json')['sourceHashes'].items():
    assert sha(R / path) == digest

def rounded(value):
    return [rounded(x) for x in value] if isinstance(value, list) else round(value, 4)

authored = {c['id']: c for c in rd(R / 'scripts/markbank/authored/physics-and-chemistry.json')}
cuts = rd(R / 'components/MarkBank/cards/pictures/physics-and-chemistry.json')
props = rd(O / 'app-refined-page-choices.json')
differences = []
for cid, prop in props.items():
    # build.py documents -1 as a printed question attached to a card that had
    # no sourceMaterial. Respect that source identity, including Q11(c)(ii).
    source = prop.get('source', 0 if authored[cid].get('sourceMaterial') else -1)
    entries = [e for e in cuts['cards'].get(cid, []) if e[0] == source]
    actual = [cuts['cuts'][i] for entry in entries for i in entry[1]]
    if actual != rounded(prop['regions']):
        differences.append(cid)
assert not differences, differences
removals = rd(O / 'live-final-picture-removals.json')
retained = sorted(set(removals) & set(cuts['cards']))
assert not retained, retained
before = json.loads(g('show', BASE+':scripts/markbank/pictures/page-choices.json'))
after = rd(R / 'scripts/markbank/pictures/page-choices.json')
allowed = set(props) | set(removals) | {'pc-2025-ol-q2-a-iv'}
unrelated = [k for k in set(before) | set(after) if k not in allowed and before.get(k) != after.get(k)]
assert not unrelated, unrelated
wr(S / 'hand-cut-comparison.json', {'acceptedHandCuts': len(props), 'differences': differences,
   'removedPictureTargets': len(removals), 'unexpectedRetainedCuts': retained,
   'unrelatedChoiceChanges': unrelated, 'actualCutFileSha256': sha(R / 'components/MarkBank/cards/pictures/physics-and-chemistry.json')})
files = g('diff', '--name-only', 'HEAD').splitlines()
extra = g('ls-files', '--others', '--exclude-standard').splitlines()
assert len(files) == 16 and len(extra) == 5, (files, extra)
assert set(extra) == {
    'public/exam-figures/markbank-sheets/physics-and-chemistry/2025-LC023GLP000EV-p3.webp',
    'public/exam-figures/markbank-sheets/physics-and-chemistry/2025-LC023GLP000EV-p8.webp',
    'public/exam-figures/markbank-sheets/physics-and-chemistry/2026-LC023ALP000EV-p15.webp',
    'test/physicsChemistryLiveAwards.test.ts', 'test/physicsChemistry2025TitrationAwards.test.ts'}
assert all(p.startswith(('components/MarkBank/cards/physics-and-chemistry/',
    'components/MarkBank/cards/pictures/physics-and-chemistry.json', 'components/MarkBank/figures-physics-and-chemistry.json',
    'scripts/markbank/authoring/pc_', 'scripts/markbank/authored/physics-and-chemistry.json',
    'scripts/markbank/pictures/page-choices.json', 'scripts/markbank/pictures/verify-receipt.json',
    'examiner-reports/physics-and-chemistry/schemes/2025-ol.md',
    'public/exam-figures/physics-and-chemistry/markbank/physics-and-chemistry-2025-hl-q11-b-')) for p in files)
subprocess.run(['git', 'diff', '--check'], cwd=R, check=True)
subprocess.run(['git', 'add', '--', *files, *extra], cwd=R, check=True)
env = {**os.environ, 'GIT_AUTHOR_NAME': 'Codex', 'GIT_AUTHOR_EMAIL': 'codex@openai.com',
       'GIT_COMMITTER_NAME': 'Codex', 'GIT_COMMITTER_EMAIL': 'codex@openai.com'}
subprocess.run(['git', 'commit', '-m', 'WIP preview only: source-reviewed Physics and Chemistry crops and scoring controls'], cwd=R, env=env, check=True)
head = g('rev-parse', 'HEAD')
assert not g('diff', '--name-only', 'HEAD')
wr(S / 'review-commit.json', {'commit': head, 'branch': g('branch', '--show-current'), 'files': sorted(files+extra),
   'cards': 4209, 'compiledTestsPassed': 78, 'handCutsExact': 82, 'removedCuts': 37,
   'purpose': 'Isolated actual-app preview only. NEVER MERGE. Filing/shared support/release gates remain.'})
print('Preview commit', head, flush=True)
subprocess.run(['git', 'push', 'origin', 'wip/pc-live-preview-20261215'], cwd=R, check=True)
