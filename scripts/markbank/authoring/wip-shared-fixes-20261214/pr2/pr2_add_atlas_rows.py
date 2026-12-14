#!/usr/bin/env python3
"""PR 2: add the printed questions that carry cards but have no Topic Atlas row.
Edits the WAVE files (the generator's source), then build-tags.mjs is re-run. Usage: python3 pr2_add_atlas_rows.py <tree>"""
import json, sys
tree = sys.argv[1]
T = f'{tree}/scripts/paper-trail/topic-tags/tags/'

def load(fn): return json.load(open(T + fn, encoding='utf-8'))
def find(arr, year, level, fileid): return [p for p in arr if (p['year'], p['level'], p['fileid']) == (year, level, fileid)]

# Latin 2023 Ordinary: the paper is not in the Atlas. Printed Q1 (A translate into Latin OR B comprehension),
# Q3 (A Cicero OR B Virgil, each translate + questions), Q5 (history and art). (Q2, Q4: see the pull request.)
latin = load('latin.json'); fmt_latin = open(T + 'latin.json', encoding='utf-8').read()
assert not find(latin, 2023, 'ordinary', 'LC006GLP000EV.pdf')
model = find(latin, 2022, 'ordinary', 'LC006GLP000EV.pdf')[0]
row = {'subjectId': 'latin', 'level': 'ordinary', 'lang': 'ev', 'year': 2023, 'fileid': 'LC006GLP000EV.pdf', 'paperKey': 'single', 'q': [
    {'n': '1', 'primary': 'latin-3-0', 'secondary': 'latin-3-1'},
    {'n': '3', 'primary': 'latin-3-3', 'secondary': 'latin-3-4'},
    {'n': '5', 'primary': 'latin-3-6'},
]}
assert list(row) == list(model), (list(row), list(model))
latin.insert(latin.index(model), row)

# Ancient Greek 2022 Ordinary: the paper is not in the Atlas. Printed Q1 (unseen translation), Q2 (prescribed
# text: translate + questions), Q3 (history and civilisation): the same filing as every other Ordinary paper.
greek = load('ancient-greek.json')
assert not find(greek, 2022, 'ordinary', 'LC007GLP000EV.pdf')
gmodel = find(greek, 2023, 'ordinary', 'LC007GLP000EV.pdf')[0]
grow = {'subjectId': 'ancient-greek', 'level': 'ordinary', 'lang': 'ev', 'year': 2022, 'fileid': 'LC007GLP000EV.pdf', 'paperKey': 'single', 'q': [
    {'n': '1', 'primary': 'ancient-greek-4-2'},
    {'n': '2', 'primary': 'ancient-greek-4-3'},
    {'n': '3', 'primary': 'ancient-greek-4-5'},
]}
assert list(grow) == list(gmodel)
assert [(q['n'], q['primary']) for q in gmodel['q']] == [(q['n'], q['primary']) for q in grow['q']]
greek.insert(greek.index(gmodel) + 1, grow)

# Ancient Greek 2022 Higher and 2023 Higher: the Atlas lists the paper with one question each (2022 Q3, 2023 Q4).
audit = load('ancient-greek-audit-20261202.json')
p22 = find(audit, 2022, 'higher', 'LC007ALP000EV.pdf')[0]; p23 = find(audit, 2023, 'higher', 'LC007ALP000EV.pdf')[0]
assert [q['n'] for q in p22['q']] == ['3'] and [q['n'] for q in p23['q']] == ['4']
p22['q'] = [{'n': '1', 'primary': 'ancient-greek-4-0', 'secondary': 'ancient-greek-4-1'}, *p22['q'], {'n': '4', 'primary': 'ancient-greek-4-5'}]
p23['q'] = [{'n': '1', 'primary': 'ancient-greek-4-0', 'secondary': 'ancient-greek-4-1'}, {'n': '3', 'primary': 'ancient-greek-4-3', 'secondary': 'ancient-greek-4-4'}, *p23['q']]

def dump_like(fn, value):
    """Write in the file's own style: each file must round-trip byte for byte before it is rewritten."""
    old = open(T + fn, encoding='utf-8').read()
    for indent, nl in ((1, ''), (2, '\n'), (1, '\n'), (2, '')):
        if json.dumps(json.loads(old), ensure_ascii=False, indent=indent) + nl == old:
            open(T + fn, 'w', encoding='utf-8').write(json.dumps(value, ensure_ascii=False, indent=indent) + nl)
            return
    raise SystemExit(f'{fn}: unknown layout, look before writing')

for fn in ('latin.json', 'ancient-greek.json', 'ancient-greek-audit-20261202.json'):
    print(fn, repr(open(T + fn, encoding='utf-8').read()[:60]))
if '--write' in sys.argv:
    dump_like('latin.json', latin); dump_like('ancient-greek.json', greek); dump_like('ancient-greek-audit-20261202.json', audit)
    print('written')
