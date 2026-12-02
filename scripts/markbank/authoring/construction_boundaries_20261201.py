"""Reproduce reviewed Construction question boundaries without changing siblings."""
import hashlib
import io
import json
from pathlib import Path

import fitz
from PIL import Image

from construction_figures import render
from construction_partial_credit_20261202 import reviewed_corrections

ROOT = Path(__file__).resolve().parents[3]
REVIEW = ROOT / 'scripts/markbank/authoring/reviews/construction-boundaries-20261201/review.json'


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


def assert_reviewed_overrides(overrides, prefix, filename):
    """The historical validator accepts only this later, exact source review."""
    field = {'card-source-bindings.json': 'bindingAfter', 'card-corrections.json': 'correctionAfter'}[filename]
    review = json.loads(REVIEW.read_text())
    expected = {r['cardId']: r[field] for r in review['records'] if r['cardId'].startswith(prefix)}
    expected.update({r['cardId']: r[field] for r in review.get('readerOnlyRecords', []) if r['cardId'].startswith(prefix)})
    if filename == 'card-corrections.json':
        expected.update({cid: r['correctionAfter'] for cid, r in reviewed_corrections().items() if cid.startswith(prefix)})
    actual = {cid: value for cid, value in overrides.items() if cid.startswith(prefix)}
    assert actual == expected, f'Unreviewed or missing Construction override: {filename} {prefix}'


def apply(write=False):
    review = json.loads(REVIEW.read_text())
    partial_credit = reviewed_corrections()
    authored = {c['id']: c for c in json.loads((ROOT / 'scripts/markbank/authored/construction-studies.json').read_text())}
    files = [
        ('binding', 'scripts/markbank/card-source-bindings.json', 'construction-studies', 2),
        ('correction', 'scripts/markbank/card-corrections.json', 'construction-studies', 1),
        ('figure', 'components/MarkBank/figures-construction-studies.json', None, 2),
    ]
    loaded = {name: json.loads((ROOT / file).read_text()) for name, file, _, _ in files}
    for source in review['sources']:
        assert sha((ROOT / source['path']).read_bytes()) == source['sha256'], source['path']
    for record in review['records']:
        cid = record['cardId']
        assert record['visuallyInspected'], f'Unreviewed crop: {cid}'
        assert authored[cid] in record['rawAccepted'], f'Later authored review needs reconciliation: {cid}'
        solution = record['retainedSolution']
        if record.get('solutionPanels'):
            assert loaded['figure'].get(solution['key']) in [None, solution['figure']], f'Unreviewed complete solution: {cid}'
            buffer = io.BytesIO()
            render([(p['source'], p['page'], p['rect']) for p in record['solutionPanels']]).save(buffer, format='PNG')
            target = ROOT / 'public' / solution['figure']['src'].lstrip('/')
            verify_inspected_pixels(buffer.getvalue(), target, solution['sha256'])
            loaded['figure'][solution['key']] = solution['figure']
        assert loaded['figure'][solution['key']] == solution['figure']
        assert sha((ROOT / 'public' / solution['figure']['src'].lstrip('/')).read_bytes()) == solution['sha256']
        for raw, digest in zip(record['rawAccepted'], record['rawAcceptedSha256']):
            assert sha(json.dumps(raw, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()) == digest
        panels = [(p['source'], p['page'], p['rect']) for p in record['panels']]
        expected_regions = []
        for source, page_number, rect in panels:
            with fitz.open(ROOT / source) as doc:
                page = doc[page_number - 1]
                assert page.rect.contains(fitz.Rect(rect))
                expected_regions.append(dict(p=page_number, r=[round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(rect)]))
        assert expected_regions == record['bindingAfter']['regions']
        image = io.BytesIO()
        render(panels).save(image, format='PNG')
        image_path = ROOT / 'public' / record['figureAfter']['src'].lstrip('/')
        verify_inspected_pixels(image.getvalue(), image_path, record['imageSha256'])
        for name, _, subject, _ in files:
            records = loaded[name].setdefault(subject, {}) if subject else loaded[name]
            key = cid if subject else record['figureKey']
            after = record[name + 'After']
            if name == 'correction' and cid in partial_credit:
                assert partial_credit[cid]['correctionBefore'] == after
                after = partial_credit[cid]['correctionAfter']
            assert records.get(key) in [record[name + 'Before'], record[name + 'After'], after], f'Later {name} needs reconciliation: {cid}'
            records[key] = after
    for record in review.get('readerOnlyRecords', []):
        cid = record['cardId']
        assert record['visuallyInspected'] and authored[cid] in record['rawAccepted'], cid
        for raw, digest in zip(record['rawAccepted'], record['rawAcceptedSha256']):
            assert sha(json.dumps(raw, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()) == digest
        regions = []
        for panel in record['readerPanels']:
            with fitz.open(ROOT / panel['source']) as doc:
                page = doc[panel['page'] - 1]
                assert page.rect.contains(fitz.Rect(panel['rect']))
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=fitz.Rect(panel['rect']), alpha=False)
                assert dict(width=pix.width, height=pix.height, n=pix.n, sha256=sha(pix.samples)) == panel['pixels'], cid
                regions.append(dict(p=panel['page'], r=[round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(panel['rect'])]))
        assert regions[:1] == record['bindingAfter']['regions']
        assert record['bindingAfter']['pages'] == [record['readerPanels'][0]['page']]
        assert len(record['readerPanels']) == 2
        instructions = record['correctionAfter']['set']['additionalSourceMaterials']
        assert len(instructions) == 1 and instructions[0]['regions'] == regions[1:]
        assert instructions[0]['pages'] == [record['readerPanels'][1]['page']]
        assert instructions[0]['sourceFileid'] == record['bindingAfter']['sourceFileid']
        assert not authored[cid].get('additionalSourceMaterials')
        assert record['bindingAfter']['sourceFileid'] == Path(record['readerPanels'][0]['source']).name
        figure = record['retainedQuestionFigure']
        assert authored[cid]['questionFigureKey'] == record['figureKey']
        assert loaded['figure'][record['figureKey']] == figure
        question = record['readerPanels'][0]
        buffer = io.BytesIO()
        render([(question['source'], question['page'], question['rect'])]).save(buffer, format='PNG')
        verify_inspected_pixels(buffer.getvalue(), ROOT / 'public' / figure['src'].lstrip('/'), record['imageSha256'])
        bindings = loaded['binding']['construction-studies']
        assert bindings.get(cid) in [record['bindingBefore'], record['bindingAfter']], cid
        bindings[cid] = record['bindingAfter']
        corrections = loaded['correction']['construction-studies']
        after = record['correctionAfter']
        if cid in partial_credit:
            assert partial_credit[cid]['correctionBefore'] == after
            after = partial_credit[cid]['correctionAfter']
        assert corrections.get(cid) in [record['correctionBefore'], record['correctionAfter'], after], cid
        corrections[cid] = after
    for cid, record in partial_credit.items():
        assert loaded['correction']['construction-studies'].get(cid) == record['correctionAfter'], cid
    for name, file, _, indent in files:
        path = ROOT / file
        expected = json.dumps(loaded[name], indent=indent, ensure_ascii=False) + '\n'
        if write:
            path.write_text(expected)
        else:
            assert path.read_text() == expected, f'Regeneration differs: {file}'
    print(f'{len(review["records"]) + len(review.get("readerOnlyRecords", []))} Construction boundaries: source hashes, inspected pixels, exact regions and overlays verified.')


if __name__ == '__main__':
    import sys
    apply('--write' in sys.argv)
