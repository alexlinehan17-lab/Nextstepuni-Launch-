import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import urllib.parse
import urllib.request

ROOT = Path.cwd()
OUT = Path(os.environ['RUNNER_TEMP']) / 'accounting-refresh'
OUT.mkdir(exist_ok=True)
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(name, args, cwd=ROOT):
    print(name, flush=True)
    with (OUT / (name + '.log')).open('w') as stream:
        result = subprocess.run(args, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT)
    print((OUT / (name + '.log')).read_text()[-2500:], flush=True)
    assert result.returncode == 0, name

def materialize():
    entries = {}
    for folder in ('reviewed', 'correspondence'):
        for path in sorted((ROOT / 'scripts/markbank/accounting' / folder).glob('*.json')):
            review = json.loads(path.read_text())
            deferred = review.get('sitting') == 'deferred'
            for kind in ('paper', 'scheme'):
                fileid = review.get('schemeFallback', {}).get('fileid', review['fileid']) if kind == 'scheme' else review['fileid']
                directory = ('deferredexams' if deferred else 'exampapers') if kind == 'paper' else ('deferredmarkingschemes' if deferred else 'markingschemes')
                dest = f'paper-trail-corpus/{directory}/{review["year"]}/{fileid}'
                delivered = fileid.replace('.pdf', '-deferred.pdf') if deferred else fileid
                key = f'papers/lc/accounting/{review["year"]}/{kind}/{delivered}'
                item = {'path': dest, 'key': key, 'sha256': review[kind + 'Sha256']}
                if dest in entries:
                    assert entries[dest] == item
                entries[dest] = item
    for index, item in enumerate(entries.values()):
        target = ROOT / item['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        url = 'https://firebasestorage.googleapis.com/v0/b/nextstepuni-app.firebasestorage.app/o/' + urllib.parse.quote(item['key'], safe='') + '?alt=media'
        with urllib.request.urlopen(url, timeout=90) as response:
            data = response.read()
        assert data.startswith(b'%PDF-')
        assert hashlib.sha256(data).hexdigest() == item['sha256'], item['path']
        target.write_bytes(data)
        if index % 20 == 0:
            print(f'Verified {index + 1}/{len(entries)} original PDFs', flush=True)
    (OUT / 'originals.json').write_text(json.dumps(list(entries.values()), indent=2) + '\n')

def rebuild():
    initial_untracked = set(subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard'], text=True).splitlines())
    materialize()
    run('canonical-accounting', ['python3', 'scripts/markbank/accounting/build.py', '--build'])
    run('canonical-priced-rows', ['python3', 'scripts/markbank/authoring/acc_rows.py', '--write'])
    run('canonical-coverage', ['python3', 'scripts/markbank/authoring/reconcile.py', 'accounting', '--baseline', 'write', '--json', str(OUT / 'reconciliation.json')])
    reconciliation = json.loads((OUT / 'reconciliation.json').read_text())
    assert reconciliation['open'] == 0
    assert all(not reconciliation[k] for k in ('orphans', 'unparsed', 'staleExclusions'))
    baseline_path = 'scripts/markbank/coverage-baseline.json'
    # The independent checkout is pinned by the workflow; no historical fetch
    # is needed in this QA branch to read the main baseline.
    main = json.loads((ROOT / '.serving-main-baseline' / baseline_path).read_text())
    actual = json.loads((ROOT / baseline_path).read_text())
    assert actual.keys() == main.keys()
    assert all(actual[k] == main[k] for k in main if k != 'accounting')
    run('canonical-accounting-pictures', ['python3', 'scripts/markbank/pictures/build.py', '--subject', 'accounting', '--jobs', '1', '--report', str(OUT / 'pictures-report.json')])
    tracked_changed = subprocess.check_output(['git', 'diff', '--name-only'], text=True).splitlines()
    new_files = set(subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard'], text=True).splitlines()) - initial_untracked
    changed = sorted(set(tracked_changed) | new_files)
    (OUT / 'generated-files.json').write_text(json.dumps(changed, indent=2) + '\n')
    allowed = ('components/MarkBank/cards/accounting/', 'scripts/markbank/accounting/', 'components/MarkBank/cards/pictures/accounting.json', 'components/MarkBank/cards/pictures/index.ts', 'public/exam-figures/markbank-sheets/accounting/', 'public/paper-answers/', 'scripts/markbank/coverage-baseline.json', 'scripts/markbank/authored/accounting-rows-residue.json', 'data/examTopics/accounting-task-runtime.json', 'examiner-reports/accounting/', 'components/MarkBank/cards/sizes.json')
    assert all(p.startswith(allowed) for p in changed), changed
    with (OUT / 'generated.patch').open('wb') as stream:
        subprocess.run(['git', 'diff', '--binary'], stdout=stream, check=True)
    with tarfile.open(OUT / 'generated-files.tar.gz', 'w:gz') as archive:
        for p in changed:
            if (ROOT / p).is_file():
                archive.add(ROOT / p, arcname=p)
    (OUT / 'generated-manifest.json').write_text(json.dumps([
        {'path': p, 'sha256': sha(ROOT / p) if (ROOT / p).is_file() else None,
         'new': p in new_files, 'deleted': not (ROOT / p).exists()}
        for p in changed
    ], indent=2) + '\n')
    binding_script = '''
import { build } from 'esbuild';
import { pathToFileURL } from 'node:url';
import { join } from 'node:path';
import { rm } from 'node:fs/promises';
const outfile = join(process.env.RUNNER_TEMP, 'accounting-authored-binding.mjs');
await build({stdin:{resolveDir:process.cwd(),loader:'ts',contents:`
  import { readFile, writeFile } from 'node:fs/promises';
  import { deepStrictEqual } from 'node:assert';
  import { loadAuthoredCards, loadCards } from './components/MarkBank/deck';
  const expected = JSON.parse(await readFile('scripts/markbank/audit-20261130/accounting-reviewed-release-20261203/source-successor/expected-runtime-cards.json', 'utf8'));
  const authored = (await Promise.all(['higher','ordinary'].map(level => loadAuthoredCards('accounting', level)))).flat();
  const loaded = (await Promise.all(['higher','ordinary'].map(level => loadCards('accounting', level)))).flat();
  const selected = expected.cards.map(wanted => {
    const actual = authored.find(c => c.id === wanted.id);
    // The accepted fixture is JSON: compare the complete serialized object,
    // so an optional undefined property is represented consistently.
    deepStrictEqual(JSON.parse(JSON.stringify(actual)), wanted, wanted.id);
    return { authored: actual, loaded: loaded.find(c => c.id === wanted.id) };
  });
  await writeFile(process.env.RUNNER_TEMP + '/accounting-refresh/accepted24-runtime-binding.json', JSON.stringify({status:'PASS', cards:selected}, null, 2));
`},bundle:true,platform:'node',format:'esm',outfile,logLevel:'warning'});
try { await import(pathToFileURL(outfile).href); }
finally { await rm(outfile, { force: true }); }
'''
    run('accepted-authored24-binding', ['node', '--input-type=module', '--eval', binding_script])
    run('current-all-decks', ['node', 'scripts/markbank/serving-audit/capture-source.mjs', str(OUT / 'current-all-decks.json')])
    baseline = ROOT / '.serving-main-baseline'
    (baseline / 'node_modules').symlink_to(ROOT / 'node_modules', target_is_directory=True)
    run('main-all-decks', ['node', str(ROOT / 'scripts/markbank/serving-audit/capture-source.mjs'), str(OUT / 'main-all-decks.json')], cwd=baseline)
    previous = json.loads((OUT / 'main-all-decks.json').read_text())['decks']
    current = json.loads((OUT / 'current-all-decks.json').read_text())['decks']
    expected = json.loads((ROOT / 'scripts/markbank/audit-20261130/accounting-reviewed-release-20261203/source-successor/expected-runtime-cards.json').read_text())
    target_ids = {c['id'] for c in expected['cards']}
    assert len(target_ids) == 24
    picture_file = json.loads((ROOT / 'components/MarkBank/cards/pictures/accounting.json').read_text())
    inline = sorted(target_ids & set(picture_file['cards']))
    (OUT / 'current-picture-dependency.json').write_text(json.dumps({
        'status': 'NEEDS_VISUAL_REVIEW' if len(inline) == 24 else 'BLOCKED_PENDING_SHARED_GENERATOR_FIX',
        'reviewedCards': 24, 'generatedOnCard': inline,
        'missingOnCard': sorted(target_ids - set(inline)),
        'releaseAcceptance': False,
    }, indent=2) + '\n')
    changes = []
    assert [(d['subjectId'], d['level']) for d in current] == [(d['subjectId'], d['level']) for d in previous]
    for before, after in zip(previous, current):
        assert [c['id'] for c in before['cards']] == [c['id'] for c in after['cards']]
        for a, b in zip(before['cards'], after['cards']):
            if a != b:
                changes.append(a['id'])
                assert a['id'] in target_ids, a['id']
        for key in ('advertisedCount', 'loadedCount', 'routeHashes', 'missingFromMenu', 'missingFromStudio'):
            assert before[key] == after[key], (before['subjectId'], key)
    assert set(changes) == target_ids, changes
    (OUT / 'preservation.json').write_text(json.dumps({'status': 'PASS', 'main': '929a84a548a4de9d10409a2990a4013a7ba4cb3e', 'decks': len(current), 'cards': sum(d['loadedCount'] for d in current), 'changedCardIds': changes, 'outside24WholeObjectsOrderAndRoutesUnchanged': True}, indent=2) + '\n')

if __name__ == '__main__':
    rebuild()
