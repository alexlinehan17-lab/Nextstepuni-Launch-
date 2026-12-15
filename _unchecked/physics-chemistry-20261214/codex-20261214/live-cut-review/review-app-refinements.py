"""Bounded source renders for findings from the immutable app preview."""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
import fitz
import cutsnap

HERE = Path(__file__).parent
assert shutil.disk_usage(HERE).free >= 8 * 1024**3
for name in ['app-refinements-proposed.json', 'app-refinements-q11-proposed.json']:
    assert cutsnap.check(str(HERE / name)) == 0, name
subprocess.run([sys.executable, str(HERE / 'draw.py'), 'app-refinements-q11-review',
                '--prop', 'app-refinements-q11-proposed.json', '--width', '700', '--maxh', '1500'], check=True)
cid = 'pc-2025-hl-q11-b-ii'
source = Path(cutsnap.card_path(cid))
doc = fitz.open(source)
page = doc[12]
box = [83, 436, 504, 482]
fraction = [box[0]/page.rect.width, box[1]/page.rect.height,
            box[2]/page.rect.width, box[3]/page.rect.height]
assert not cutsnap.edge_ink(cutsnap.ink(str(source), 13), fraction)
out = HERE / 'app-refinements-q11-review'
image = out / (cid + '-question-figure.png')
page.get_pixmap(dpi=144, clip=fitz.Rect(box)).save(image)
receipt = {'card': cid, 'source': str(source),
           'sourceSha256': hashlib.sha256(source.read_bytes()).hexdigest(),
           'page': 13, 'oldRect': [85, 436, 502, 476], 'proposedRect': box,
           'image': str(image), 'imageSha256': hashlib.sha256(image.read_bytes()).hexdigest(),
           'status': 'Source render and ink-boundary check passed; personal visual review owed',
           'scope': 'Only the Q11(b)(ii) question figure; retain all text, rows, marks and labels.'}
siblings = ['pc-2025-hl-q11-b-i', cid, 'pc-2025-hl-q11-b-iv']
old_hashes = {}
for sibling in siblings:
    original = Path(cutsnap.ROOT) / 'public' / cutsnap.cards()[sibling]['questionFigure']['src'].lstrip('/')
    old_hashes[sibling] = hashlib.md5(original.read_bytes()).hexdigest()
assert set(old_hashes.values()) == {'cf1ea3bdb6a537f6538ea4f6c4e69cfd'}
receipt.update(cards=siblings, originalImageMd5=old_hashes,
               scope='The three byte-identical Q11(b)(i)/(ii)/(iv) question figures share this source-boundary defect. Expand all three rectangles; preserve their separate labels, text, rows and marks. Each still needs actual app acceptance.')
(out / 'question-figure-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print('Both source-stack proposals and the expanded reaction figure passed boundary checks.')
