"""Full-object proof for strict regeneration of the independently reviewed release."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

base = '3a3313d425c1a2f80625d8b827b4828a758295b8'
paths = ['components/MarkBank/cards/applied-maths/' + name for name in
         ['reviewed.json', 'higher.ts', 'ordinary.ts', 'reviewed.ts']]
paths.append('data/examTopics/applied-mathematics-reviewed-questions.json')
proof = {'reviewedHead': base, 'files': {}, 'everyCardFieldAndOrderPreserved': True}
for path in paths:
    before = subprocess.check_output(['git', 'show', f'{base}:{path}'])
    after = Path(path).read_bytes()
    assert after == before, f'Regenerated content differs from independent source review: {path}'
    proof['files'][path] = hashlib.sha256(after).hexdigest()
proof['reviewedCards'] = len(json.loads(Path(paths[0]).read_text()))
for path in ['components/MarkBank/cards/sizes.json', 'scripts/markbank/coverage-baseline.json']:
    before = json.loads(subprocess.check_output(['git', 'show', f'{base}:{path}']))
    after = json.loads(Path(path).read_text())
    assert before['applied-maths'] == after['applied-maths'], f'Applied Maths baseline changed: {path}'
print(json.dumps(proof, indent=2))
Path(sys.argv[1]).write_text(json.dumps(proof, indent=2) + '\n')
