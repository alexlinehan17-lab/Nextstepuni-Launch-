"""Trace reviewed guidance segments, preserving explicit limitations and controls.

Uses reviewed segmentation rather than tolerating arbitrary word differences.
For excerpts continuing over a page, every character must match in page order;
only source headers/footers between physical pages can be skipped.
"""
from pathlib import Path
import datetime
import hashlib
import json
import re
import unicodedata
import fitz

P = Path(__file__).resolve().parent
R = P.parent
def read(p): return json.loads(p.read_text())
def norm(s):
    s = unicodedata.normalize('NFKC', s).replace('\u00ad', '')
    s = s.translate(str.maketrans({'’': "'", '‘': "'", '“': '"', '”': '"',
        '‐': '-', '‑': '-', '–': '-', '−': '-', '\uf0b7': '•'}))
    return re.sub(r'\s+', ' ', s).strip().casefold()

bindings = {b['cardId']: b for b in read(R / 'ask-coverage-review/bindings-with-term-order-fix.json')['bindings']}
manifest = read(R / 'ledger-source-census/original-pdf-hashes.json')
cases = read(P / 'guidance-fragment-segmentation.json')
documents = {}
pages = {}

def sources(case):
    binding = bindings[case['cardId']]
    rel = binding['scheme']['path']
    if rel not in documents:
        src = Path(manifest[rel]['verifiedLocalPath'])
        assert hashlib.sha256(src.read_bytes()).hexdigest() == binding['scheme']['sha256']
        documents[rel] = fitz.open(src)
    out = []
    for number in case['pages']:
        if (rel, number) not in pages:
            pg = documents[rel][number-1]
            raw = [pg.get_text(sort=s) for s in [False, True]]
            # Original rendered 2011 page 21 shows eleven empty square boxes.
            # Only that inspected page has this documented extraction substitution.
            if case['cardId'] == 'lcvp-2011-cl-c5c' and number == 21:
                raw = [s.replace('Ƒ', '□') for s in raw]
            pages[(rel, number)] = [norm(s) for s in raw]
        out.extend(dict(page=number, order=('native' if i == 0 else 'sorted'), text=s)
                   for i, s in enumerate(pages[(rel, number)]))
    return out

def locate(text, source_pages):
    needle = norm(text)
    variants = [(needle, 'whitespace/glyph normalization')]
    if needle.endswith('.'):
        variants.append((needle.rstrip('.'), 'additionally ignores only trailing full stops'))
    for n, mode in variants:
        for src in source_pages:
            if n and n in src['text']:
                return dict(located=True, mode=mode, segments=[dict(page=src['page'],
                    extractionOrder=src['order'], normalizedOffset=src['text'].find(n), text=n)])
    # Continue only on a strictly later physical page: no arbitrary same-page skips.
    remaining = needle
    last_page = -1
    segments = []
    while remaining:
        choices = []
        for src in source_pages:
            if src['page'] <= last_page: continue
            prefix = remaining[:min(24, len(remaining))]
            at = src['text'].find(prefix)
            while at >= 0:
                n = len(prefix)
                while n < len(remaining) and at+n < len(src['text']) and remaining[n] == src['text'][at+n]: n += 1
                if n < len(remaining):
                    # A physical-page break must occur between words.
                    while n > 0 and not remaining[n-1].isspace(): n -= 1
                if n >= 24 or n == len(remaining): choices.append((n, src, at))
                at = src['text'].find(prefix, at+1)
        if not choices: break
        n, src, at = max(choices, key=lambda x: x[0])
        segments.append(dict(page=src['page'], extractionOrder=src['order'],
                             normalizedOffset=at, text=remaining[:n].strip()))
        last_page = src['page']
        remaining = remaining[n:].lstrip()
    return dict(located=not remaining, mode='strict physical-page continuation',
                segments=segments, unlocatedRemainder=remaining)

results = []
for case in cases:
    srcs = sources(case)
    quote_candidates = case['quoteCandidates']
    if case['index'] == 61:
        form, grid = quote_candidates[0].split(' Layout ', 1)
        quote_candidates = [form, 'Layout ' + grid]
    checked = [dict(text=s, **locate(s, srcs)) for s in quote_candidates]
    results.append({**case, 'sourceSegments': checked,
        'allDeclaredQuoteSegmentsLocated': all(q['located'] for q in checked),
        'scheme': bindings[case['cardId']]['scheme'],
        'controlTextApproved': False, 'completenessOrMarkAllocationApproved': False})
for doc in documents.values(): doc.close()
unlocated = [dict(index=r['index'], cardId=r['cardId'], text=q['text'],
                  remainder=q.get('unlocatedRemainder', ''))
             for r in results for q in r['sourceSegments'] if not q['located']]
summary = dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    uniqueFragments=len(results), declaredSegments=sum(len(r['sourceSegments']) for r in results),
    segmentsLocated=sum(q['located'] for r in results for q in r['sourceSegments']),
    uniqueFragmentsWithAllDeclaredSegmentsLocated=sum(r['allDeclaredQuoteSegmentsLocated'] for r in results),
    fragmentsWithNoDeclaredSourceQuote=sum(not r['sourceSegments'] for r in results),
    unlocatedSegments=len(unlocated), applicationChanged=False,
    limits=['Quote location only; separated controls, scoring, completeness and linkage require their own checks.',
            'Trailing full-stop differences are explicitly flagged, not silently represented as exact typography.',
            'Table pairings and 2011 checkbox extraction are recorded in separate original-page visual evidence.',
            'This supplements the original screen; it does not erase its results or declare cards complete.'])
for name, data in [('guidance-source-segment-traces.json', results),
                   ('guidance-source-segment-summary.json', summary),
                   ('guidance-source-segments-unlocated.json', unlocated)]:
    (P / name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
print(json.dumps(summary))
