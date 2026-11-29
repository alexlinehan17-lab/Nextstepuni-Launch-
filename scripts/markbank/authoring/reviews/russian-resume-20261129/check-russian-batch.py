"""Run the four-sitting checks under tools/heavy.sh; delete this worktree's dist."""
from pathlib import Path
import datetime
import json
import shutil
import subprocess

root = Path.cwd()
assert root.name == 'Nextstepuni-Russian-Release-20261119'
out = root / 'tmp/russian-release/batch-5-20261129'
out.mkdir(parents=True, exist_ok=True)
results = []

def run(name, command):
    assert shutil.disk_usage(root).free >= 8 * 1024 ** 3, 'Free disk below 8 GiB'
    with (out / f'{name}.log').open('w') as log:
        result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
    results.append({'check': name, 'exitCode': result.returncode})
    print(name, result.returncode, flush=True)
    if result.returncode:
        print((out / f'{name}.log').read_text()[-8000:], flush=True)

tests = sorted(str(p) for p in (root / 'test').glob('russian*.test.*'))
tests += ['test/atlasModelChecks.test.ts', 'test/atlasModelLink.test.ts', 'test/studyclixQuestionParity.test.ts',
          'test/markBankCardPreservation.test.ts', 'test/markBankDeck.test.ts', 'test/markBankCoverage.test.ts',
          'test/curriculumRegistry.test.ts', 'test/paperTrailAnswers.test.ts', 'test/paperTrailTopics.test.ts',
          'test/subjectShowcase.test.ts', 'test/askThePapers.test.ts']
run('subject-tests', ['node', 'node_modules/vitest/vitest.mjs', 'run', *tests, '--maxWorkers=1', '--pool=threads'])
run('typecheck', ['npm', 'run', 'typecheck'])
run('typecheck-test', ['npm', 'run', 'typecheck:test'])
try:
    run('build', ['npm', 'run', 'build'])
finally:
    shutil.rmtree(root / 'dist', ignore_errors=True)
report = {'checkedAt': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
          'results': results, 'distRemoved': not (root / 'dist').exists()}
(out / 'results.json').write_text(json.dumps(report, indent=2) + '\n')
raise SystemExit(any(x['exitCode'] for x in results))
