"""Pin the inspected source boundaries for the existing correction set."""
import copy
import hashlib
import json
import subprocess
from pathlib import Path

BASE = '7d4f7c02f229f6d0b914568db7d033f5f5f7cac0'
HERE = Path(__file__).resolve().parent
manifest = json.loads(subprocess.check_output([
    'git', 'show', BASE + ':scripts/markbank/authored/classical-studies.json']))
stems = json.loads((HERE.parent / 'full-stems/full-stems.json').read_text())
regions = {
    (2023, 'higher', 11): [0.09, 0.09, 0.91, 0.31],
    (2023, 'higher', 12): [0.09, 0.09, 0.91, 0.465],
    (2023, 'ordinary', 12): [0.09, 0.09, 0.91, 0.35],
    (2024, 'ordinary', 10): [0.09, 0.09, 0.91, 0.382],
    (2025, 'higher', 5): [0.09, 0.09, 0.91, 0.255],
    (2025, 'higher', 6): [0.09, 0.09, 0.91, 0.33],
    (2025, 'higher', 8): [0.09, 0.09, 0.91, 0.25],
    (2025, 'higher', 10): [0.09, 0.09, 0.92, 0.63],
    (2025, 'higher', 16): [0.09, 0.14, 0.91, 0.495],
    (2025, 'ordinary', 12): [0.09, 0.09, 0.91, 0.36],
}
records = []
source_by_id = {record['id']: record['source'] for record in stems['cards']}
for before in manifest:
    card_id = before['id']
    if card_id not in source_by_id and card_id not in ('clas-2024-ol-q8c', 'clas-2022-ol-t3ivb'):
        continue
    after = copy.deepcopy(before)
    if card_id in source_by_id:
        source = source_by_id[card_id]
        page = source['paperPage']
        region = regions[(before['year'], before['level'], page)]
        source_path = source['path']
        source_hash = source['sha256']
        reason = 'Complete shared passage, headings and choice instructions; neighbouring assessed prompts and writing spaces excluded.'
    else:
        page = 12 if card_id == 'clas-2024-ol-q8c' else 3
        region = [0.09, 0.645, 0.91, 0.665] if page == 12 else [0.09, 0.373, 0.92, 0.391]
        source_path = f"paper-trail-corpus/exampapers/{before['year']}/LC008GLP000EV.pdf"
        source_hash = hashlib.sha256(Path(source_path).read_bytes()).hexdigest()
        reason = ('Only the Crito (c) prompt; the unrelated Horace passage and (a)/(b) excluded.'
                  if page == 12 else 'Only Pompey (b); the necessary named-battle fact from (a) remains as explicitly labelled exact context text.')
    after['sourceMaterial']['regions'] = [region]
    after['sourceMaterial']['sourceFileid'] = Path(source_path).stem
    if card_id == 'clas-2022-ol-t3ivb':
        prefix = '(a) Give an account of '
        assert before['stem'].startswith(prefix)
        after['stem'] = 'Context from part (a):\n' + before['stem'][len(prefix):]
        after['sourceMaterial']['label'] = 'Topic 3(iv)(b)'
        after['sourceMaterial']['title'] = 'The printed question (b)'
    if card_id == 'clas-2023-hl-q10b':
        prior = '(a) Name the feature of epic poetry found in both Text A and Text B.'
        assert before['stem'].endswith(prior)
        after['stem'] = before['stem'][:-len(prior)] + 'Context from part (a):\n' + prior[len('(a) Name '):]
        reason += ' The exact feature phrase from (a) remains as labelled context for “other”, without adding its separate Name instruction.'
    assert hashlib.sha256(Path(source_path).read_bytes()).hexdigest() == source_hash
    records.append(dict(id=card_id, before=before, after=after,
                        changedFields=[key for key in after if before.get(key) != after[key]],
                        sourcePath=source_path, sourceSha256=source_hash, pdfPage=page,
                        region=region, reason=reason))
assert len(records) == 23
HERE.mkdir(exist_ok=True)
(HERE / 'corrections.json').write_text(json.dumps(dict(
    base=BASE, rule='CARD-STANDARD section 11, Alex 1 December 2026',
    contextAnnotation='Context from part (a): is an app label. The following text is an exact substring of the printed preceding part; no answer is supplied.',
    cards=records), ensure_ascii=False, indent=2) + '\n')
print('Prepared 23 bounded attachments; no manifest written.')
