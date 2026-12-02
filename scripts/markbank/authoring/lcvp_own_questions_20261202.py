"""Replay original PDFs, inspected own-task crops and the four LCVP overlays."""
import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
evidence = json.loads((ROOT / 'scripts/markbank/audit-20261130/lcvp-own-questions-20261202.json').read_text())
authored = {card['id']: card for card in json.loads((ROOT / 'scripts/markbank/authored/lcvp.json').read_text())}
corrections = json.loads((ROOT / 'scripts/markbank/card-corrections.json').read_text())['lcvp']
checked = set()
for region in evidence['regions']:
    path = ROOT / region['source']
    if path not in checked:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == region['sha256']
        checked.add(path)
    assert region['actuallyInspected']
    with fitz.open(path) as doc:
        page = doc[region['page'] - 1]
        rect = fitz.Rect(region['rect'])
        assert page.rotation == 0
        assert page.get_text(clip=rect) == region['text']
        expected = {'p': region['page'], 'r': [round(value / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, value in enumerate(region['rect'])]}
        assert expected == region['region']
        png = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=rect, alpha=False).tobytes('png')
        assert hashlib.sha256(png).hexdigest() == region['imageSha256']
for card in evidence['cards']:
    cid = card['cardId']
    assert authored[cid] == card['authoredBefore'], cid
    assert corrections[cid] == card['correction'], cid
    patch = corrections[cid]['set']
    assert not set(patch) & {'id', 'questionText', 'totalMarks', 'tariffModel', 'topicId', 'conceptId', 'videoMaterial'}
    sources = [patch['sourceMaterial'], *patch['additionalSourceMaterials']]
    regions = [region for source in sources for region in source['regions']]
    original_regions = [region['region'] for region in evidence['regions'] if region['name'] in card['cropNames']]
    assert sorted(map(str, regions)) == sorted(map(str, original_regions)), cid
    print(cid + ': exact input/overlay; all own-source bindings and inspected original crop hashes replay.')
assert len(checked) == 8
assert all(item['status'] == 200 and item['matchesOriginal'] for item in evidence['publishedOriginals'])
