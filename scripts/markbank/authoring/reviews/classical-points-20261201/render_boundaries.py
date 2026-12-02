"""Render exact task attachments and reject printed neighbouring labels."""
import hashlib
import json
import shutil
from pathlib import Path

import fitz

assert shutil.disk_usage('.').free >= 8 * 1024 ** 3, 'Below plan disk floor'
HERE = Path(__file__).resolve().parent
cards = json.loads((HERE / 'cards.json').read_text())
records = []
for card in cards:
    source = card['sourceMaterial']
    path = Path('paper-trail-corpus/exampapers/2026') / (source['sourceFileid'] + '.pdf')
    page_number = source['pages'][0]
    region = source['regions'][0]
    doc = fitz.open(path)
    page = doc[page_number - 1]
    rect = fitz.Rect(region[0] * page.rect.width, region[1] * page.rect.height,
                     region[2] * page.rect.width, region[3] * page.rect.height)
    clipped_text = page.get_text(clip=rect)
    lines = {line.strip() for line in clipped_text.splitlines()}
    if card['id'].endswith('q6a'):
        assert 'I' in lines and 'H' not in lines and 'Crito!' not in clipped_text
    if card['id'].endswith('q3b'):
        assert 'D' in lines and 'E' not in lines
    if card['id'].endswith('q7a'):
        assert 'J' in lines and 'K' not in lines
    if card['id'].endswith('q7b'):
        assert {'J', 'K'} <= lines
    if card['id'].endswith('q4b'):
        assert all(word in clipped_text for word in ('True', 'False', 'stele', 'lekythos'))
        assert 'mourners' not in clipped_text and 'most interesting' not in clipped_text
    image = HERE / 'pages' / (card['id'] + '-region.png')
    page.get_pixmap(dpi=144, clip=rect).save(image)
    records.append(dict(cardId=card['id'], pdfPage=page_number, region=region,
                        sourcePath=str(path), sourceSha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                        image='pages/' + image.name, imageSha256=hashlib.sha256(image.read_bytes()).hexdigest(),
                        printedText=clipped_text, neighbouringLabelsExcluded=True, visuallyChecked=False))
(HERE / 'boundaries.json').write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n')
print('Rendered seven task-only attachments; printed neighbouring labels excluded. Visual checks still required.')
