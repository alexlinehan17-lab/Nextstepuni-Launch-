import json
import subprocess
from pathlib import Path

r = Path('scripts/markbank/authoring/reviews/classical-2024-ordinary-guidance-20261202')
steps = [
    ('author', ['python3', 'scripts/markbank/authoring/classical_2024_ordinary_guidance_20261202.py'], 0),
    ('build', ['node', 'scripts/markbank/build-deck.mjs', 'scripts/markbank/authored/classical-studies.json'], 0),
    ('atlas', ['node', 'scripts/atlas-model/build-ask-topics.mjs', 'classical-studies'], 0),
    ('reconcile', ['python3', 'scripts/markbank/authoring/reconcile.py', 'classical-studies', '--baseline', 'write', '--json', str(r / 'measurement.json')], 120),
    ('verify', ['node', str(r / 'verify.mjs'), '--refresh-preservation-pin'], 0),
    ('atlas-presence', ['env', 'ATLAS_MISSES_WRITE=1', 'npx', '--no-install', 'vitest', 'run', 'test/atlasModelChecks.test.ts', '-t', 'runs both checks across every subject', '--maxWorkers=1'], 0),
    ('showcase', ['node', 'scripts/build-subject-showcase.mjs'], 0),
    ('tests', ['npx', '--no-install', 'vitest', 'run', 'test/classical2024OrdinaryGuidance.test.ts', 'test/classical2024HigherGuidance.test.ts', 'test/classical2025HigherGuidance.test.ts', 'test/classical2025OrdinaryGuidance.test.ts', 'test/classical2025OrdinaryTopicFiling.test.ts', 'test/classicalStudiesExamTopics.test.ts', 'test/markBankCardPreservation.test.ts', 'test/markBankCoverage.test.ts', 'test/atlasModelChecks.test.ts', 'test/subjectShowcase.test.ts', '--maxWorkers=1'], 0),
    ('types', ['npm', 'run', 'typecheck:test'], 0),
    ('lint', ['npm', 'run', 'lint'], 0),
]
for name, cmd, expected in steps:
    with (r / ('' + name + '.log')).open('w') as stream:
        result = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT)
    with (r / 'exits.jsonl').open('a') as stream:
        stream.write(json.dumps({'step': name, 'exitCode': result.returncode}) + '\n')
    print(name, result.returncode, flush=True)
    if result.returncode != expected:
        print((r / ('' + name + '.log')).read_text()[-5000:])
        raise SystemExit(1)
    if name == 'build':
        assert 'built 625 cards, dropped 0' in (r / 'build.log').read_text()
