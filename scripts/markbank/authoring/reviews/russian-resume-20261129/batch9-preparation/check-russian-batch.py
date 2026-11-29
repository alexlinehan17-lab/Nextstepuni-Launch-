"""Run the final-sitting checks under tools/heavy.sh; delete this worktree's dist."""
from pathlib import Path
import datetime
import json
import os
import re
import shutil
import subprocess

root = Path.cwd()
assert root.name == 'Nextstepuni-Russian-Release-20261119'
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip() == 'codex/russian-batch9-20261129'
out = root / 'tmp/russian-release/batch-9-20261129'
out.mkdir(parents=True, exist_ok=True)
results = []

def run(name, command, env=None):
    # Alex withdrew the disk-space stop rule on 29 November.
    power = subprocess.check_output(['pmset', '-g', 'batt'], text=True)
    charge = re.search(r'(\d+)%', power)
    assert 'AC Power' in power or (charge and int(charge[1]) > 25), power
    with (out / f'{name}.log').open('w') as log:
        result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})})
    results.append({'check': name, 'exitCode': result.returncode})
    print(name, result.returncode, flush=True)
    if result.returncode:
        print((out / f'{name}.log').read_text()[-8000:], flush=True)

known_path = root / 'test/fixtures/atlasModelKnownMisses.json'
known_before = json.loads(known_path.read_text())
run('known-misses', ['node','node_modules/vitest/vitest.mjs','run','test/atlasModelChecks.test.ts',
    '-t','runs both checks across every subject','--maxWorkers=1','--pool=threads'], env={'ATLAS_MISSES_WRITE':'1'})
known_after = json.loads(known_path.read_text())
for direction in ['cards','questions']:
    assert {k:v for k,v in known_before[direction].items() if k!='russian'} == {k:v for k,v in known_after[direction].items() if k!='russian'}
(out/'atlas-misses-change.json').write_text(json.dumps({
    'before':{d:known_before[d]['russian'] for d in ['cards','questions']},
    'after':{d:known_after[d]['russian'] for d in ['cards','questions']},
    'allOtherSubjectKnownMissesIdentical':True},indent=2)+'\n')

tests = sorted(str(p) for p in (root / 'test').glob('russian*.test.*'))
tests += ['test/atlasModelChecks.test.ts', 'test/atlasModelLink.test.ts', 'test/studyclixQuestionParity.test.ts',
          'test/markBankCardPreservation.test.ts', 'test/markBankDeck.test.ts', 'test/markBankCoverage.test.ts',
          'test/curriculumRegistry.test.ts', 'test/paperTrailAnswers.test.ts', 'test/paperTrailTopics.test.ts',
          'test/subjectShowcase.test.ts', 'test/askThePapers.test.tsx']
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
