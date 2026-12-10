"""Stage exactly the picture tools' original documents on an ephemeral runner."""
import argparse
import concurrent.futures
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('--checkout', type=pathlib.Path, required=True)
parser.add_argument('--helpers', type=pathlib.Path, required=True)
parser.add_argument('--receipt', type=pathlib.Path, required=True)
a = parser.parse_args()
assert os.environ.get('GITHUB_ACTIONS') == 'true'
root, helpers = a.checkout.resolve(), a.helpers.resolve()
manifest_path = helpers / 'picture-corpus-manifest.json'
manifest = json.loads(manifest_path.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert not manifest['errors'] and manifest['main'] == '1809e8c9e4875bae03e33c6baacab3bb43168ed1'
assert sha(root / 'paperTrailData.ts') == manifest['paperTrailDataSha256']
inventory = {r['path']: r for r in manifest['files']}
assert len(inventory) == len(manifest['files'])
runtime = a.receipt.parent.parent / 'classical574-picture-runtime.json'
subprocess.run(['node', 'scripts/markbank/pictures/dump-runtime.mjs', str(runtime), 'authored'], cwd=root, check=True)
decks = json.loads(runtime.read_text())
assert len(decks) == 99 and sum(len(d['cards']) for d in decks) == 82886
sys.path.insert(0, str(root / 'scripts/markbank/pictures'))
import sheets
import layout
question_cuts = set()
for path in (root / 'components/MarkBank/cards/pictures').glob('*.json'):
    picture = json.loads(path.read_text())
    question_cuts.update(cid for cid, entries in picture['cards'].items() if any(entry[0] < 0 for entry in entries))
needed = set()
for deck in decks:
    for card in deck['cards']:
        sources = [card.get('sourceMaterial')] + card.get('additionalSourceMaterials', [])
        if card.get('paperFileid') and (deck['subjectId'] == 'classical-studies' or card['id'] in question_cuts):
            sources.append({'kind': 'source-question'})
        for source in sources:
            if not source or layout.is_scheme(source) or source.get('kind') in ('supplementary-text', 'linked-reading'):
                continue
            path = sheets.source_file(card, source)
            if path:
                needed.add(pathlib.Path(path).relative_to(root / 'paper-trail-corpus').as_posix())
assert needed <= inventory.keys(), ('Missing pinned original', sorted(needed - inventory.keys()))
selected = [inventory[p] for p in sorted(needed)]
assert sum(r['bytes'] for r in selected) < 4 * 1024**3
assert shutil.disk_usage(root).free > sum(r['bytes'] for r in selected) + 4 * 1024**3

# The census originals have already been independently verified by refresh.py.
# Reuse them by a hard link on this runner instead of downloading them again.
census = json.loads((helpers / 'census-papers.json').read_text())
reusable = {r['sha256']: root / 'examiner-reports/classical-studies/papers' / r['name'] for r in census['files']}

def address(item):
    assert item['storagePath'].startswith('papers/lc/')
    return 'https://firebasestorage.googleapis.com/v0/b/nextstepuni-app.firebasestorage.app/o/' + urllib.parse.quote(item['storagePath'], safe='') + '?alt=media'

def preflight(item):
    if item['sha256'] in reusable:
        return None
    try:
        with urllib.request.urlopen(urllib.request.Request(address(item), method='HEAD'), timeout=45) as response:
            assert response.status == 200 and int(response.headers['Content-Length']) == item['bytes']
        return None
    except Exception as error:
        return {'path': item['path'], 'storagePath': item['storagePath'], 'error': str(error), 'expectedBytes': item['bytes']}

with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
    failures = [row for row in executor.map(preflight, selected) if row]
(a.receipt.parent / 'picture-corpus-preflight.json').write_text(json.dumps({
    'neededDocuments': len(selected), 'neededBytes': sum(r['bytes'] for r in selected),
    'manifestSha256': sha(manifest_path), 'headFailures': failures, 'bodyDownloadsStarted': False}, indent=2) + '\n')
assert not failures, ('Hosted original preflight failed before body downloads', failures)
print('Hosted original HEAD checks passed', len(selected), flush=True)

def stage(item):
    relative = pathlib.PurePosixPath(item['path'])
    assert not relative.is_absolute() and '..' not in relative.parts
    target = root / 'paper-trail-corpus' / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    downloaded = 0
    if not target.exists():
        if item['sha256'] in reusable:
            os.link(reusable[item['sha256']], target)
        else:
            assert 0 < item['bytes'] < 96 * 1024**2
            url = address(item)
            temporary = target.with_name(target.name + '.part')
            assert not temporary.exists()
            with urllib.request.urlopen(url, timeout=90) as response, temporary.open('xb') as stream:
                assert response.status == 200
                for chunk in iter(lambda: response.read(1024 * 1024), b''):
                    downloaded += len(chunk)
                    assert downloaded <= item['bytes']
                    stream.write(chunk)
            assert downloaded == item['bytes'] and sha(temporary) == item['sha256'], item['path']
            temporary.rename(target)
    assert target.stat().st_size == item['bytes'] and sha(target) == item['sha256'], item['path']
    return {'path': item['path'], 'bytes': item['bytes'], 'sha256': item['sha256'], 'downloadedBytes': downloaded}

done = []
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
    for row in executor.map(stage, selected):
        done.append(row)
        if len(done) % 100 == 0:
            print('Verified originals', len(done), '/', len(selected), flush=True)
receipt = {'manifestSha256': sha(manifest_path), 'runtimeSha256': sha(runtime),
    'cards': 82886, 'documents': len(done), 'allBytesVerified': True,
    'downloadedBytesRunnerOnly': sum(r['downloadedBytes'] for r in done),
    'reusedDocuments': sum(r['downloadedBytes'] == 0 for r in done), 'files': done,
    'macDownloadBytes': 0, 'originalsIncludedInArtifact': False}
a.receipt.write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({k:v for k,v in receipt.items() if k != 'files'}), flush=True)
