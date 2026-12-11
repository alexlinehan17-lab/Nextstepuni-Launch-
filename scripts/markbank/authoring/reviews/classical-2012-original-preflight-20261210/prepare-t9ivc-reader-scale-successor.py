#!/usr/bin/env python3
"""Preserve original relative print size using existing per-region blank masks.

Writes source-review proposals only. No app build, PDF render or shared edit.
"""
import copy
import datetime
import hashlib
import json
import pathlib
import subprocess

root = pathlib.Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
load = lambda name: json.loads((root / name).read_text())
write = lambda name, data: (root / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
old = load('higher-art-philosophy-source-regions-context-v3.json')
new = copy.deepcopy(old)
task = next(t for t in new['tasks'] if t['sourceKey'] == 't9ivc')
own = task['paper'][2]['region']
retained = []
for entry in task['paper'][:2]:
    original = copy.deepcopy(entry['region'])
    region = entry['region']
    region['x0'], region['x1'] = own['x0'], own['x1']
    region['h'] = [
        [region['x0'], region['y0'], original['x0'], region['y1']],
        [original['x1'], region['y0'], region['x1'], region['y1']],
    ]
    assert region['x0'] < original['x0'] < original['x1'] < region['x1']
    assert region['y0'] == original['y0'] and region['y1'] == original['y1']
    entry['retainedOriginalRectangle'] = original
    entry['actuallyViewedAsCrop'] = False
    entry['scope'] = 'Same exact antecedent pixels at original relative scale and horizontal position; existing h masks leave sibling command/marks blank.'
    retained.append({'label': entry['label'], 'exactRetainedRectangle': original, 'newRegion': region, 'expectedText': entry['expectedText']})
assert all(a == b for a, b in zip(old['tasks'], new['tasks']) if a['sourceKey'] != 't9ivc')
new['at'] = now
new['status'] = 'SOURCE_REVIEWED_WORDS_READER_SCALE_SUCCESSOR_REQUIRES_ACTUAL_UI_AND_INDEPENDENT_ACCEPTANCE'
new['readerScaleRevision'] = {
    'finding': 'The actual 390px reader scaled the two tight antecedent strips much larger than the own question.',
    'priorRegionsSha256': sha(root / 'higher-art-philosophy-source-regions-context-v3.json'),
    'retainedContent': 'Exactly the same source pixels; added surrounding blank paper uses existing region h masks.',
    'allThreePaperRegionsSameWidth': own['x1'] - own['x0'],
    'sharedCodeChanged': False,
}
region_name = 'higher-art-philosophy-source-regions-context-v4.json'
assert not (root / region_name).exists()
write(region_name, new)

old_script = root / 'assemble-higher-existing-shapes13-context-v2.py'
script = old_script.read_text().replace('higher-art-philosophy-source-regions-context-v3.json', region_name)
script = script.replace('proposal-context-v2.json', 'proposal-context-v3.json').replace('assembly-context-v2.json', 'assembly-context-v3.json')
before = " c=e['region'];return {'p':c['p'],'r':[c[k] for k in ['x0','y0','x1','y1']]}"
after = " c=e['region'];out={'p':c['p'],'r':[c[k] for k in ['x0','y0','x1','y1']]}\n if c.get('h'):out['h']=c['h']\n return out"
assert before in script
script = script.replace(before, after)
script_name = 'assemble-higher-existing-shapes13-context-v3.py'
assert not (root / script_name).exists()
(root / script_name).write_text(script)
subprocess.run(['python3', str(root / script_name)], check=True)
prior_cards = load('higher-existing-shapes13-cards-proposal-context-v2.json')
cards = load('higher-existing-shapes13-cards-proposal-context-v3.json')
for prior, current in zip(prior_cards, cards):
    if prior['id'] != 'clas-2012-hl-t9ivc':
        assert prior == current
        continue
    expected = copy.deepcopy(prior)
    expected['sourceMaterial']['regions'] = [
        {'p': e['region']['p'], 'r': [e['region'][k] for k in ['x0', 'y0', 'x1', 'y1']], **({'h': e['region']['h']} if e['region'].get('h') else {})}
        for e in task['paper']
    ]
    assert current == expected
assert (root / 'higher-existing-shapes13-filings-proposal-context-v2.json').read_bytes() == (root / 'higher-existing-shapes13-filings-proposal-context-v3.json').read_bytes()
outputs = [region_name, script_name, 'higher-existing-shapes13-cards-proposal-context-v3.json', 'higher-existing-shapes13-filings-proposal-context-v3.json', 'higher-existing-shapes13-proposal-assembly-context-v3.json']
receipt = {
    'at': now,
    'status': 'PREPARED_SOURCE_COORDINATE_CORRECTION_ACTUAL_RENDER_NOT_YET_ACCEPTED',
    'priorSourceHead': 'd2c1cf6f00e9e6ddf98c1cd041d91d798ccac31a',
    'priorSourceIndependentSha256': 'ee7a770534be1b15f9264b55f5bb1df7fbef57dd562f0ba9e35e33740f6a3323',
    'observedRun': 48677124626,
    'observedPack': 'context-successor-ui-preparation/run-48677124626/batch1-390-light-native',
    'observedSheets': ['sheets/source-004.png'],
    'finding': 'The two antecedent fragments were legible and complete but enlarged independently, substantially more than the own question. Preserve original relative type size and horizontal position.',
    'retainedSourcePixels': retained,
    'changedCardIds': ['clas-2012-hl-t9ivc'],
    'onlyCardDelta': 'First two printed-question region bounding widths plus h blank masks; no changed words, source ink, own question region, stem, tariff, guidance, identity or filing.',
    'otherHigherCardsExact': 12,
    'otherArtPhilosophyTasksExact': 33,
    'filingBytesExact': True,
    'sourceContractUnchangedSha256': sha(root / 'higher-art-philosophy-source-contracts-context-v3.json'),
    'outputs': {name: sha(root / name) for name in outputs},
    'preparationScriptSha256': sha(pathlib.Path(__file__)),
    'sharedProductEdit': False,
    'localRenderOrAppBuild': False,
    'sourceIndependentAcceptancePending': True,
    'freshActualUiRequired': True,
    'productImported': False,
    'releaseAccepted': False,
}
write('higher-t9ivc-reader-scale-successor.json', receipt)
print(json.dumps({'outputs': receipt['outputs'], 'receiptSha256': sha(root / 'higher-t9ivc-reader-scale-successor.json')}))
