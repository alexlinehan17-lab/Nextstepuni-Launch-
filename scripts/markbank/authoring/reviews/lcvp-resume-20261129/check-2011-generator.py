"""Run the unchanged current-main builder on a selected review-only fixture.

Must run through tools/heavy.sh. A child OS sandbox confines writes to scratch
and denies network access. This is selected-fixture evidence, not release QA.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import traceback

parser = argparse.ArgumentParser()
parser.add_argument('--plans', type=Path, required=True)
parser.add_argument('--review-dir', default='2011-corrected-inputs')
parser.add_argument('--candidate', default='candidate-45.json')
parser.add_argument('--expected-cards', type=int, default=45)
parser.add_argument('--expected-marks', type=int, default=210)
parser.add_argument('--paper-bindings')
parser.add_argument('--extra-inputs', help='Hash-verified review fixture inputs, copied only into scratch')
args = parser.parse_args()
repo = Path.cwd()
here = Path(__file__).resolve().parent
out = (here / args.review_dir).resolve()
assert out.parent == here, 'Review output must be an immediate child of this review folder'
expected_cards, expected_marks = args.expected_cards, args.expected_marks
git = lambda *a: subprocess.check_output(['git', *a], cwd=repo)
sha = lambda value: hashlib.sha256(value).hexdigest()
lock = Path('/private/tmp/claude-501/nsu-heavy.lock/pid')
assert lock.exists(), 'Use tools/heavy.sh'
holder = int(lock.read_text())
ancestors = []
pid = os.getppid()
while pid > 1:
    ancestors.append(pid)
    pid = int(subprocess.check_output(['ps', '-o', 'ppid=', '-p', str(pid)]))
assert holder in ancestors, 'Shared heavy slot not held by this process chain'
# Alex withdrew the disk-space stop rule on 29 November.
# Coordinator 21 Nov 13:00: continue while awake above 25%; the battery hold
# begins at 25%. Plan section 8's AC advice protects unattended overnight work.
power = subprocess.check_output(['pmset', '-g', 'batt'], text=True)
battery = re.search(r'(\d+)%', power)
assert 'AC Power' in power or (battery and int(battery.group(1)) > 25), 'AC power or battery above 25% required'
pin = git('rev-parse', 'origin/main').decode().strip()
run_name = out.name + datetime.now(timezone.utc).strftime('-generator-%Y%m%dT%H%M%SZ')
# Keep isolated, incomplete generator fixtures outside the app compiler tree.
scratch = args.plans / 'codex-resume-20261129/generator-scratch' / run_name
scratch.mkdir(parents=True)
inputs = {}
inventory = json.loads((args.plans / 'REVIEW/2026-11-20-lcvp-june-builder-recovery/june-generator-input-inventory.json').read_text())
for entry in inventory['files']:
    rel = Path(entry['path'])
    data = Path(entry['sourcePath']).read_bytes() if 'sourcePath' in entry else git('show', pin + ':' + str(rel))
    if 'sourcePath' in entry:
        assert sha(data) == entry['sha256']
    path = scratch / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    inputs[str(rel)] = {'sha256': sha(data), 'source': entry.get('sourcePath', pin + ':' + str(rel))}
# PR #436 extracted the deferred-id rules into this module. The historical
# fixture inventory predates that extraction; copy the unchanged pinned import
# when the current builder uses it, without changing the application builder.
if "from './deferredIds.mjs'" in (scratch / 'scripts/markbank/build-deck.mjs').read_text():
    rel = 'scripts/markbank/deferredIds.mjs'
    data = git('show', pin + ':' + rel)
    (scratch / rel).write_bytes(data)
    inputs[rel] = {'sha256': sha(data), 'source': pin + ':' + rel}
if args.extra_inputs:
    extra_path = (out / args.extra_inputs).resolve()
    assert extra_path.parent == out
    for entry in json.loads(extra_path.read_text())['files']:
        rel = Path(entry['path'])
        assert not rel.is_absolute() and '..' not in rel.parts and str(rel) not in inputs
        data = Path(entry['sourcePath']).read_bytes()
        assert sha(data) == entry['sha256']
        target = scratch / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        inputs[str(rel)] = {'sha256': sha(data), 'source': entry['sourcePath']}
fixture = out / args.candidate
fixture_bytes = fixture.read_bytes()
cards = json.loads(fixture_bytes)
assert len(cards) == expected_cards and sum(c['totalMarks'] for c in cards) == expected_marks
paper_bindings = json.loads((out / args.paper_bindings).read_text()) if args.paper_bindings else None
for year, deferred in sorted({(card['year'], '-deferred-' in card['id']) for card in cards}):
    suffix = '-deferred' if deferred else ''
    rel = f'examiner-reports/lcvp/schemes/{year}-cl{suffix}.md'
    if rel in inputs:
        continue
    data = git('show', pin + ':' + rel)
    target = scratch / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    inputs[rel] = {'sha256': sha(data), 'source': pin + ':' + rel}
(scratch / 'candidate.json').write_bytes(fixture_bytes)
inputs['candidate.json'] = {'sha256': sha(fixture_bytes), 'source': str(fixture)}
(scratch / 'components/MarkBank/cards/lcvp').mkdir(parents=True, exist_ok=True)
profile = '(version 1) (allow default) (deny network*) (deny file-write*) (allow file-write* (subpath ' + json.dumps(str(scratch)) + '))'
node = shutil.which('node')
assert node and Path('/usr/bin/sandbox-exec').is_file()
env = {**os.environ, 'GIT_OPTIONAL_LOCKS': '0'}
report = {'checkedAt': datetime.now(timezone.utc).isoformat(), 'mainPin': pin, 'fixtureSha256': sha(fixture_bytes), 'inputs': inputs, 'success': False, 'scope': f'Actual current-main builder on {expected_cards} selected asks from {out.name}; no full deck, filings, Atlas, browser, approval or release claim.'}
try:
    result = subprocess.run(['/usr/bin/sandbox-exec', '-p', profile, node, 'scripts/markbank/build-deck.mjs', 'candidate.json'], cwd=scratch, env=env, capture_output=True, timeout=180)
    (out / 'generator.stdout.log').write_bytes(result.stdout)
    (out / 'generator.stderr.log').write_bytes(result.stderr)
    report['generatorExit'] = result.returncode
    log = result.stderr.decode()
    assert result.returncode == 0, 'Generator exited unsuccessfully'
    assert f'built {expected_cards} cards, dropped 0' in log, log
    assert not any(text in log for text in ['DROPPED ', 'CORRECTED ', 'REPAIRED ', 'OVER CAP ', 'no paper in the Paper Trail index']), log
    module = scratch / 'components/MarkBank/cards/lcvp/common.ts'
    js = "const fs=require('node:fs'),vm=require('node:vm'),m=require('node:module');const code=m.stripTypeScriptTypes(fs.readFileSync(process.argv[1],'utf8'),{mode:'strip'}).replace('export const CARDS','const CARDS');process.stdout.write(vm.runInNewContext(code+'\\nJSON.stringify(CARDS)',Object.create(null),{timeout:3000}));"
    parsed = subprocess.run(['/usr/bin/sandbox-exec', '-p', profile, node, '-e', js, str(module)], cwd=scratch, env=env, capture_output=True, timeout=30)
    assert parsed.returncode == 0, parsed.stderr.decode()
    generated = json.loads(parsed.stdout)
    assert len(generated) == expected_cards and sum(c['totalMarks'] for c in generated) == expected_marks
    by = {c['id']: c for c in generated}
    omissions = []
    def without_empty_notes(value):
        if isinstance(value, dict):
            return {k: without_empty_notes(v) for k, v in value.items() if not (k == 'contextNote' and v == '')}
        if isinstance(value, list):
            return [without_empty_notes(v) for v in value]
        return value
    for card in cards:
        runtime = by[card['id']]
        for key, value in card.items():
            if key in ['figureKey', 'labelKey']:
                assert not value
                continue
            if value in ['', []] and key in ['stem', 'additionalTopicIds'] and key not in runtime:
                omissions.append({'id': card['id'], 'field': key, 'reason': 'Existing serializer omits empty optional field'})
                continue
            assert key in runtime and without_empty_notes(runtime[key]) == without_empty_notes(value), (card['id'], key)
            if runtime[key] != value:
                omissions.append({'id': card['id'], 'field': key, 'reason': 'Existing serializer omits empty contextNote only'})
        sitting_key = f"{card['year']}-{'deferred' if '-deferred-' in card['id'] else 'main'}"
        binding_key = sitting_key if paper_bindings and sitting_key in paper_bindings else str(card['year'])
        expected_fileid = paper_bindings[binding_key]['fileid'] if paper_bindings else 'LC462CLP000EV'
        assert runtime['paperFileid'] == expected_fileid and runtime['schemeCitation'], (card['id'], runtime['paperFileid'], expected_fileid)
        if '-deferred-' in card['id']:
            assert expected_fileid.endswith('-deferred') and 'deferred examination' in runtime['schemeCitation']
    (out / f'generated-{expected_cards}.json').write_text(json.dumps(generated, ensure_ascii=False, indent=2) + '\n')
    writes = []
    for path in scratch.rglob('*'):
        if not path.is_file():
            continue
        rel = str(path.relative_to(scratch))
        if rel not in inputs or sha(path.read_bytes()) != inputs[rel]['sha256']:
            writes.append(rel)
    assert set(writes) == {'components/MarkBank/cards/lcvp/common.ts', 'components/MarkBank/cards/sizes.json'}, writes
    old_sizes = json.loads(git('show', pin + ':components/MarkBank/cards/sizes.json'))
    new_sizes = json.loads((scratch / 'components/MarkBank/cards/sizes.json').read_text())
    assert {k: v for k, v in old_sizes.items() if k != 'lcvp'} == {k: v for k, v in new_sizes.items() if k != 'lcvp'}
    assert new_sizes['lcvp'] == {'common': expected_cards}
    assert fixture.read_bytes() == fixture_bytes
    report.update(success=True, built=expected_cards, dropped=0, offeredMarks=expected_marks, authoredFieldsPreserved=True, emptyOptionalOmissions=omissions, scratchWrites=writes, applicationWritesPreventedBySandbox=True)
except BaseException as error:
    report['failure'] = repr(error)
    report['traceback'] = traceback.format_exc()
finally:
    report['scratch'] = str(scratch)
    (out / 'generator-result.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({key: report.get(key) for key in ['success', 'mainPin', 'built', 'dropped', 'failure']}))
assert report['success'], 'Inspect generator-result.json before retrying'
