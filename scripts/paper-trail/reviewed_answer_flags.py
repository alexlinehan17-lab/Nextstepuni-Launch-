#!/usr/bin/env python3
"""Restore answer controls only for individually reviewed, hash-pinned maps.

Used by build-index.py and, with --write/--check, for a scoped index rebuild
that does not require rerunning the archive harvest. Publication precedes flags.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = Path(__file__).with_name('reviewed-answer-flags-20261202.json')
# Junior Cycle answer maps checked by eye paper by paper (answers lane, from
# 15 December 2026). Kept apart so the 2 December set stays exactly as reviewed.
JC_MANIFEST = Path(__file__).with_name('reviewed-answer-flags-jc.json')
MANIFESTS = (MANIFEST, JC_MANIFEST)
# Same words as build-index.py's CROSS_LANG_SCHEMES note, shown above the paper.
CROSS_LANG_NOTE = 'Irish paper with the matching English marking scheme.'


def load_reviewed(root=ROOT, manifest=None):
    reviewed = {}
    manifests = (manifest,) if manifest is not None else [m for m in MANIFESTS if m.exists()]
    rows = [row for m in manifests for row in json.loads(m.read_text())['papers']]
    for row in rows:
        key = (row['subjectId'], row['year'], row['level'], row['lang'], row['fileid'])
        if key in reviewed:
            raise ValueError(f'Duplicate reviewed paper: {key}')
        relative = Path(str(row['year'])) / (row['fileid'] + '.json')
        raw = (root / 'scripts/paper-trail/answers' / relative).read_bytes()
        hosted = (root / 'public/paper-answers' / relative).read_bytes()
        data = json.loads(raw)
        if hashlib.sha256(raw).hexdigest() != row['mapSha256'] or raw != hosted:
            raise ValueError(f'Reviewed answer bytes changed: {key}')
        if (data.get('paperFileid') != row['fileid']
                or data.get('schemeFileid') != row['schemeFileid']
                or data.get('fallback') or data.get('paperOnly')
                or len(data.get('q', [])) != row['questionEntries']
                or not data.get('q')
                or any(q.get('mode') != 'crop' or not q.get('region') for q in data['q'])):
            raise ValueError(f'Reviewed answer identity or crop evidence changed: {key}')
        reviewed[key] = row
    return reviewed


def reviewed_answer(reviewed, subject, year, level, lang, item):
    row = reviewed.get((subject, year, level, lang, item['doc']['f']))
    if row is None:
        return None
    if item.get('scheme', {}).get('f') != row['schemeFileid']:
        raise ValueError(f'Reviewed scheme pairing changed: {subject}/{year}/{item["doc"]["f"]}')
    return row


def rebuild(text, reviewed):
    seen = set()
    changes = 0
    for subject in sorted({key[0] for key in reviewed}):
        marker = '\n  ' + json.dumps(subject) + ': [\n'
        if text.count(marker) != 1:
            raise ValueError(f'Index subject block missing or duplicated: {subject}')
        start = text.index(marker) + len(marker)
        end = text.index('\n  ],', start)
        lines = []
        for line in text[start:end].splitlines():
            raw = line.strip()
            comma = raw.endswith(',')
            entry = json.loads(raw[:-1] if comma else raw)
            changed = False
            for item in entry['papers']:
                cross = reviewed.get((subject, entry['year'], entry['level'], entry['lang'],
                                      item['doc']['f']), {}).get('crossLang')
                if cross and not item.get('scheme'):
                    # No scheme in the paper's language: pair the English one and say so
                    # on the entry (build-index.py CROSS_LANG_SCHEMES writes the same).
                    item['scheme'] = dict(cross['scheme'])
                    entry = {'year': entry['year'], 'level': entry['level'], 'lang': entry['lang'],
                             'note': cross['note'], **{k: v for k, v in entry.items()
                                                       if k not in ('year', 'level', 'lang', 'note')}}
                    changes += 1
                    changed = True
                row = reviewed_answer(reviewed, subject, entry['year'], entry['level'], entry['lang'], item)
                if row is not None:
                    key = (subject, entry['year'], entry['level'], entry['lang'], item['doc']['f'])
                    if key in seen:
                        raise ValueError(f'Duplicate indexed reviewed paper: {key}')
                    seen.add(key)
                    if item.get('answers') != 1:
                        item['answers'] = 1
                        changes += 1
                        changed = True
            lines.append('    ' + json.dumps(entry, ensure_ascii=False) + (',' if comma else '') if changed else line)
        text = text[:start] + '\n'.join(lines) + text[end:]
    if seen != set(reviewed):
        raise ValueError(f'Reviewed papers missing from index: {set(reviewed) - seen}')
    return text, changes


def index_rows(text):
    """(subject, year, level, lang, paper fileid) -> scheme fileid, for every indexed paper."""
    rows = {}
    subject = None
    for line in text.splitlines():
        head = re.match(r'^  "([a-z0-9-]+)": \[$', line)
        if head:
            subject = head.group(1)
            continue
        raw = line.strip().rstrip(',')
        if subject and raw.startswith('{"year"'):
            entry = json.loads(raw)
            for item in entry['papers']:
                rows[(subject, entry['year'], entry['level'], entry['lang'], item['doc']['f'])] = \
                    item.get('scheme', {}).get('f')
                if item.get('scheme'):
                    rows[('scheme', entry['year'], item['scheme']['f'])] = item['scheme']
    return rows


def pin(paths, manifest=JC_MANIFEST, root=ROOT):
    """Pin checked answer maps: copy each to public/paper-answers and record its
    exact identity (index row, scheme, bytes, chip count) in the JC manifest."""
    index = index_rows((root / 'paperTrailData.ts').read_text())
    data = json.loads(manifest.read_text()) if manifest.exists() else {
        'scope': 'Junior Cycle answer maps checked by eye against the rendered paper and scheme, '
                 'paper by paper (answers lane). Storage delivery: upload each map before release.',
        'papers': []}
    keep = {(r['year'], r['fileid']): r for r in data['papers']}
    for path in paths:
        path = Path(path).resolve()
        year, fileid = int(path.parent.name), path.name[:-5]
        raw = path.read_bytes()
        amap = json.loads(raw)
        hits = [k for k in index if k[0] != 'scheme' and k[1] == year and k[4] == fileid]
        if len(hits) != 1:
            raise ValueError(f'{year}/{fileid}: {len(hits)} index rows')
        subject, _, level, lang, _ = hits[0]
        cross = None
        if index[hits[0]] is None and fileid.endswith('IV.pdf') and amap['schemeFileid'] == fileid[:-6] + 'EV.pdf':
            cross = {'scheme': index[('scheme', year, amap['schemeFileid'])], 'note': CROSS_LANG_NOTE}
        elif index[hits[0]] != amap['schemeFileid']:
            raise ValueError(f'{year}/{fileid}: index scheme {index[hits[0]]} != map {amap["schemeFileid"]}')
        hosted = root / 'public/paper-answers' / str(year) / path.name
        hosted.parent.mkdir(parents=True, exist_ok=True)
        hosted.write_bytes(raw)
        keep[(year, fileid)] = {
            'subjectId': subject, 'year': year, 'level': level, 'lang': lang, 'fileid': fileid,
            'schemeFileid': amap['schemeFileid'], 'mapSha256': hashlib.sha256(raw).hexdigest(),
            'questionEntries': len(amap['q']), 'delivery': 'storage'}
        if cross:
            keep[(year, fileid)]['crossLang'] = cross
    data['papers'] = [keep[k] for k in sorted(keep, key=lambda k: (k[0], keep[k]['subjectId'], k[1]))]
    manifest.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
    return len(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--pin', nargs='+', metavar='ANSWER_MAP',
                      help='record checked maps in the JC manifest (then run --write)')
    args = parser.parse_args()
    if args.pin:
        print(f'Pinned {pin(args.pin)} answer maps in {JC_MANIFEST.name}')
        return
    path = ROOT / 'paperTrailData.ts'
    before = path.read_text()
    after, count = rebuild(before, load_reviewed())
    if args.check and before != after:
        raise SystemExit(f'STALE: {count} reviewed answer flags are missing')
    if args.write:
        path.write_text(after)
    print(f'Reviewed answer flags: {count} changes; exact source and index identities PASS')


if __name__ == '__main__':
    main()
