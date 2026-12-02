"""Restore the pinned, hash-verified existing SEC PDFs used by release CI."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tarfile

packet = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parents[2]
corpus = root / 'paper-trail-corpus'
corpus.mkdir(exist_ok=True)
manifest = json.loads((packet / 'manifest.json').read_text())
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
for archive in manifest['archives']:
    path = packet / archive['path']
    assert sha(path) == archive['sha256'], path
    with tarfile.open(path) as tar:
        for member in tar.getmembers():
            target = (corpus / member.name).resolve()
            assert target.is_relative_to(corpus.resolve()) and member.isfile(), member.name
        tar.extractall(corpus, filter='data')
for item in manifest['files']:
    path = corpus / item['path']
    assert path.stat().st_size == item['bytes'] and sha(path) == item['sha256'], path
for alias in manifest['sourceAliases']:
    source, target = corpus / alias['source'], root / alias['target']
    assert sha(source) == alias['sha256'], source
    assert target.resolve().is_relative_to(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert sha(target) == alias['sha256'], target
    else:
        shutil.copyfile(source, target)
print(f"Verified {len(manifest['files'])} source PDFs and {len(manifest['sourceAliases'])} aliases")
