from pathlib import Path
import json, fitz, hashlib

root = Path(__file__).parent
corpus = Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
items = [('t4ia-question', 'paper', 3, (35, 363, 560, 383)), ('t4ib-question', 'paper', 3, (54, 388, 560, 409)), ('t4ii-question', 'paper', 3, (35, 439, 560, 484)), ('t4iiia-question', 'paper', 3, (35, 515, 560, 535)), ('t4iiib-question', 'paper', 3, (61, 540, 560, 573)), ('t4iv-question', 'paper', 3, (35, 603, 560, 624)), ('general-valid-points', 'scheme', 3, (102, 71, 514, 108)), ('t4ia-scheme', 'scheme', 8, (102, 277, 514, 375)), ('t4ib-scheme', 'scheme', 8, (102, 394, 514, 530)), ('t4ii-scheme', 'scheme', 8, (102, 548, 514, 660)), ('t4iiia-scheme-1', 'scheme', 8, (102, 678, 514, 737)), ('t4iiia-scheme-2', 'scheme', 9, (102, 71, 514, 169)), ('t4iiib-scheme', 'scheme', 9, (102, 187, 514, 311)), ('t4iv-scheme', 'scheme', 9, (102, 342, 514, 543))]
assert not (root / 'regions.json').exists(), 'Do not overwrite actual inspection records'
rows = []
for key, kind, n, xy in items:
    path = corpus / ('exampapers' if kind == 'paper' else 'markingschemes') / '2011/LC008ALP000EV.pdf'
    with fitz.open(path) as doc:
        page = doc[n - 1]
        rect = fitz.Rect(*xy)
        region = [round(rect.x0 / page.rect.width, 8), round(rect.y0 / page.rect.height, 8),
                  round(rect.x1 / page.rect.width, 8), round(rect.y1 / page.rect.height, 8)]
        assert 0 <= region[0] < region[2] <= 1 and 0 <= region[1] < region[3] <= 1
        reconstructed = fitz.Rect(region[0] * page.rect.width, region[1] * page.rect.height,
                                  region[2] * page.rect.width, region[3] * page.rect.height)
        text = page.get_text(clip=rect)
        assert text == page.get_text(clip=reconstructed)
        # A wider horizontal check detects omitted right-edge words before visual inspection.
        expanded = fitz.Rect(0, rect.y0, page.rect.width, rect.y1)
        assert ' '.join(text.split()) == ' '.join(page.get_text(clip=expanded).split()), key
        png = root / (key + '.png')
        page.get_pixmap(matrix=fitz.Matrix(2.2, 2.2), clip=rect, alpha=False).save(png)
        (root / (key + '.txt')).write_text(text)
        rows.append({'key': key, 'kind': kind, 'pdfPage': n, 'pageSize': [page.rect.width, page.rect.height],
                     'pdfRect': list(rect), 'region': region, 'coordinateContract': 'Normalized x0,y0,x1,y1',
                     'sourcePath': str(path), 'sourceSha256': sha(path), 'imagePath': str(png),
                     'imageSha256': sha(png), 'text': text, 'normalizedReconstructionTextExact': True,
                     'fullHorizontalTextExact': True, 'actuallyInspected': False})
(root / 'regions.json').write_text(json.dumps(rows, indent=2, ensure_ascii=False) + '\n')
print('Created 14 source crops; endpoint reconstruction and full horizontal text checks pass. Actual inspection pending.')
