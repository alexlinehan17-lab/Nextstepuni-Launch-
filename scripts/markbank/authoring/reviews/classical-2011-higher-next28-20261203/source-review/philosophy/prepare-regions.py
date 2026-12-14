from pathlib import Path
import json, fitz, hashlib

root = Path(__file__).parent
corpus = Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
items = [('t9ia-question', 'paper', 6, (35, 58, 560, 72.5)), ('t9ib-question', 'paper', 6, (61, 72.6, 560, 85.2)), ('t9ic-question', 'paper', 6, (61, 85.3, 560, 100)), ('t9ii-question', 'paper', 6, (35, 114, 560, 131)), ('t9iiia-question', 'paper', 6, (61, 166, 560, 180.5)), ('t9iiib-question', 'paper', 6, (61, 180.6, 560, 193.2)), ('t9iiic-question', 'paper', 6, (61, 193.3, 560, 208)), ('t9iva-question', 'paper', 6, (35, 222, 560, 236.9)), ('t9ivb-question', 'paper', 6, (61, 237, 560, 252)), ('education-stem', 'paper', 6, (35, 145, 560, 162)), ('general-valid-points', 'scheme', 3, (102, 71, 514, 108)), ('t9ia-scheme', 'scheme', 16, (102, 187, 514, 297)), ('t9ib-scheme', 'scheme', 16, (102, 303, 514, 387)), ('t9ic-scheme', 'scheme', 16, (102, 407, 514, 478)), ('t9ii-scheme', 'scheme', 16, (102, 510, 514, 581)), ('t9iiia-scheme', 'scheme', 16, (102, 588, 514, 697)), ('t9iiib-scheme', 'scheme', 17, (102, 71, 514, 155)), ('t9iiic-scheme', 'scheme', 17, (102, 161, 514, 219)), ('t9iva-scheme', 'scheme', 17, (102, 226, 514, 336)), ('t9ivb-scheme', 'scheme', 17, (102, 342, 514, 400))]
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
print('Created 20 source crops; endpoint reconstruction and full horizontal text checks pass. Actual inspection pending.')
