"""Render exact source regions; preserve visual approval only for identical bytes."""
import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[5]
REVIEW = Path(__file__).parent
path = REVIEW / 'regions.json'
regions = json.loads(path.read_text())
for region in regions:
    source = ROOT / region['sourcePath']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == region['sourceSha256']
    with fitz.open(source) as pdf:
        page = pdf[region['pdfPage'] - 1]
        l, t, r, b = region['region']
        clip = fitz.Rect(l * page.rect.width, t * page.rect.height, r * page.rect.width, b * page.rect.height)
        target = ROOT / 'public' / region['src'].lstrip('/') if 'src' in region else ROOT / region['reviewPath']
        target.parent.mkdir(parents=True, exist_ok=True)
        page.get_pixmap(matrix=fitz.Matrix(2, 2), clip=clip).save(target)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        if digest != region.get('imageSha256'):
            region['visuallyChecked'] = False
            region.pop('visuallyCheckedAt', None)
        region['imageSha256'] = digest
        region['sourcePageDimensions'] = [page.rect.width, page.rect.height]
        region['cropText'] = page.get_text(clip=clip)
        if region['pdfPage'] == 5:
            assert '(a)' not in region['cropText'] and '(c)' not in region['cropText']
            assert 'Description' in region['cropText'] and 'Roman Name' in region['cropText']
            assert 'The Sybil of Cumae is this god’s priestess.' in region['cropText']
        elif region['pdfPage'] == 3:
            assert region['cropText'].strip() == 'C'
        elif region['pdfPage'] == 2:
            assert region['cropText'].strip() == 'B'
        elif region['pdfPage'] == 6:
            assert '(a)' not in region['cropText'] and '(b)' not in region['cropText']
            assert 'supersede him would soon have me to deal with.' in region['cropText']
            assert 'Read the passage below from Book 11 of the Odyssey.' in region['cropText']
path.write_text(json.dumps(regions, ensure_ascii=False, indent=2) + '\n')
print('Rendered four bounded source regions; final visual approval required.')
