"""Replay inspected Biology own-question/reference-guidance overlays."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import fitz
ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/biology-original-issues.json'
def verify(write=False):
    evidence = json.loads(EVIDENCE.read_text())
    for source in evidence['sourceReview']:
        assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
    paths = {name: ROOT / f'scripts/markbank/{file}' for name, file in [('binding', 'card-source-bindings.json'), ('correction', 'card-corrections.json')]}
    data = {name: json.loads(path.read_text()) for name, path in paths.items()}
    authored = {c['id']: c for c in json.loads((ROOT / 'scripts/markbank/authored/biology.json').read_text())}
    for item in evidence['cards']:
        cid = item['cardId']
        assert authored[cid] == item['authoredBefore'], f'Later source review: {cid}'
        for crop in item['regions']:
            path = ROOT / crop['source']
            assert hashlib.sha256(path.read_bytes()).hexdigest() == crop['sha256']
            assert crop['visuallyInspected']
            with fitz.open(path) as pdf:
                page = pdf[crop['page'] - 1]
                region = {'p': crop['page'], 'r': [round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(crop['rect'])]}
                assert region == crop['region']
                pix = page.get_pixmap(clip=fitz.Rect(crop['rect']), dpi=crop['dpi'])
                assert dict(width=pix.width, height=pix.height, channels=pix.n, sha256=hashlib.sha256(pix.samples).hexdigest()) == crop['pixels']
        for name in paths:
            records = data[name].setdefault('biology', {})
            assert records.get(cid) in [item[name + 'Before'], item[name + 'After']], f'Later overlay: {cid}'
            records[cid] = deepcopy(item[name + 'After'])
    if write:
        for name, path in paths.items():
            path.write_text(json.dumps(data[name], indent=1 if name == 'correction' else 2, ensure_ascii=False) + '\n')
    else:
        for name, path in paths.items():
            assert data[name] == json.loads(path.read_text()), f'Overlay replay differs: {name}'
    print(f"{len(evidence['cards'])} Biology overlays and all independently inspected source crops replay exactly.")
if __name__ == '__main__':
    import sys
    verify('--write' in sys.argv)
