"""Bind actual preview captures to generated cards, cuts, assets and UI files.

This is provenance only, never automatic visual acceptance. Compare against the
final release; any relevant difference needs review and replacement captures.
"""
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
ROOT = Path(json.loads((HERE / 'isolated-preview.json').read_text())['root'])
head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
assert head == '859a766cc5b6fc80fb96faa244fa20ece1d09d5a'
assert not subprocess.check_output(['git', 'diff', '--name-only', 'HEAD'], cwd=ROOT, text=True).strip()
ids = {c['card'] for c in json.loads((HERE.parent / 'capture-samples/PCLIVEPREVIEW.json').read_text())['cards']}
js = '''import {pathToFileURL} from 'node:url';
const cards=[];
for (const path of process.argv.slice(1)) cards.push(...(await import(pathToFileURL(path).href)).CARDS);
process.stdout.write(JSON.stringify(cards));'''
paths = [ROOT / f'components/MarkBank/cards/physics-and-chemistry/{level}.ts' for level in ['higher', 'ordinary']]
result = subprocess.run(['node', '--experimental-strip-types', '--input-type=module', '-e', js,
                         *map(str, paths)], cwd=ROOT, capture_output=True, text=True, check=True)
cards = {c['id']: c for c in json.loads(result.stdout)}
assert ids <= set(cards) and len(ids) == 137
cut_file = json.loads((ROOT / 'components/MarkBank/cards/pictures/physics-and-chemistry.json').read_text())
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def stable(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
payloads = {}
for cid in sorted(ids):
    card = cards[cid]
    entries = cut_file['cards'].get(cid, [])
    stacks = [{'sourceIndex': entry[0], 'regions': [cut_file['cuts'][i] for i in entry[1]],
               'extra': entry[2:]} for entry in entries]
    figures = {}
    for field in ['figure', 'questionFigure']:
        value = card.get(field)
        if value and value.get('src', '').startswith('/'):
            path = ROOT / 'public' / value['src'].lstrip('/')
            assert path.exists(), path
            figures[field] = {'src': value['src'], 'sha256': sha(path)}
    value = {'generatedCard': card, 'resolvedCutStacks': stacks,
             'printedWords': cid in cut_file.get('printedWords', []), 'figures': figures}
    payloads[cid] = {'sha256': stable(value), **value}
tracked = subprocess.check_output(['git', 'ls-files', 'components', 'types', '*.css'], cwd=ROOT, text=True).splitlines()
ui = {}
for name in tracked:
    path = ROOT / name
    if '/cards/' in name or name.startswith('components/MarkBank/figures-'):
        continue
    if path.suffix in {'.ts', '.tsx', '.css'} and path.is_file():
        ui[name] = sha(path)
out = HERE / 'app-review/preview-content-bindings.json'
out.write_text(json.dumps({'previewCommit': head, 'cards': payloads, 'uiFileHashes': ui,
                           'purpose': 'Provenance only; personal acceptance stays in pairs.json. Any relevant final-release difference requires inspection and recapture.'}, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'cardsBound': len(payloads), 'uiFilesBound': len(ui), 'bytes': out.stat().st_size,
                  'sha256': sha(out), 'automaticAcceptance': False}))
