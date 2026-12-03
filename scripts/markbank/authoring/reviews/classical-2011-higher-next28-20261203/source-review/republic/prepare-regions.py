from pathlib import Path
import json, fitz, hashlib

root = Path(__file__).parent
corpus = Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
items = [('t3ia-question', 'paper', 3, (35, 60, 560, 80)), ('t3ib-question', 'paper', 3, (61, 86, 560, 105)), ('t3ii-question', 'paper', 3, (35, 123, 560, 156)), ('t3iiia-question', 'paper', 3, (35, 174, 560, 194)), ('t3iiib-question', 'paper', 3, (61, 199, 560, 219)), ('t3iiic-question', 'paper', 3, (61, 224, 560, 245)), ('t3iv-question', 'paper', 3, (35, 262, 560, 283)), ('general-valid-points', 'scheme', 3, (102, 71, 514, 108)), ('t3ia-scheme-1', 'scheme', 6, (102, 652, 514, 724)), ('t3ia-scheme-2', 'scheme', 7, (102, 71, 514, 104)), ('t3ib-scheme', 'scheme', 7, (102, 110, 514, 220)), ('t3ii-scheme', 'scheme', 7, (102, 226, 514, 388)), ('t3iiia-scheme', 'scheme', 7, (102, 394, 514, 491)), ('t3iiib-scheme', 'scheme', 7, (102, 497, 514, 608)), ('t3iiic-scheme', 'scheme', 7, (102, 613, 514, 672)), ('t3iv-scheme-1', 'scheme', 7, (102, 678, 514, 737)), ('t3iv-scheme-2', 'scheme', 8, (102, 71, 514, 233))]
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
