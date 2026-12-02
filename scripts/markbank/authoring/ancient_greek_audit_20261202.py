"""Replay original Ancient Greek audit regions and the source-priced split."""
import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
evidence = json.loads((ROOT / 'scripts/markbank/audit-20261130/ancient-greek-original-issues.json').read_text())
authored = {card['id']: card for card in json.loads((ROOT / 'scripts/markbank/authored/ancient-greek.json').read_text())}
corrections = json.loads((ROOT / 'scripts/markbank/card-corrections.json').read_text())['ancient-greek']
bindings = json.loads((ROOT / 'scripts/markbank/card-source-bindings.json').read_text())['ancient-greek']
for card in evidence['cards']:
    cid = card['cardId']
    assert authored[cid] == (card['authoredBefore'] or card['authoredAddition'])
    assert corrections[cid] == card['correction']
    assert bindings[cid] == card['binding']
    for region in card['regions']:
        path = ROOT / region['source']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == region['sha256']
        assert region['visuallyInspected']
        with fitz.open(path) as pdf:
            page = pdf[region['page'] - 1]
            assert region['region'] == {'p': region['page'], 'r': [
                round(value / (page.rect.width if i % 2 == 0 else page.rect.height), 8)
                for i, value in enumerate(region['rect'])]}
            rect = fitz.Rect(region['rect'])
            assert page.get_text(clip=rect) == region['text']
            data = page.get_pixmap(dpi=region['dpi'], clip=rect, alpha=False).tobytes('png')
            assert hashlib.sha256(data).hexdigest() == region['imageSha256']
    print(f'{cid}: exact input, overlay and inspected original regions match.')
figure = evidence['figure']
assert hashlib.sha256((ROOT / 'public' / figure['record']['src'].lstrip('/')).read_bytes()).hexdigest() == figure['source']['imageSha256']
assert sum(evidence['split']['afterTotals']) == evidence['split']['beforeTotal'] == 10
