#!/usr/bin/env python3
"""Take the removed subjects out of the committed paperTrailData.ts exactly as build-index.py would no
longer emit them: the subject row, the index block, and any gap rows. Everything else stays byte for byte.
usage: remove_subjects_from_index.py <paperTrailData.ts> id [id ...]"""
import json, re, sys
path, ids = sys.argv[1], set(sys.argv[2:])
lines = open(path, encoding='utf-8').read().split('\n')
out, i, removed = [], 0, {'subject': [], 'block': [], 'gap': []}
section = None
while i < len(lines):
    line = lines[i]
    if line.startswith('export const PAPER_TRAIL_SUBJECTS'): section = 'subjects'
    elif line.startswith('export const PAPER_TRAIL_INDEX'): section = 'index'
    elif line.startswith('export const PAPER_TRAIL_GAPS'): section = 'gaps'
    if section == 'subjects' and line.startswith('  {"id": '):
        row = json.loads(line.rstrip(',').strip())
        if row['id'] in ids:
            removed['subject'].append(row['id']); i += 1; continue
    if section == 'index':
        m = re.match(r'^  "([a-z0-9-]+)": \[$', line)
        if m and m.group(1) in ids:
            j = i + 1
            while lines[j] != '  ],':
                assert lines[j].startswith('    {'), lines[j][:80]
                j += 1
            removed['block'].append((m.group(1), j - i - 1)); i = j + 1; continue
    if section == 'gaps' and line.startswith('  {"subjectId": '):
        row = json.loads(line.rstrip(',').strip())
        if row['subjectId'] in ids:
            removed['gap'].append((row['subjectId'], row['year'])); i += 1; continue
    out.append(line); i += 1
assert set(removed['subject']) == ids and {b for b, _ in removed['block']} == ids, removed
open(path, 'w', encoding='utf-8').write('\n'.join(out))
print(removed)
