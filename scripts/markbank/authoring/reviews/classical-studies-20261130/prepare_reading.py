"""Render retained source pages and extract supporting text; no ask parsing."""
from pathlib import Path
import argparse, hashlib, json
import fitz
from PIL import Image, ImageDraw

p = argparse.ArgumentParser()
p.add_argument('year', type=int)
p.add_argument('level', choices=['hl', 'ol'])
args = p.parse_args()
root = Path.cwd()
review = Path(__file__).resolve().parent
inventory = json.loads((review / 'source-inventory.json').read_text())
out = review / f'{args.year}-{args.level}'
out.mkdir(exist_ok=True)
renders = root / 'tmp/pdfs' / f'classical-{args.year}-{args.level}'
renders.mkdir(parents=True, exist_ok=True)
sources = []
for row in inventory['files']:
    if int(row['archive']['year']) != args.year or row['level'] != args.level:
        continue
    path = root / row['path']
    if not path.is_file():
        sources.append({'role': row['role'], 'missingLocalFile': row['path']})
        continue
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == row['sha256']
    role = row['role']
    document = fitz.open(path)
    pages = []
    tiles = []
    for i, page in enumerate(document, 1):
        text = page.get_text(sort=True)
        pages.append({'pdfPage': i, 'text': text})
        png = renders / f'{role}-{i:02}.png'
        page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False).save(png)
        with Image.open(png) as image:
            image.thumbnail((220, 300))
            tile = Image.new('RGB', (236, 328), 'white')
            tile.paste(image, ((236-image.width)//2, 20))
            ImageDraw.Draw(tile).text((5, 5), f'{role} PDF page {i}', fill='black')
            tiles.append(tile)
    overview = Image.new('RGB', (236*4, 328*((len(tiles)+3)//4)), '#dddddd')
    for i, tile in enumerate(tiles):
        overview.paste(tile, ((i%4)*236, (i//4)*328))
    overview.save(renders / f'{role}-overview.png')
    (out / f'{role}-pages.json').write_text(json.dumps(pages, ensure_ascii=False, indent=2)+'\n')
    (out / f'{role}.txt').write_text('\n\n'.join(f'PDF PAGE {p["pdfPage"]}\n{p["text"]}' for p in pages)+'\n')
    sources.append({'role': role, 'path': row['path'], 'sha256': digest,
                    'pdfPages': len(document), 'officialFileid': row['archive']['fileid'],
                    'renderDpi': 108, 'renders': str(renders.relative_to(root))})
    document.close()
(out / 'sources.json').write_text(json.dumps(sources, indent=2)+'\n')
print(json.dumps({'sitting': f'{args.year}-{args.level}', 'sources': sources, 'readStatus': 'Prepared for visual reading; no count asserted.'}))
