"""Reproduce the inspected Q1(a)-only image and source/scoring overlays for #442."""
import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/agricultural-science-q1a-boundary-20261201/review.json'


def apply(write=False):
    review = json.loads(REVIEW.read_text())
    cid = review['cardId']
    authored = json.loads((ROOT / 'scripts/markbank/authored/agricultural-science.json').read_text())
    raw = next(c for c in authored if c['id'] == cid)
    assert hashlib.sha256(json.dumps(raw, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest() == review['rawAuthoredSha256'], 'Later authored review needs reconciliation'
    for source in review['sources']:
        assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
    region = review['region']
    with fitz.open(ROOT / region['source']) as doc:
        page = doc[region['page'] - 1]
        assert page.rect.contains(fitz.Rect(region['rect']))
        assert region['region']['r'] == [round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(region['rect'])]
        image = page.get_pixmap(dpi=review['renderDpi'], clip=fitz.Rect(region['rect'])).tobytes('png')
    assert hashlib.sha256(image).hexdigest() == review['imageSha256'], 'Crop differs from inspected pixels'
    outputs = []
    for name, file, subject, indent in [
        ('binding', 'scripts/markbank/card-source-bindings.json', 'agricultural-science', 2),
        ('correction', 'scripts/markbank/card-corrections.json', 'agricultural-science', 1),
        ('figure', 'components/MarkBank/figures-agricultural-science.json', None, 2),
    ]:
        path = ROOT / file
        data = json.loads(path.read_text())
        records = data[subject] if subject else data
        key = cid if subject else review['figureKey']
        assert records.get(key) in [review[name + 'Before'], review[name + 'After']], f'Later {name} needs reconciliation'
        records[key] = review[name + 'After']
        outputs.append((path, json.dumps(data, indent=indent, ensure_ascii=False) + '\n'))
    image_path = ROOT / 'public' / review['figureAfter']['src'].lstrip('/')
    if write:
        image_path.parent.mkdir(parents=True, exist_ok=True)
        image_path.write_bytes(image)
        for path, text in outputs:
            path.write_text(text)
    else:
        assert image_path.read_bytes() == image
        for path, text in outputs:
            assert path.read_text() == text, f'Regeneration differs: {path.name}'
    print('Q1(a): two original PDF hashes, inspected pixels, exact source region and 5+1 overlay verified.')


if __name__ == '__main__':
    import sys
    apply('--write' in sys.argv)
