from pathlib import Path
import json, fitz, hashlib

root = Path(__file__).parent
corpus = Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
items = [('t6ia-question', 'paper', 4, (35, 399, 560, 419)), ('t6ib-question', 'paper', 4, (61, 424, 560, 457)), ('t6iia-question', 'paper', 4, (35, 475, 560, 495)), ('t6iib-question', 'paper', 4, (61, 500, 560, 520)), ('t6iii-question', 'paper', 4, (35, 538, 560, 571)), ('t6iv-question', 'paper', 4, (35, 589, 560, 609)), ('general-valid-points', 'scheme', 3, (102, 71, 514, 108)), ('t6ia-scheme', 'scheme', 11, (102, 187, 514, 272)), ('t6ib-scheme', 'scheme', 11, (102, 277, 514, 414)), ('t6iia-scheme', 'scheme', 11, (102, 432, 514, 530)), ('t6iib-scheme', 'scheme', 11, (102, 536, 514, 737)), ('t6iii-scheme', 'scheme', 12, (102, 71, 514, 337)), ('t6iv-scheme', 'scheme', 12, (102, 355, 514, 453))]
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
print('Created 13 source crops; endpoint reconstruction and full horizontal text checks pass. Actual inspection pending.')
