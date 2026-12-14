import sys, json, re, fitz
sys.path.insert(0, '.')
import english_printed as ep
R = '/Users/alexlinehan/nsu-design-work/shared-fixes/'
inv = {p['id']: p for p in json.load(open(R + 'scripts/markbank/authored/english-paper-inventory.json'))['papers']}
pid = sys.argv[1]; pages = [int(x) for x in sys.argv[2].split(',')]
pat = sys.argv[3] if len(sys.argv) > 3 else None
for pg, t, b in ep.page_lines(fitz.open(R + inv[pid]['questionPaper']['path'])):
    if pg in pages and (pat is None or re.search(pat, t)): print(pg, 'B' if b else ' ', t[:150])
