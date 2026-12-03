from pathlib import Path
import subprocess, json, shutil, datetime, sys

kind = sys.argv[1]
assert kind in ['additions', 'repairs']
main = '7f74dd3c55442628c408e616e483d1bfb4e62b11'
previous_main = 'eb96c1971bf16efe5b6e7ea3334e6c432519dc35'
accepted = 'fa0dd52e7424d2f8f43c1730781604d86998bc64' if kind == 'additions' else '5a5de4c5474042522df8ba53e9eaf6e5018f34a0'
r = Path('scripts/markbank/authoring/reviews/classical-reviewed-additions-20261202' if kind == 'additions' else 'scripts/markbank/authoring/reviews/classical-corrections-20261130/answer-followup-20261202')
assert shutil.disk_usage('.').free >= 8 * 1024**3, 'below 8GiB guard'
tests = ['test/markBankCardPreservation.test.ts', 'test/curriculumRegistry.test.ts', 'test/markBankDeck.test.ts', 'test/classicalStudiesExamTopics.test.ts', 'test/markBankCoverage.test.ts', 'test/subjectShowcase.test.ts', 'test/lithuanianSourceContext.test.ts', 'test/atlasSharedTopicLabel.test.ts', 'test/paperTrailNavigation.test.tsx', 'test/reviseByTopic.smoke.test.tsx']
if kind == 'additions':
    tests += ['test/lithuanianAnswerServing.test.ts']
    steps = [('canonical', ['python3', str(r/'run-generation.py'), main, 'lithuanian-main'])]
else:
    tests += ['test/classicalAnswerFollowup.test.tsx', 'test/classicalStudiesSourceCorrection.test.tsx', 'test/classicalAuditExamples.test.tsx', 'test/classicalAnalyticalScoring.test.tsx']
    steps = [('build', ['node', 'scripts/markbank/build-deck.mjs', 'scripts/markbank/authored/classical-studies.json']),
             ('atlas', ['node', 'scripts/atlas-model/build-ask-topics.mjs', 'classical-studies']),
             ('showcase', ['node', 'scripts/build-subject-showcase.mjs'])]
steps += [('source', ['node', str(r/'verify.mjs')] + (['--baseline-ref', main] if kind == 'additions' else [])),
          ('tests', ['npx', '--no-install', 'vitest', 'run', *tests, '--maxWorkers=1']),
          ('types', ['npm', 'run', 'typecheck:test'])]
if '--deck-only' in sys.argv:
    steps = [(name, ['npx', '--no-install', 'vitest', 'run', 'test/markBankDeck.test.ts', '--maxWorkers=1'] if name == 'tests' else cmd) for name, cmd in steps]
for name, cmd in ([] if '--verify-only' in sys.argv else steps):
    if '--resume-checks' in sys.argv and name in ['canonical', 'build', 'atlas', 'showcase']:
        continue
    with (r/('lithuanian-main-check-'+name+'.log')).open('w') as f:
        p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    with (r/'lithuanian-main-check-exits.jsonl').open('a') as f:
        f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'step':name, 'exitCode':p.returncode})+'\n')
    print(kind, name, p.returncode, flush=True)
    if p.returncode:
        print((r/('lithuanian-main-check-'+name+'.log')).read_text()[-6000:])
        raise SystemExit(p.returncode)
    if name == 'build':
        assert 'built 516 cards, dropped 0' in (r/'lithuanian-main-check-build.log').read_text()
paths = ['scripts/markbank/authored/classical-studies.json', 'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts', 'scripts/atlas-model/filings/classical-studies.json', 'data/atlasModel/classical-studies.json']
figure_map = 'components/MarkBank/figures-classical-studies.json'
if kind == 'additions':
    paths.append(figure_map)
else:
    # This map is introduced only by the separate109 additions. The516-card
    # repair source has source readers; do not import new assets to satisfy a
    # verification assumption. Prove the absence in both accepted and current.
    assert not Path(figure_map).exists()
    assert subprocess.run(['git', 'cat-file', '-e', accepted+':'+figure_map], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0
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
(r/'lithuanian-main-integration.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'main':main, 'acceptedSource':accepted, 'cards':625 if kind=='additions' else 516, 'allAcceptedObjectsOrderJoinsFiguresExact':True, 'incomingFilesExactMain':incoming, 'checks':'lithuanian-main-check-exits.jsonl', 'liveVerified':False},indent=2)+'\n')
print(kind, 'exact reviewed source and all nine incoming main files (subject-specific baseline union) PASS', flush=True)
