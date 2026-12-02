"""Replay original Physics audit crops and the precise reviewed overlays."""
import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
evidence = json.loads((ROOT / 'scripts/markbank/audit-20261130/physics-original-issues.json').read_text())
authored = {card['id']: card for card in json.loads((ROOT / 'scripts/markbank/authored/physics.json').read_text())}
corrections = json.loads((ROOT / 'scripts/markbank/card-corrections.json').read_text())['physics']
bindings = json.loads((ROOT / 'scripts/markbank/card-source-bindings.json').read_text())['physics']
for card in evidence['cards']:
    cid = card['cardId']
    assert authored[cid] == card['authoredBefore']
    assert corrections[cid] == card['correction']
    assert bindings[cid] == card['binding']
    published = card['publishedSources']
    assert len(published) == 2 and all(source['matchesInspectedOriginal'] for source in published)
    expected_fileid = 'LC021ALP000EV' if card['authoredBefore']['level'] == 'higher' else 'LC021GLP000EV'
    assert bindings[cid]['sourceFileid'] == expected_fileid
    for source in published:
        kind = 'paper' if '/paper/' in source['path'] else 'scheme'
        assert source['path'] == f"papers/lc/physics/{card['authoredBefore']['year']}/{kind}/{expected_fileid}.pdf"
        assert source['sha256'] == next(region['sha256'] for region in card['regions'] if region['kind'] == kind)
    for region in card['regions']:
        path = ROOT / region['source']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == region['sha256']
        assert region['visuallyInspected']
        with fitz.open(path) as pdf:
            page = pdf[region['page'] - 1]
            assert page.rotation == 0
            assert region['region'] == {'p': region['page'], 'r': [
                round(value / (page.rect.width if i % 2 == 0 else page.rect.height), 8)
                for i, value in enumerate(region['rect'])]}
            rect = fitz.Rect(region['rect'])
            assert page.get_text(clip=rect) == region['text']
            pixmap = page.get_pixmap(dpi=region['dpi'], clip=rect, alpha=False)
            assert hashlib.sha256(pixmap.tobytes('png')).hexdigest() == region['imageSha256']
    print(f'{cid}: exact authored input, overlays and visually inspected original regions match.')
