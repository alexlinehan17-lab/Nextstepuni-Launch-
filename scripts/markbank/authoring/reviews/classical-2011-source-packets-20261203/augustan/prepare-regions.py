from pathlib import Path
import json, fitz, hashlib

root = Path(__file__).parent
corpus = Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
items = [('t7ia-question', 'paper', 5, (35, 47, 560, 64)), ('t7ib-question', 'paper', 5, (61, 67, 560, 95)), ('t7ii-question', 'paper', 5, (35, 107, 560, 136)), ('t7iiia-question', 'paper', 5, (35, 148, 560, 165)), ('t7iiib-question', 'paper', 5, (61, 170, 560, 187)), ('ovid-stem', 'paper', 5, (35, 199, 560, 216)), ('t7iva-question', 'paper', 5, (61, 224, 560, 241)), ('t7ivb-question', 'paper', 5, (61, 246, 560, 263)), ('general-valid-points', 'scheme', 3, (102, 71, 514, 108)), ('t7ia-scheme', 'scheme', 12, (102, 523, 514, 632)), ('t7ib-scheme', 'scheme', 12, (102, 652, 514, 736)), ('t7ii-scheme', 'scheme', 13, (102, 71, 514, 180)), ('t7iiia-scheme', 'scheme', 13, (102, 187, 514, 412)), ('t7iiib-scheme', 'scheme', 13, (102, 420, 514, 503)), ('t7iva-scheme', 'scheme', 13, (102, 523, 514, 645)), ('t7ivb-scheme-1', 'scheme', 13, (102, 652, 514, 723)), ('t7ivb-scheme-2', 'scheme', 14, (102, 71, 514, 103))]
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
print('Created 17 source crops; endpoint reconstruction and full horizontal text checks pass. Actual inspection pending.')
