"""Verify inspected Chemistry overlays without widening their source boundaries."""
import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parents[3]
import sys
name = 'chemistry-soap.json' if '--soap' in sys.argv else 'chemistry-strong-base.json'
evidence = json.loads((ROOT / 'scripts/markbank/audit-20261130' / name).read_text())
cid = evidence['cardId']
authored = {card['id']: card for card in json.loads((ROOT / 'scripts/markbank/authored/chemistry.json').read_text())}
assert authored[cid] == evidence['authoredBefore'], 'Later Chemistry authoring needs renewed source review'
for file, key in [('card-corrections.json', 'correction'), ('card-source-bindings.json', 'binding')]:
    current = json.loads((ROOT / 'scripts/markbank' / file).read_text())['chemistry'][cid]
    assert current == evidence[key], f'Later Chemistry overlay: {file}'
for region in evidence['regions']:
    source = ROOT / region['source']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == region['sha256']
    assert region['visuallyInspected']
    with fitz.open(source) as pdf:
        page = pdf[region['page'] - 1]
        fractions = [round(value / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, value in enumerate(region['rect'])]
        assert region['region'] == {'p': region['page'], 'r': fractions}
        assert page.get_text(clip=fitz.Rect(region['rect'])) == region['text']
if 'sourceGeneralRule' in evidence:
    rule = evidence['sourceGeneralRule']
    assert hashlib.sha256((ROOT / rule['path']).read_bytes()).hexdigest() == rule['sha256']
print(f'{cid}: authored input, correction, binding and every inspected original-source region match exactly.')
