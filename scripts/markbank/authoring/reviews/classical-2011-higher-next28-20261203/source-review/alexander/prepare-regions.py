from pathlib import Path
import json, fitz, hashlib

root = Path(__file__).parent
corpus = Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
items = [
    ('t2i-question', 'paper', 2, (35, 458, 568, 490)),
    ('arrian-quotation', 'paper', 2, (35, 514, 568, 533)),
    ('t2iia-question', 'paper', 2, (61, 539, 568, 571)),
    ('t2iib-question', 'paper', 2, (61, 577, 568, 597)),
    ('t2iiia-question', 'paper', 2, (35, 621, 568, 640)),
    ('t2iiib-question', 'paper', 2, (35, 646, 568, 679)),
    ('t2iva-question', 'paper', 2, (35, 697, 568, 716)),
    ('t2ivb-question', 'paper', 2, (61, 722, 568, 742)),
    ('general-valid-points', 'scheme', 3, (102, 71, 514, 108)),
    ('t2i-scheme', 'scheme', 5, (102, 110, 514, 284)),
    ('t2iia-scheme', 'scheme', 5, (102, 303, 514, 503)),
    ('t2iib-scheme', 'scheme', 5, (102, 510, 514, 607)),
    ('t2iiia-scheme', 'scheme', 5, (102, 613, 514, 685)),
    ('t2iiib-scheme', 'scheme', 6, (102, 71, 514, 349)),
    ('t2iva-scheme', 'scheme', 6, (102, 355, 514, 452)),
    ('t2ivb-scheme', 'scheme', 6, (102, 458, 514, 595)),
]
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
print('Created 16 source crops; endpoint reconstruction and full horizontal text checks pass. Actual inspection pending.')
