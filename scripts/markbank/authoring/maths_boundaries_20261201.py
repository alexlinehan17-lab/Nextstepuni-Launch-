"""Replay four independently inspected Maths reader boundaries, retaining wording."""
import hashlib
import io
import json
from pathlib import Path

import fitz
from PIL import Image
from maths_question_figures import Sitting

ROOT = Path(__file__).resolve().parents[3]
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/maths-boundaries-20261201/review.json'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_inspected_pixels(data, target, digest):
    # PNG compression may differ by platform. Freeze the inspected asset bytes
    # and require every decoded pixel of the fresh original-PDF render to match.
    saved = target.read_bytes()
    assert sha(saved) == digest, f'Inspected asset bytes changed: {target}'
    with Image.open(io.BytesIO(data)) as fresh, Image.open(io.BytesIO(saved)) as inspected:
        assert fresh.mode == inspected.mode and fresh.size == inspected.size, str(target)
        assert fresh.tobytes() == inspected.tobytes(), f'Original pixels differ: {target}'
    if data != saved:
        print(f'PNG encoding differs, identical inspected pixels retained: {target.name}')


def normalized(panel):
    with fitz.open(ROOT / panel['source']) as pdf:
        bounds = pdf[panel['page'] - 1].rect
        assert bounds.contains(fitz.Rect(panel['rect']))
        return dict(p=panel['page'], r=[round(v / (bounds.width if i % 2 == 0 else bounds.height), 8)
                                      for i, v in enumerate(panel['rect'])])


def apply(write=False):
    review = json.loads(REVIEW.read_text())
    loaded = {}
    def load(path):
        if path not in loaded:
            loaded[path] = json.loads((ROOT / path).read_text())
        return loaded[path]
    for source in review['sources']:
        assert sha((ROOT / source['path']).read_bytes()) == source['sha256'], source['path']
    for record in review['records']:
        cid, fields = record['cardId'], record['fields']
        assert record['visuallyInspected'], cid
        assert fields['schemeRegions'] == [normalized(p) for p in record['schemePanels']]
        if record['questionPanels']:
            assert fields['sourceRegions'] == [normalized(p) for p in record['questionPanels']]
        for name, path, collection, key, value in [
            ('source', record['sourceReview'], 'tasks', 'suffix', record['suffix']),
            ('review', record['review'], 'cards', 'id', cid),
        ]:
            current = next(c for c in load(path)[collection] if c[key] == value)
            accepted = record['accepted'][name]
            assert current in accepted + [{**old, **fields} for old in accepted], f'Unreviewed {name}: {cid}'
            current.update(fields)

    crop = review['questionCrop']
    overrides = load(crop['overridePath'])
    current = overrides[crop['cardId']]
    assert current in crop['overrideAccepted'] + [{**old, 'regions': crop['regions']} for old in crop['overrideAccepted']], 'Unreviewed question-figure override'
    current['regions'] = crop['regions']
    sitting = Sitting.__new__(Sitting)
    sitting.path = str(ROOT / review['records'][0]['questionPanels'][0]['source'])
    sitting.doc = fitz.open(sitting.path)
    image = io.BytesIO()
    sitting.render_regions(crop['regions']).save(image, format='PNG', optimize=True)
    sitting.doc.close()
    data = image.getvalue()
    manifest = load(crop['manifestPath'])
    current = manifest[crop['key']]
    assert current in crop['manifestAccepted'] + [{**old, 'md5': crop['imageMd5']} for old in crop['manifestAccepted']], 'Unreviewed question-figure manifest'
    current['md5'] = crop['imageMd5']
    target = ROOT / 'public' / current['src'].lstrip('/')
    verify_inspected_pixels(data, target, crop['imageSha256'])
    assert hashlib.md5(target.read_bytes()).hexdigest() == crop['imageMd5'], 'Inspected image digest changed'
    for path, data in loaded.items():
        target = ROOT / path
        # Preserve each established JSON encoding/indent style and final newline.
        old = target.read_text()
        first_indented = next(line for line in old.splitlines() if line.startswith(' '))
        indent = len(first_indented) - len(first_indented.lstrip())
        expected = json.dumps(data, ensure_ascii='\\u' in old, indent=indent) + ('\n' if old.endswith('\n') else '')
        if write:
            target.write_text(expected)
        else:
            assert old == expected, f'Regeneration differs: {path}'
    print('Four Maths boundaries: original hashes, inspected pixels and exact regions verified; source wording retained.')


if __name__ == '__main__':
    import sys
    apply('--write' in sys.argv)
