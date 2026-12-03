from pathlib import Path
import json, fitz, hashlib

root = Path(__file__).parent
corpus = Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Studies-20261130/paper-trail-corpus')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
items = [('t8ia-question', 'paper', 5, (35, 345, 560, 362)), ('t8ib-question', 'paper', 5, (61, 367, 560, 384)), ('t8ic-question', 'paper', 5, (61, 389, 560, 406)), ('t8id-question', 'paper', 5, (61, 411, 560, 428)), ('t8iia-question', 'paper', 5, (61, 465, 560, 482)), ('t8iib-question', 'paper', 5, (61, 486, 560, 504)), ('t8iic-question', 'paper', 5, (61, 508, 560, 526)), ('t8iid-question', 'paper', 5, (61, 530, 560, 548)), ('t8iiia-question', 'paper', 5, (61, 584, 560, 602)), ('t8iiib-question', 'paper', 5, (61, 606, 560, 624)), ('t8iiic-question', 'paper', 5, (61, 628, 560, 646)), ('t8iiid-question', 'paper', 5, (61, 650, 560, 667)), ('t8iva-question', 'paper', 5, (35, 678, 560, 696)), ('t8ivb-question', 'paper', 5, (61, 700, 560, 718)), ('t8ivc-question', 'paper', 5, (61, 722, 560, 740)), ('t8ivd-question', 'paper', 5, (61, 744, 560, 762)), ('t8ive-question', 'paper', 5, (61, 766, 560, 784)), ('theatre-stem', 'paper', 5, (35, 439, 560, 457)), ('stele-stem', 'paper', 5, (35, 559, 560, 576)), ('general-valid-points', 'scheme', 3, (102, 71, 514, 108)), ('t8ia-scheme', 'scheme', 14, (102, 174, 514, 193)), ('t8ib-scheme', 'scheme', 14, (102, 213, 514, 232)), ('t8ic-scheme', 'scheme', 14, (102, 252, 514, 348)), ('t8id-scheme', 'scheme', 14, (102, 355, 514, 426)), ('t8iia-scheme', 'scheme', 14, (102, 471, 514, 490)), ('t8iib-scheme', 'scheme', 14, (102, 497, 514, 516)), ('t8iic-scheme', 'scheme', 14, (102, 523, 514, 594)), ('t8iid-scheme', 'scheme', 14, (102, 600, 514, 723)), ('t8iiia-scheme', 'scheme', 15, (102, 84, 514, 103)), ('t8iiib-scheme', 'scheme', 15, (102, 123, 514, 219)), ('t8iiic-scheme', 'scheme', 15, (102, 226, 514, 284)), ('t8iiid-scheme', 'scheme', 15, (102, 290, 514, 413)), ('t8iva-scheme', 'scheme', 15, (102, 458, 514, 478)), ('t8ivb-scheme', 'scheme', 15, (102, 484, 514, 516)), ('t8ivc-scheme', 'scheme', 15, (102, 523, 514, 555)), ('t8ivd-scheme', 'scheme', 15, (102, 562, 514, 633)), ('t8ive-1-scheme', 'scheme', 15, (102, 652, 514, 736)), ('t8ive-2-scheme', 'scheme', 16, (102, 71, 514, 116)), ('photograph-A', 'paper-x', 1, (26, 180, 435, 617)), ('photograph-B', 'paper-x', 2, (26, 24, 538, 309)), ('photograph-C', 'paper-x', 3, (26, 43, 214, 706)), ('photograph-D', 'paper-x', 3, (278, 43, 548, 536))]
assert not (root / 'regions.json').exists(), 'Do not overwrite actual inspection records'
rows = []
for key, kind, n, xy in items:
    path = corpus / ('markingschemes' if kind == 'scheme' else 'exampapers') / '2011' / ('LC008ALP004EV.pdf' if kind == 'paper-x' else 'LC008ALP000EV.pdf')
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
        if kind != 'paper-x':
            assert ' '.join(text.split()) == ' '.join(page.get_text(clip=expanded).split()), key
        else:
            contained=[x for x in page.get_image_info() if rect.contains(fitz.Rect(x['bbox']))]
            assert len(contained)==(2 if key=='photograph-D' else 1),key
            assert text.strip()==key[-1]+'.', (key,text)
        png = root / (key + '.png')
        page.get_pixmap(matrix=fitz.Matrix(2.2, 2.2), clip=rect, alpha=False).save(png)
        (root / (key + '.txt')).write_text(text)
        rows.append({'key': key, 'kind': kind, 'pdfPage': n, 'pageSize': [page.rect.width, page.rect.height],
                     'pdfRect': list(rect), 'region': region, 'coordinateContract': 'Normalized x0,y0,x1,y1',
                     'sourcePath': str(path), 'sourceSha256': sha(path), 'imagePath': str(png),
                     'imageSha256': sha(png), 'text': text, 'normalizedReconstructionTextExact': True,
                     'fullHorizontalTextExact': True if kind != 'paper-x' else 'Not applicable: own labelled photograph; all own original image boxes fully contained, sibling excluded', 'actuallyInspected': False})
(root / 'regions.json').write_text(json.dumps(rows, indent=2, ensure_ascii=False) + '\n')
print('Created 42 source crops; endpoint reconstruction and full horizontal text checks pass. Actual inspection pending.')
