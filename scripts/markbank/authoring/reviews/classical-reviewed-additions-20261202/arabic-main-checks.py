from pathlib import Path
import subprocess, json, shutil, datetime, sys

kind = sys.argv[1]
assert kind in ['additions', 'repairs']
main = '6f71917154833a229d3119e27b0e4a9aa0149f14'
previous_main = '7f74dd3c55442628c408e616e483d1bfb4e62b11'
accepted = '04d75cfcdc77dd29030cc16f7dc02e1c7a6d61da'
r = Path('scripts/markbank/authoring/reviews/classical-reviewed-additions-20261202' if kind == 'additions' else 'scripts/markbank/authoring/reviews/classical-corrections-20261130/answer-followup-20261202')
assert shutil.disk_usage('.').free >= 8 * 1024**3, 'below 8GiB guard'
tests = ['test/markBankCardPreservation.test.ts', 'test/curriculumRegistry.test.ts', 'test/markBankDeck.test.ts', 'test/markBankCoverage.test.ts', 'test/arabicAuditSources.test.tsx', 'test/markBankSourceMaterialReader.test.tsx', 'test/markBankSourceDocument.test.ts']
if kind == 'additions':
    steps = [('canonical', ['python3', str(r/'run-generation.py'), main, 'arabic-main'])]
else:
    tests += ['test/classicalAnswerFollowup.test.tsx', 'test/classicalStudiesSourceCorrection.test.tsx', 'test/classicalAuditExamples.test.tsx', 'test/classicalAnalyticalScoring.test.tsx']
    steps = [('build', ['node', 'scripts/markbank/build-deck.mjs', 'scripts/markbank/authored/classical-studies.json']),
             ('atlas', ['node', 'scripts/atlas-model/build-ask-topics.mjs', 'classical-studies']),
             ('showcase', ['node', 'scripts/build-subject-showcase.mjs'])]
steps += [('source', ['node', str(r/'verify.mjs')] + (['--baseline-ref', main] if kind == 'additions' else [])),
          ('tests', ['npx', '--no-install', 'vitest', 'run', *tests, '--maxWorkers=1']),
          ('types', ['npm', 'run', 'typecheck:test'])]
for name, cmd in ([] if '--verify-only' in sys.argv else steps):
    if '--resume-checks' in sys.argv and name in ['canonical', 'build', 'atlas', 'showcase']:
        continue
    with (r/('arabic-main-check-'+name+'.log')).open('w') as f:
        p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    with (r/'arabic-main-check-exits.jsonl').open('a') as f:
        f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'step':name, 'exitCode':p.returncode})+'\n')
    print(kind, name, p.returncode, flush=True)
    if p.returncode:
        print((r/('arabic-main-check-'+name+'.log')).read_text()[-6000:])
        raise SystemExit(p.returncode)
    if name == 'build':
        assert 'built 516 cards, dropped 0' in (r/'arabic-main-check-build.log').read_text()
paths = ['scripts/markbank/authored/classical-studies.json', 'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts', 'scripts/atlas-model/filings/classical-studies.json', 'data/atlasModel/classical-studies.json', 'components/MarkBank/figures-classical-studies.json']
for path in paths:
    assert Path(path).read_bytes() == subprocess.check_output(['git', 'show', accepted+':'+path]), path
incoming = subprocess.check_output(['git', 'diff', '--name-only', previous_main, main], text=True).splitlines()
for path in incoming:
    if path == 'scripts/markbank/coverage-baseline.json':
        current = json.loads(Path(path).read_text())
        expected = json.loads(subprocess.check_output(['git', 'show', main+':'+path]))
        accepted_baseline = json.loads(subprocess.check_output(['git', 'show', accepted+':'+path]))
        assert current['classical-studies'] == accepted_baseline['classical-studies']
        assert {k:v for k,v in current.items() if k != 'classical-studies'} == {k:v for k,v in expected.items() if k != 'classical-studies'}
    else:
        assert Path(path).read_bytes() == subprocess.check_output(['git', 'show', main+':'+path]), path
(r/'arabic-main-integration.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'main':main, 'acceptedSource':accepted, 'cards':625 if kind=='additions' else 516, 'allAcceptedObjectsOrderJoinsFiguresExact':True, 'incomingFilesExactMain':incoming, 'checks':'arabic-main-check-exits.jsonl', 'liveVerified':False},indent=2)+'\n')
print(kind, 'exact reviewed source and all fourteen incoming main files (subject-specific baseline union) PASS', flush=True)
