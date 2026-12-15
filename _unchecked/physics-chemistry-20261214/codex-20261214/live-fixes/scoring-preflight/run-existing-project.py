"""Run the real scorer in its existing project; remove only our exact temporary test."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

O = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
target = R / 'test/pcLiveTitrationPreflight.test.ts'
assert not target.exists()
source = (O / 'titrationPreflight.test.ts').read_text()
source = source.replace("import canonicalTrial from '../live-titration-scoring-cards.json';",
    "import { readFileSync } from 'node:fs';\nconst canonicalTrial = JSON.parse(readFileSync(" +
    json.dumps(str(O.parent / 'live-titration-scoring-cards.json')) + ", 'utf8'));" )
before = subprocess.check_output(['git', 'write-tree'], cwd=R, text=True).strip()
target.write_text(source)
expected_sha = hashlib.sha256(target.read_bytes()).hexdigest()
try:
    result = subprocess.run([str(R / 'node_modules/.bin/vitest'), 'run',
        'test/pcLiveTitrationPreflight.test.ts', '--maxWorkers=1', '--reporter=json',
        '--outputFile=' + str(O / 'results-existing-project.json')], cwd=R)
finally:
    assert hashlib.sha256(target.read_bytes()).hexdigest() == expected_sha, 'Temporary test changed; preserve it for review'
    target.unlink()
    assert subprocess.check_output(['git', 'write-tree'], cwd=R, text=True).strip() == before
sys.exit(result.returncode)
