"""Run the actual existing scorer with canonical precaution-award rows; protect index/test file."""
import hashlib
import subprocess
import sys
from pathlib import Path

O = Path(__file__).parent
R = Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
target = R / 'test/pcLivePrecautionPreflight.test.ts'
assert not target.exists()
before = subprocess.check_output(['git', 'write-tree'], cwd=R, text=True).strip()
target.write_text((O / 'precautionPreflight.test.ts').read_text())
expected_sha = hashlib.sha256(target.read_bytes()).hexdigest()
try:
    result = subprocess.run([str(R / 'node_modules/.bin/vitest'), 'run',
        'test/pcLivePrecautionPreflight.test.ts', '--maxWorkers=1', '--reporter=json',
        '--outputFile=' + str(O / 'precaution-results-existing-project.json')], cwd=R)
finally:
    assert hashlib.sha256(target.read_bytes()).hexdigest() == expected_sha, 'Temporary test changed; preserve it'
    target.unlink()
    assert subprocess.check_output(['git', 'write-tree'], cwd=R, text=True).strip() == before
sys.exit(result.returncode)
