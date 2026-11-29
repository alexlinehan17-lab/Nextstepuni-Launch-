"""Commit listed owned review files on the backup ref without touching a checkout.

Usage: python3 backup-review-files.py manifest.json
Manifest: {message, output, files: [{source, path}]}. Push remains an explicit step.
"""
from pathlib import Path
import datetime
import hashlib
import json
import os
import subprocess
import sys
import tempfile

repo = Path('/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119')
ref = 'refs/heads/backup/codex-lcvp-source-checks-20261129'
manifest = json.loads(Path(sys.argv[1]).read_text())
def git(*args, data=None, env=None):
    return subprocess.check_output(['git', '-C', str(repo), *args], input=data, env=env)
parent = git('rev-parse', ref).decode().strip()
head_before = git('rev-parse', 'HEAD')
status_before = git('status', '--porcelain=v1', '-uno')
files = []
with tempfile.TemporaryDirectory(prefix='codex-review-index-') as tmp:
    env = os.environ.copy()
    env['GIT_INDEX_FILE'] = str(Path(tmp) / 'index')
    git('read-tree', parent, env=env)
    for item in manifest['files']:
        source = Path(item['source'])
        dest = item['path']
        assert source.is_file() and not source.is_symlink()
        assert dest.startswith('scripts/markbank/authoring/reviews/') and '..' not in Path(dest).parts
        data = source.read_bytes()
        blob = git('hash-object', '-w', '--stdin', data=data).decode().strip()
        git('update-index', '--add', '--cacheinfo', f'100644,{blob},{dest}', env=env)
        files.append(dict(path=dest, sha256=hashlib.sha256(data).hexdigest(), gitBlob=blob, bytes=len(data)))
    tree = git('write-tree', env=env).decode().strip()
    assert tree != git('rev-parse', parent + '^{tree}').decode().strip(), 'No review change to commit.'
    head = git('commit-tree', tree, '-p', parent, data=(manifest['message']+'\n').encode()).decode().strip()
    git('update-ref', ref, head, parent)
assert git('rev-parse', 'HEAD') == head_before
assert git('status', '--porcelain=v1', '-uno') == status_before
result = dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(), ref=ref,
              head=head, parent=parent, message=manifest['message'], files=files,
              applicationChanged=False, remoteVerified=False)
Path(manifest['output']).write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps({k: result[k] for k in ['head', 'parent', 'message', 'remoteVerified']}))
