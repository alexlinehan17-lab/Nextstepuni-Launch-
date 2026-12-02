"""Replay the original Arabic audit regions, including native PDF rotation."""
import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
evidence = json.loads((ROOT / 'scripts/markbank/audit-20261130/arabic-original-issues.json').read_text())
authored = {card['id']: card for card in json.loads((ROOT / 'scripts/markbank/authored/arabic.json').read_text())}
corrections = json.loads((ROOT / 'scripts/markbank/card-corrections.json').read_text())['arabic']
bindings = json.loads((ROOT / 'scripts/markbank/card-source-bindings.json').read_text())['arabic']
for card in evidence['cards']:
    cid = card['cardId']
    assert authored[cid] == card['authoredBefore']
    assert corrections[cid] == card['correction']
    assert bindings[cid] == card['binding']
    for region in card['regions']:
        path = ROOT / region['source']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == region['sha256']
        assert region['visuallyInspected']
        with fitz.open(path) as pdf:
            page = pdf[region['page'] - 1]
            assert page.rotation == region['pdfRotation']
            assert region['region'] == {'p': region['page'], 'r': [
                round(value / (page.rect.width if i % 2 == 0 else page.rect.height), 8)
                for i, value in enumerate(region['rect'])]}
            rect = fitz.Rect(region['rect'])
            assert page.get_text(clip=rect * page.derotation_matrix) == region['text']
            pixmap = page.get_pixmap(dpi=region['dpi'], clip=rect, alpha=False)
            assert hashlib.sha256(pixmap.tobytes('png')).hexdigest() == region['imageSha256']
    print(f'{cid}: exact authored input, overlays and three visually inspected original regions match.')
