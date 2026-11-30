"""Complete batch checks, serialized by heavy.sh; remove build output."""
from pathlib import Path
import datetime, json, os, re, shutil, subprocess

root = Path.cwd()
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip() == 'codex/lcvp-batch5-20261130'
out = root / ('tmp/lcvp-batch5/full-' + datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
out.mkdir(parents=True)
results = []

def run(name, command):
    power = subprocess.check_output(['pmset','-g','batt'],text=True)
    charge = re.search(r'(\d+)%',power)
    assert 'AC Power' in power or (charge and int(charge[1]) > 25), 'Hold new heavy commands at 25%'
    with (out / (name + '.log.txt')).open('w') as log:
        result = subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
    results.append({'check':name,'exitCode':result.returncode})
    print(name,result.returncode,flush=True)
    if result.returncode: print((out / (name + '.log.txt')).read_text()[-10000:],flush=True)

tests = sorted(set(str(p) for pattern in ['markBankLcvp*.test.*','lcvp*.test.*','linkModules*.test.*'] for p in (root/'test').glob(pattern)))
tests += ['test/markBankVideoMaterial.test.tsx','test/markBankHostedAudio.test.tsx','test/atlasModelChecks.test.ts','test/atlasModelLink.test.ts',
    'test/studyclixQuestionParity.test.ts','test/markBankCardPreservation.test.ts','test/markBankDeck.test.ts',
    'test/markBankCoverage.test.ts','test/curriculumRegistry.test.ts','test/paperTrailAnswers.test.ts',
    'test/paperTrailTopics.test.ts','test/paperTrailSyllabus.test.ts','test/subjectShowcase.test.ts','test/askThePapers.test.tsx']
run('subject-tests',['node','node_modules/vitest/vitest.mjs','run',*tests,'--maxWorkers=1','--pool=threads'])
run('typecheck',['npm','run','typecheck'])
run('typecheck-test',['npm','run','typecheck:test'])
try:
    run('build',['npm','run','build'])
finally:
    shutil.rmtree(root/'dist',ignore_errors=True)
report = dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),results=results,
    distRemoved=not (root/'dist').exists(), tests=tests)
(out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
print(str(out),flush=True)
raise SystemExit(any(r['exitCode'] for r in results))
