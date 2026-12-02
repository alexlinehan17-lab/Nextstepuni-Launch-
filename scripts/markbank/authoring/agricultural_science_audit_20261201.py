"""Replay inspected Agricultural Science overlays without overwriting later reviews."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / 'scripts/markbank/audit-20261130/agricultural-science-original-issues.json'
BINDINGS = ROOT / 'scripts/markbank/card-source-bindings.json'
CORRECTIONS = ROOT / 'scripts/markbank/card-corrections.json'


def apply_record(records, item, name):
    before, after = item[name + 'Before'], item[name + 'After']
    current = records.get(item['cardId'])
    if current not in [before, after, *item.get(name + 'Predecessors', [])]:
        raise ValueError(f"Later Agricultural Science {name} needs review: {item['cardId']}")
    if after is None:
        records.pop(item['cardId'], None)
    else:
        records[item['cardId']] = deepcopy(after)


def verify(write=False):
    import fitz
    evidence = json.loads(EVIDENCE.read_text())
    bindings, corrections = json.loads(BINDINGS.read_text()), json.loads(CORRECTIONS.read_text())
    authored = {c['id']: c for c in json.loads((ROOT / 'scripts/markbank/authored/agricultural-science.json').read_text())}
    source_hashes = set()
    for item in evidence['cards']:
        expected = deepcopy(item['authoredBefore'])
        current = deepcopy(authored[item['cardId']])
        if item['cardId'] == 'agsci-2025-hl-q1a':
            # #442 independently removes this unprinted note; never restore it.
            assert current['rows'][0].get('contextNote') in (None, expected['rows'][0].get('contextNote')), 'Later breed description needs review'
            expected['rows'][0].pop('contextNote', None)
            current['rows'][0].pop('contextNote', None)
        assert current == expected, f"Authored source changed: {item['cardId']}"
        for source in item['sources']:
            assert hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == source['sha256']
            source_hashes.add(source['path'])
        for crop in item['regions']:
            with fitz.open(ROOT / crop['source']) as doc:
                page = doc[crop['page'] - 1]
                assert page.rect.contains(fitz.Rect(crop['rect']))
                normal = [round(v / (page.rect.width if i % 2 == 0 else page.rect.height), 8) for i, v in enumerate(crop['rect'])]
                assert crop['region'] == {'p': crop['page'], 'r': normal}
        for collection, name in [(bindings, 'binding'), (corrections, 'correction')]:
            subject = collection['agricultural-science']
            apply_record(subject, item, name)
            again = deepcopy(subject)
            apply_record(again, item, name)
            assert again == subject
            bad = {item['cardId']: {'unreviewed': True}}
            try:
                apply_record(bad, item, name)
            except ValueError:
                pass
            else:
                raise AssertionError('Conflicting source review was accepted')
    if write:
        for path, data in [(BINDINGS, bindings), (CORRECTIONS, corrections)]:
            path.write_text(json.dumps(data, indent=1 if path == CORRECTIONS else 2, ensure_ascii=False) + '\n')
    print(f"Verified {len(source_hashes)} original PDFs, all inspected regions, six authored inputs, idempotent overlays and conflict refusals.")


if __name__ == '__main__':
    import sys
    verify(write='--write' in sys.argv)
