"""Replay inspected Agricultural Science overlays without overwriting later reviews."""
from copy import deepcopy
import hashlib
import json
import re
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
                if 'pixels' in crop:
                    pix = page.get_pixmap(clip=fitz.Rect(crop['rect']), dpi=crop['dpi'])
                    assert dict(width=pix.width, height=pix.height, channels=pix.n, sha256=hashlib.sha256(pix.samples).hexdigest()) == crop['pixels']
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
    if not write:
        assert bindings == json.loads(BINDINGS.read_text()), 'Bindings must equal replayed evidence'
        assert corrections == json.loads(CORRECTIONS.read_text()), 'Corrections must equal replayed evidence'
    if write:
        for path, data in [(BINDINGS, bindings), (CORRECTIONS, corrections)]:
            raw = path.read_text()
            match = re.search(r'(?m)^([ ]*)"agricultural-science":\s*', raw)
            assert match, 'The reviewed subject must already exist'
            start = match.end()
            _, length = json.JSONDecoder().raw_decode(raw[start:])
            indent = len(match.group(1))
            lines = json.dumps(data['agricultural-science'], indent=indent, ensure_ascii=False).splitlines()
            block = '\n'.join([lines[0], *[' ' * indent + line for line in lines[1:]]])
            updated = raw[:start] + block + raw[start + length:]
            assert json.loads(updated) == data
            path.write_text(updated)
    print(f"Verified {len(source_hashes)} original PDFs, all inspected regions, seven authored inputs, idempotent overlays and conflict refusals.")


if __name__ == '__main__':
    import sys
    verify(write='--write' in sys.argv)
