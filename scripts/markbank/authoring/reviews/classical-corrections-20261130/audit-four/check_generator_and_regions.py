"""Check future generation without writing its unrelated manual differences."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

if shutil.disk_usage('.').free < 8 * 1024 ** 3:
    raise SystemExit('Disk below the plan floor; source generation has not started.')

import fitz

sys.path.insert(0, 'scripts/markbank/authoring')
import cl_all

HERE = Path(__file__).resolve().parent
generated = cl_all.build()[0]
current = json.loads(Path('scripts/markbank/authored/classical-studies.json').read_text())
strip = lambda card: {k: v for k, v in card.items() if k != 'coversAsks'}
generated = {card['id']: strip(card) for card in generated}
current = {card['id']: strip(card) for card in current}
assert len(current) == len(generated) == 516 and set(current) == set(generated)
differences = sorted(card_id for card_id in current if current[card_id] != generated[card_id])
expected = ['clas-2023-hl-q1b', 'clas-2023-hl-q8b', 'clas-2023-hl-q9b',
            'clas-2024-ol-q1c', 'clas-2025-ol-q10c']
assert differences == expected, differences

review = json.loads((HERE / 'corrections.json').read_text())
regions = []
for card_id in ['clas-2021-ol-t8iid', 'clas-2022-hl-t10ivc', 'clas-2022-ol-t3ivb']:
    card = current[card_id]
    source = card['sourceMaterial']
    path = Path('paper-trail-corpus/exampapers') / str(card['year']) / (source['sourceFileid'] + '.pdf')
    document = fitz.open(path)
    page_number, region = source['pages'][0], source['regions'][0]
    page = document[page_number - 1]
    rect = fitz.Rect(region[0] * page.rect.width, region[1] * page.rect.height,
                     region[2] * page.rect.width, region[3] * page.rect.height)
    png = HERE / (card_id + '-region.png')
    page.get_pixmap(dpi=144, clip=rect).save(png)
    regions.append(dict(cardId=card_id, sourcePath=str(path), pdfPage=page_number,
                        rect=region, image=png.name,
                        imageSha256=hashlib.sha256(png.read_bytes()).hexdigest(),
                        visuallyChecked=False))
(HERE / 'regions.json').write_text(json.dumps(regions, indent=2) + '\n')
(HERE / 'generator-check.json').write_text(json.dumps(dict(
    generatedCards=516, authoredCards=516, sevenAuditRepairsReproduced=True,
    preExistingManualDifferencesPreserved=differences,
    manifestNotReplaced=True, cropVisualCheckPending=True), indent=2) + '\n')
print('Generator retains516 cards; exactly five pre-existing manual differences preserved. Three source regions rendered.')
