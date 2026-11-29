"""Locate explicit guidance fragments without claiming their controls are approved.

Read-only original-source inspection aid. Exact pipe/newline source fragments and
well-defined appended control notes are recorded separately. A matched fragment
does not establish completeness, mark allocation, answer linkage or card validity.
"""
from pathlib import Path
import collections
import datetime
import difflib
import hashlib
import json
import re
import unicodedata
import fitz

P = Path(__file__).resolve().parent
R = P.parent
def read(path): return json.loads(path.read_text())
def norm(text):
    text = unicodedata.normalize('NFKC', text).replace('\u00ad', '')
    text = text.translate(str.maketrans({'’': "'", '‘': "'", '“': '"', '”': '"',
        '‐': '-', '‑': '-', '–': '-', '−': '-', '\uf0b7': '•'}))
    return re.sub(r'\s+', ' ', text).strip().casefold()

# These delimiters identify authored control text, not dispensable source words.
# Everything separated out remains in the evidence and needs its own review.
tail_markers = [
    'The source also prints', 'These are the original historical examination',
    'These figures and age qualifications', 'The source gives no completed',
    'The scheme prints no completed', 'The source supplies a grid',
    'The scheme gives marks for the response', 'Each explanation must',
    'Each response must', 'Each profile is', 'Every method must',
    'Original NOTE:',
]
pending = [x for x in read(P / 'remaining-page-inspection-list.json')
           if x['kind'] == 'labelled-source-guidance']
manifest = read(R / 'ledger-source-census/original-pdf-hashes.json')
documents = {}
page_cache = {}
results = []
for atom in pending:
    rel = atom['scheme']['path']
    if rel not in documents:
        file = Path(manifest[rel]['verifiedLocalPath'])
        assert hashlib.sha256(file.read_bytes()).hexdigest() == atom['scheme']['sha256']
        documents[rel] = fitz.open(file)
    sources = []
    for number in atom['schemePhysicalPages']:
        key = (rel, number)
        if key not in page_cache:
            pg = documents[rel][number - 1]
            page_cache[key] = [norm(pg.get_text(sort=sort)) for sort in [False, True]]
        sources.extend((number, order, txt) for order, txt in enumerate(page_cache[key]))
    content = atom['text']
    cut = min([content.find(m) for m in tail_markers if m in content] or [len(content)])
    quoted_candidate, controls = content[:cut].strip(), content[cut:].strip()
    fragments = []
    for part in quoted_candidate.split(' | '):
        # Preserve full fragment; only an initial printed list index is separated.
        index = re.match(r'^(\d+\.\s+)', part)
        body = part[index.end():] if index else part
        needle = norm(body)
        matches = [dict(page=n, extractionOrder=('native' if o == 0 else 'sorted'),
                        normalizedOffset=t.find(needle))
                   for n, o, t in sources if needle and needle in t]
        item = dict(text=part, listIndex=index.group(0) if index else None, matches=matches)
        if not matches and needle:
            # Diagnostic only: best local substring, never a substitute source match.
            best = max(((difflib.SequenceMatcher(None, needle, t, autojunk=False)
                         .find_longest_match(0, len(needle), 0, len(t)), n, t)
                        for n, _, t in sources), key=lambda item: item[0].size)
            match, number, text = best
            item['diagnostic'] = dict(page=number, longestContiguousCharacters=match.size,
                unmatchedPrefix=needle[:match.a], unmatchedSuffix=needle[match.a+match.size:],
                sourceContext=text[max(0, match.b-90):match.b+match.size+90])
        fragments.append(item)
    results.append(dict(cardId=atom['cardId'], pointer=atom['pointer'], scheme=atom['scheme'],
        schemePhysicalPages=atom['schemePhysicalPages'], originalText=atom['text'],
        separatedControls=controls, fragments=fragments,
        quotationFragmentsAllLocated=bool(fragments) and all(f['matches'] for f in fragments),
        completeAtomApproved=False))
for doc in documents.values(): doc.close()
summary = dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(), atoms=len(results),
    fragments=sum(len(r['fragments']) for r in results),
    locatedFragments=sum(bool(f['matches']) for r in results for f in r['fragments']),
    allQuotationFragmentsLocatedAtoms=sum(r['quotationFragmentsAllLocated'] for r in results),
    separateControlTextAtoms=sum(bool(r['separatedControls']) for r in results),
    applicationChanged=False, completeAtomsApproved=0,
    limits=['A diagnostic longest substring is not evidence that the whole fragment matches.',
            'Separated controls remain unverified; they are not removed from any card.',
            'List indices are recorded but not checked by the fragment match.',
            'No completeness, scoring, linkage, heading or live-completion claim.'])
(P / 'guidance-fragment-inspection.json').write_text(json.dumps(results, ensure_ascii=False, indent=2)+'\n')
(P / 'guidance-fragment-summary.json').write_text(json.dumps(summary, indent=2)+'\n')
print(json.dumps(summary))
