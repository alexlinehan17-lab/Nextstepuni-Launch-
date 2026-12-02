"""Replay the three source-reviewed DCG question and answer boundaries."""
import hashlib
import io
import json
from pathlib import Path

import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
evidence = json.loads((ROOT / 'scripts/markbank/audit-20261130/dcg-own-questions-20261202.json').read_text())
authored = {card['id']: card for card in json.loads((ROOT / 'scripts/markbank/authored/dcg.json').read_text())}
corrections = json.loads((ROOT / 'scripts/markbank/card-corrections.json').read_text())['dcg']
checked = set()
for card in evidence['cards']:
    cid = card['cardId']
    assert authored[cid] == card['authoredBefore'], f'{cid}: later authoring needs source review'
    assert corrections[cid] == card['correction'], f'{cid}: later correction needs source review'
    patch = corrections[cid]['set']
    assert not set(patch) & {'id', 'questionText', 'stem', 'rows', 'totalMarks', 'tariffModel', 'topicId', 'conceptId'}
    assert patch['questionFigureKey'] is None and patch['questionFigureIncludesPrompt'] is None
    assert all(source['documentKind'] == 'scheme' for source in patch['additionalSourceMaterials'])
    for region in card['regions']:
        path = ROOT / region['source']
        if path not in checked:
            assert hashlib.sha256(path.read_bytes()).hexdigest() == region['sha256']
            checked.add(path)
        assert region['visuallyInspected']
        with fitz.open(path) as doc:
            page = doc[region['page'] - 1]
            assert page.rotation == region['pageRotation']
            rect = fitz.Rect(region['rect'])
            expected = {'p': region['page'], 'r': [round(value / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, value in enumerate(region['rect'])]}
            if region['additionalRotation']:
                expected['rotate'] = region['additionalRotation']
            assert expected == region['region']
            assert page.get_text(clip=rect * page.derotation_matrix) == region['text']
            scale = region['dpi'] / 72
            data = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=rect, alpha=False).tobytes('png')
            if region['additionalRotation']:
                output = io.BytesIO()
                Image.open(io.BytesIO(data)).transpose(Image.Transpose.ROTATE_270).save(output, format='PNG')
                data = output.getvalue()
            assert hashlib.sha256(data).hexdigest() == region['imageSha256']
    for published in card['publishedSources']:
        assert published['status'] == 200 and published['matchesInspectedOriginal']
        assert published['sha256'] in {region['sha256'] for region in card['regions']}
    print(f'{cid}: exact input, overlay, original PDFs and own source crops replay.')
