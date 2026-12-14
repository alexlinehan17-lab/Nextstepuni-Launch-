import sys, json, re, fitz
R = '/Users/alexlinehan/nsu-design-work/shared-fixes/'
inv = {p['id']: p for p in json.load(open(R + 'scripts/markbank/authored/english-paper-inventory.json'))['papers']}
pid = sys.argv[1]; pages = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
pat = sys.argv[3] if len(sys.argv) > 3 else None
d = fitz.open(R + inv[pid]['questionPaper']['path'])
for i, pg in enumerate(d):
    if pages and i + 1 not in pages: continue
    for l in pg.get_text().replace('\xa0', ' ').split('\n'):
        s = l.strip()
        if not s: continue
        if pat is None or re.search(pat, s): print(f'p{i+1}: {s[:140]}')
