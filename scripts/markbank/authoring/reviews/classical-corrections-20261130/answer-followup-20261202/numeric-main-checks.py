from pathlib import Path
import subprocess, json, shutil, datetime, sys

r = Path('scripts/markbank/authoring/reviews/classical-corrections-20261130/answer-followup-20261202')
main = '809a31e063b3a1290edac3d853408610e9dcdea5'
accepted = 'a84760dab1f93da2da4370118636fd900d6a3fe6'
assert shutil.disk_usage('.').free >= 8 * 1024**3, 'below 8GiB guard'
steps = [
    ('build', ['node', 'scripts/markbank/build-deck.mjs', 'scripts/markbank/authored/classical-studies.json']),
    ('atlas', ['node', 'scripts/atlas-model/build-ask-topics.mjs', 'classical-studies']),
    ('showcase', ['node', 'scripts/build-subject-showcase.mjs']),
    ('source', ['node', str(r / 'verify.mjs')]),
    ('tests', ['npx', '--no-install', 'vitest', 'run',
               'test/classicalAnswerFollowup.test.tsx', 'test/classicalStudiesSourceCorrection.test.tsx',
               'test/classicalAuditExamples.test.tsx', 'test/classicalAnalyticalScoring.test.tsx',
               'test/classicalStudiesExamTopics.test.ts', 'test/markBankCardPreservation.test.ts',
               'test/curriculumRegistry.test.ts', 'test/markBankCoverage.test.ts',
               'test/subjectShowcase.test.ts', 'test/markBankAssessmentStates.test.tsx',
               'test/markBankNoticeRow.test.tsx', '--maxWorkers=1']),
    ('types', ['npm', 'run', 'typecheck:test']),
]
for name, cmd in ([] if '--verify-only' in sys.argv else steps):
    with (r / ('numeric-main-' + name + '.log')).open('w') as f:
        p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    with (r / 'numeric-main-exits.jsonl').open('a') as f:
        f.write(json.dumps({'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                            'step': name, 'exitCode': p.returncode}) + '\n')
    print(name, p.returncode, flush=True)
    if p.returncode:
        print((r / ('numeric-main-' + name + '.log')).read_text()[-6000:])
        raise SystemExit(p.returncode)
    if name == 'build':
        assert 'built 516 cards, dropped 0' in (r / 'numeric-main-build.log').read_text()

paths = ['scripts/markbank/authored/classical-studies.json',
         'components/MarkBank/cards/classical-studies/higher.ts',
         'components/MarkBank/cards/classical-studies/ordinary.ts',
         'scripts/atlas-model/filings/classical-studies.json', 'data/atlasModel/classical-studies.json']
for path in paths:
    assert Path(path).read_bytes() == subprocess.check_output(['git', 'show', accepted + ':' + path]), path
incoming = subprocess.check_output(['git', 'diff', '--name-only',
    '723187026853809ae985a90e939676ff634baa01', main], text=True).splitlines()
for path in incoming:
    assert Path(path).read_bytes() == subprocess.check_output(['git', 'show', main + ':' + path]), path
(r / 'numeric-main-integration.json').write_text(json.dumps({
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'main': main,
    'acceptedSource': accepted, 'all516ObjectsOrderJoinsExact': True,
    'exactSourcePaths': paths, 'incomingFilesExactMain': incoming,
    'checks': 'numeric-main-exits.jsonl', 'liveVerified': False,
    'schemeOnlyTotalConfirmation': 'pending',
}, indent=2) + '\n')
print('All 516 accepted objects and joins exact; all incoming main files exact.', flush=True)
