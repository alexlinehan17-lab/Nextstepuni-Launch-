"""Render exact reviewed boundaries and check the legacy generator in memory."""
import hashlib
import copy
import json
import shutil
import sys
from pathlib import Path

import fitz

assert shutil.disk_usage('.').free >= 8 * 1024 ** 3, 'Below plan disk floor'
HERE = Path(__file__).resolve().parent
review = json.loads((HERE / 'corrections.json').read_text())
previous_images = {image['image']: image for image in json.loads((HERE / 'regions.json').read_text())['images']} if (HERE / 'regions.json').exists() else {}
images, records = {}, []
for record in review['cards']:
    path = Path(record['sourcePath'])
    assert hashlib.sha256(path.read_bytes()).hexdigest() == record['sourceSha256']
    page_number, region = record['pdfPage'], record['region']
    key = f"{record['before']['year']}-{record['before']['level']}-{page_number}"
    if key not in images:
        document = fitz.open(path)
        page = document[page_number - 1]
        rect = fitz.Rect(region[0] * page.rect.width, region[1] * page.rect.height,
                         region[2] * page.rect.width, region[3] * page.rect.height)
        text = ' '.join(page.get_text(clip=rect).split())
        if record['id'] == 'clas-2022-ol-t3ivb':
            assert 'behaviour of Pompey' in text and 'Give an account' not in text and 'death of Pompey' not in text
        elif record['id'] == 'clas-2024-ol-q8c':
            assert 'Socrates' in text and 'Horace' not in text and 'strain the wine' not in text
        else:
            assert all(label not in text for label in ('(a)', '(b)', '(c)', '(i)')), text
        image = HERE / (key + '-region.png')
        page.get_pixmap(dpi=144, clip=rect).save(image)
        images[key] = dict(image=image.name, imageSha256=hashlib.sha256(image.read_bytes()).hexdigest(),
                           sourcePath=str(path), sourceSha256=record['sourceSha256'],
                           pdfPage=page_number, region=region, printedText=text, visuallyChecked=False)
        prior = previous_images.get(image.name, {})
        if all(prior.get(field) == images[key][field] for field in ('imageSha256', 'sourceSha256', 'pdfPage', 'region')):
            images[key]['visuallyChecked'] = prior.get('visuallyChecked', False)
            if prior.get('visuallyCheckedAt'):
                images[key]['visuallyCheckedAt'] = prior['visuallyCheckedAt']
    assert images[key]['region'] == region
    records.append(dict(cardId=record['id'], image=images[key]['image']))
(HERE / 'regions.json').write_text(json.dumps(dict(images=list(images.values()), cards=records),
                                           ensure_ascii=False, indent=2) + '\n')

sys.path.insert(0, 'scripts/markbank/authoring')
import cl_all
from cl_boundary_corrections import apply_boundary_corrections
before = [record['before'] for record in review['cards']]
after = [record['after'] for record in review['cards']]
assert apply_boundary_corrections(before) == after
assert apply_boundary_corrections(after) == after
manual = copy.deepcopy(before)
manual[0]['rows'][0]['contextNote'] = 'Preserved manual field outside this source-only overlay'
assert apply_boundary_corrections(manual)[0]['rows'] == manual[0]['rows']
bad_source = copy.deepcopy(before)
bad_source[0]['sourceMaterial']['pages'] = [999]
for invalid in (before[1:], before + [before[0]], bad_source):
    try:
        apply_boundary_corrections(invalid)
    except ValueError:
        continue
    raise AssertionError('Unreviewed source drift accepted')
generated = cl_all.build()[0]
current = json.loads(Path('scripts/markbank/authored/classical-studies.json').read_text())
strip = lambda card: {k: v for k, v in card.items() if k != 'coversAsks'}
generated = {card['id']: strip(card) for card in generated}
current = {card['id']: strip(card) for card in current}
assert len(current) == len(generated) == 516 and set(current) == set(generated)
differences = sorted(card_id for card_id in current if current[card_id] != generated[card_id])
assert differences == ['clas-2023-hl-q1b', 'clas-2023-hl-q8b', 'clas-2023-hl-q9b',
                       'clas-2024-ol-q1c', 'clas-2025-ol-q10c'], differences
(HERE / 'generator-check.json').write_text(json.dumps(dict(generatedCards=516,
    manifestNotReplaced=True, preExistingManualDifferencesPreserved=differences,
    sourceRegionsRendered=len(images), cardsWithBoundedSource=len(records),
    guardedIdempotentOverlayPreservesManualFields=True), indent=2) + '\n')
print(f'Rendered {len(images)} exact source regions for {len(records)} cards; generator preserves all five manual exceptions.')
