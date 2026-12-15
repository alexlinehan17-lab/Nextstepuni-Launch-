"""Review refined spectrum,underlinedphotons andcoil context; no authoring or scoring changes."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
import cutsnap

O = Path(__file__).parent
proposal = O / 'post-preview-spectrum-photons-coils-proposed.json'
assert cutsnap.check(str(proposal)) == 0
subprocess.run([sys.executable, str(O / 'draw.py'), 'post-preview-spectrum-photons-coils-review',
    '--prop', proposal.name, '--width', '700', '--maxh', '1500', '--cols', '1'], check=True)
out = O / 'post-preview-spectrum-photons-coils-review'
(out / 'receipt.json').write_text(json.dumps({
    'status': 'Ink-boundary checks passed; personal source-render inspection owed',
    'proposalSha256': hashlib.sha256(proposal.read_bytes()).hexdigest(),
    'cards': list(json.loads(proposal.read_text())),
    'imageSha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob('sheet-*.png')},
}, indent=2) + '\n')
