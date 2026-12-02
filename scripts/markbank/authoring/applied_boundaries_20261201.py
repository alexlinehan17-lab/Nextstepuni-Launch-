"""Replay inspected Applied Maths question boundaries without changing wording."""
import hashlib
import json
import copy
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/applied-boundaries-20261201/review.json'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inspect_pixels(page, rect, inspected):
    pixmap = page.get_pixmap(clip=fitz.Rect(rect), dpi=inspected['dpi'])
    # PNG encoders differ between supported runner/local platforms. The exact
    # inspected RGB pixels and dimensions must match, irrespective of encoding.
    assert dict(width=pixmap.width, height=pixmap.height, channels=pixmap.n,
                sha256=sha(pixmap.samples)) == inspected['pixels'], f'Inspected pixels changed: page {page.number + 1}, rect {rect}'


def verify_allocation_review(record):
    review = record['allocationReview']
    assert review['visuallyInspected'], record['cardId']
    assert sha((ROOT / review['source']).read_bytes()) == review['sourceSha256']
    before, after = review['before'], review['after']
    assert len(before) == len(after)
    changed = {a['id'] for a, b in zip(before, after) if a != b}
    assert changed == {panel['id'] for panel in review['panels']}
    for a, b in zip(before, after):
        assert {k: v for k, v in a.items() if k != 'region'} == {k: v for k, v in b.items() if k != 'region'}
    with fitz.open(ROOT / review['source']) as pdf:
        for panel in review['panels']:
            page = pdf[panel['page'] - 1]
            assert page.rect.contains(fitz.Rect(panel['rect']))
            inspect_pixels(page, panel['rect'], panel['inspected'])
            region = dict(p=panel['page'], r=[round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(panel['rect'])])
            assert region == panel['region']
            assert next(a for a in after if a['id'] == panel['id'])['region'] == region
    return review


def apply_inspected_allocation_regions(cards):
    """Repair only independently inspected bands after the normal step cutter."""
    by_id = {card['id']: card for card in cards}
    for record in json.loads(REVIEW.read_text())['records']:
        if not record.get('allocationReview'):
            continue
        review = verify_allocation_review(record)
        card = by_id[record['cardId']]
        assert card['rubric']['allocations'] == review['before'], f'Automatic step geometry changed: {card["id"]}'
        solution = card['rubric']['solution']
        assert Path(review['source']).name == solution['sourceFileid']
        assert int(Path(review['source']).parent.name) == solution.get('sourceYear', card['year'])
        for allocation in review['after']:
            region = allocation['region']
            outer = solution['regions'][solution['pages'].index(region['p'])]
            x0, y0, x1, y1 = region['r']
            assert outer[0] <= x0 < x1 <= outer[2] and outer[1] <= y0 < y1 <= outer[3]
        card['rubric']['allocations'] = copy.deepcopy(review['after'])


def apply(write=False):
    review = json.loads(REVIEW.read_text())
    loaded, originals = {}, {}
    def load(path):
        if path not in loaded:
            originals[path] = (ROOT / path).read_text()
            loaded[path] = json.loads(originals[path])
        return loaded[path]
    def encoded(path):
        text = originals[path]
        indented = next(line for line in text.splitlines() if line.startswith(' '))
        indent = len(indented) - len(indented.lstrip())
        return json.dumps(loaded[path], ensure_ascii='\\u' in text, indent=indent) + ('\n' if text.endswith('\n') else '')
    for source in review['sources']:
        assert sha((ROOT / source['path']).read_bytes()) == source['sha256'], source['path']
    for record in review['records']:
        cid = record['cardId']
        assert record['visuallyInspected'], cid
        if record.get('allocationReview'):
            verify_allocation_review(record)
        with fitz.open(ROOT / record['source']) as pdf:
            page = pdf[record['page'] - 1]
            regions = []
            assert len(record['rects']) == len(record['inspectedPanels']), cid
            for rect, inspected in zip(record['rects'], record['inspectedPanels']):
                assert page.rect.contains(fitz.Rect(rect)), cid
                inspect_pixels(page, rect, inspected)
                regions.append(dict(p=record['page'], r=[round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(rect)]))
            assert regions == record['paperRegions'], cid
        paper = next(p for p in load(record['reviewFile'])['papers'] if p['level'] == record['level'])
        task = next(t for t in paper['tasks'] if t['idSuffix'] == record['idSuffix'])
        accepted = record['accepted']
        patch = dict(paperRegions=regions)
        solution = record.get('solutionBoundary')
        if solution:
            assert solution['visuallyInspected'], cid
            with fitz.open(ROOT / solution['source']) as pdf:
                page = pdf[solution['page'] - 1]
                inspect_pixels(page, solution['rect'], solution['inspectedPanel'])
                region = [round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(solution['rect'])]
                assert region == solution['region'], cid
                patch['schemeRegion'] = region
        assert task in accepted + [{**old, 'paperRegions': regions} for old in accepted] + [{**old, **patch} for old in accepted], f'Later source review needs reconciliation: {cid}'
        task.update(patch)
    # Irish source coordinates and wording stay native. Their existing pin is
    # to the whole English review file, so refresh only that dependency digest.
    for path in list(loaded):
        translated = path.replace('/reviewed/', '/translated/')
        if not (ROOT / translated).is_file():
            continue
        before, after = sha(originals[path].encode()), sha(encoded(path).encode())
        for paper in load(translated)['papers']:
            assert paper['canonicalReviewSha256'] in [before, after], f'Stale translated dependency: {translated}'
            paper['canonicalReviewSha256'] = after
    # The crop-review file pins each complete translated ledger. Only its
    # canonical English dependency changed; prove every native field again
    # before advancing that outer dependency pin.
    dependencies = json.loads((REVIEW.parent / 'translated-dependencies.json').read_text())
    crop_path = 'scripts/markbank/authoring/translated/applied-maths-crop-review.json'
    crops = load(crop_path)
    for dependency in dependencies:
        path = dependency['path']
        data = json.loads(encoded(path))
        for paper in data['papers']:
            paper.pop('canonicalReviewSha256')
        assert sha(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()) == dependency['nativeContentSha256'], path
        final_hash = sha(encoded(path).encode())
        for paper in crops['papers']:
            if paper['year'] == dependency['year']:
                assert paper['ledgerSha256'] in dependency['acceptedCropLedgerSha256'] + [sha(originals[path].encode()), final_hash], path
                paper['ledgerSha256'] = final_hash
    for path in loaded:
        expected = encoded(path)
        if write:
            (ROOT / path).write_text(expected)
        else:
            assert originals[path] == expected, f'Regeneration differs: {path}'
    print(f"{len(review['records'])} Applied Maths task boundaries replay exactly; native wording, awards and translated coordinates retained.")


if __name__ == '__main__':
    import sys
    apply('--write' in sys.argv)
