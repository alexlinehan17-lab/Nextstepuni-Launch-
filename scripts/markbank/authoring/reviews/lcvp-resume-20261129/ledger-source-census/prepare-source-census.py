#!/usr/bin/env python3
"""Review-only source census. Never reads authored cards, runtime decks or filings.

Consolidates the dated paper readings and their subsequent boundary corrections.
This is evidence for the coordinator, not a shared reconciler implementation.
"""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re

PLANS = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
REVIEW = PLANS / 'REVIEW'
ROOT = REVIEW / '2026-11-29-lcvp-source-counts'
APP = Path('/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119')
OUT = Path(__file__).resolve().parent
INPUTS = OUT / 'inputs'
INPUTS.mkdir(parents=True, exist_ok=True)
input_manifest = {}
source_manifest = {}
transforms = []

def sha(data):
    return hashlib.sha256(data).hexdigest()

def dump(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

def read(path):
    """Freeze original bytes and retain the original evidence location."""
    path = Path(path)
    raw = path.read_bytes()
    digest = sha(raw)
    name = digest[:16] + '-' + path.name
    (INPUTS / name).write_bytes(raw)
    input_manifest[str(path)] = {'copy': 'inputs/' + name, 'sha256': digest}
    return json.loads(raw), input_manifest[str(path)]

def ref(value):
    value = re.sub(r'[()\s]', '', value)
    return value[0].upper() + value[1:].lower()

def evidence(loc, pointer):
    return {**loc, 'pointer': pointer}

def row(reference, marks, paper, scheme, ev, scope=None):
    return {'readingRef': reference, 'marks': marks,
            'paperPhysicalPages': paper, 'schemePhysicalPages': scheme,
            'evidence': [ev], 'readingNote': scope}

def split_rows(group, allocations, ev, reason):
    before = [r['marks'] for r in group]
    assert sum(before) == sum(allocations), (before, allocations)
    original = group[0]
    base = ref(original['readingRef'].split('.')[0])
    result = []
    for i, marks in enumerate(allocations, 1):
        r = dict(original)
        r['readingRef'] = base + (f'.{i}' if len(allocations) > 1 else '')
        r['marks'] = marks
        r['paperPhysicalPages'] = sorted({p for g in group for p in g['paperPhysicalPages']})
        r['schemePhysicalPages'] = sorted({p for g in group for p in g['schemePhysicalPages']})
        r['evidence'] = [e for g in group for e in g['evidence']] + [ev]
        r['readingNote'] = reason
        result.append(r)
    transforms.append({'sourceRef': base, 'before': before, 'after': allocations,
                       'reason': reason, 'decisionEvidence': ev})
    return result

measurement, measurement_loc = read(ROOT / 'whole-subject-measurement/current-measurement.json')
all_sittings = []

for sitting in measurement['sittings']:
    year, session = sitting['year'], sitting['sitting']
    key = f'{year}-{session}'
    transform_start = len(transforms)
    reading_path = ROOT / sitting['evidence']
    if not reading_path.exists():
        reading_path = APP / sitting['evidence']
    reading, reading_loc = read(reading_path)
    source_reading = reading
    rows = []
    provenance = []

    if year in (2010, 2011, 2012) or session == 'deferred':
        suffix = str(year) + ('-deferred' if session == 'deferred' else '')
        first, first_loc = read(REVIEW / f'2026-11-19-lcvp-{suffix}-independent/first-reading-frozen.json')
        field = 'parts' if 'parts' in first else 'items'
        final_splits = {ref(x['reference']): (i, x) for i, x in enumerate(reading['separateMarkedAsks'])}
        for i, part in enumerate(first[field]):
            allocation = part.get('cardMarks', part.get('proposedCardMarks', part.get('provisionalCardMarks')))
            paper = part['paperPages']
            scheme = part['schemePhysicalPages']
            ev = evidence(first_loc, f'/{field}/{i}')
            whole = row(part['ref'], sum(allocation), paper, scheme, ev, part['readingNote'])
            canonical = ref(part['ref'])
            if canonical in final_splits:
                j, decision = final_splits[canonical]
                rows += split_rows([whole], decision['marks'], evidence(reading_loc, f'/separateMarkedAsks/{j}'), decision['reason'])
            else:
                rows.append(whole)
                if len(allocation) > 1:
                    assert year == 2011 and canonical in ('B1', 'C1b')
                    rows[-1]['evidence'].append(evidence(reading_loc, '/readingNotes/7'))
                    transforms.append({'sourceRef': canonical, 'before': allocation, 'after': [sum(allocation)],
                                       'reason': reading['readingNotes'][7], 'decisionEvidence': evidence(reading_loc, '/readingNotes/7')})
        provenance.append('Original first-reading paper groups, expanded only by the later dated paper-reading boundary record; draft card arrays are not read.')

    elif year == 2013:
        first, first_loc = read(REVIEW / '2026-11-19-lcvp-2013-source-reading/source-preflight.json')
        assert first['newCardsAuthored'] == 0
        for i, task in enumerate(first['tasks']):
            rows.append(row(task['ref'], task['marks'], task['paperPages'], task['schemePages'], evidence(first_loc, f'/tasks/{i}')))
        provenance.append('Completed visual source preflight records 41 tasks before any 2013 cards were authored; original 29 November full rereading verifies its count.')

    elif year == 2014:
        first, first_loc = read(REVIEW / '2026-11-19-lcvp-release-preflight/2014-census-and-coverage.json')
        corrections = {ref(k): v for k, v in reading['correctionReview']['splits'].items()}
        corrections['C4d'] = [x['marks'] for x in reading['requiredSplit']['after']]
        for i, part in enumerate(first['ledger']):
            r = row(part['paperLeaf'], part['printedMarks'], part['paperPages'], part['schemePages'], evidence(first_loc, f'/ledger/{i}'))
            r['printedAllocation'] = part['printedAllocation']
            canonical = ref(part['paperLeaf'])
            if canonical in corrections:
                pointer = '/requiredSplit' if canonical == 'C4d' else '/correctionReview'
                rows += split_rows([r], corrections[canonical], evidence(reading_loc, pointer), 'Source review confirms separate printed asks with these scheme allocations.')
            else:
                rows.append(r)
        provenance.append('Original paper/scheme census was an informed source-to-draft audit, not a blind reading. Only source fields are used; prepared-card identity, text and coverage fields are ignored. Later 45-ask correction is explicit.')

    else:
        if year in (2023, 2025):
            first, first_loc = read(ROOT / f'{year}-june-boundary-review/census-root-frozen.json')
            # The full original census supplies the original PDFs, not the two-page follow-up.
            source_reading = first
        else:
            first, first_loc = reading, reading_loc
        for i, part in enumerate(first['rows']):
            rows.append(row(part['ref'], part['marks'], part['paperPhysicalPages'], part['schemePhysicalPages'], evidence(first_loc, f'/rows/{i}'), part['scope']))
        provenance.append('Original frozen complete paper census; its reader/exposure statement is retained in the original input. Heading suggestions are not imported as final filings.')
        if year == 2023:
            for target, allocations in [('C4c', [2, 2, 2, 2]), ('C5d', [3, 6])]:
                indices = [i for i, r in enumerate(rows) if ref(r['readingRef']) == target]
                assert len(indices) == 1
                j = indices[0]
                ruling_index = next(i for i, r in enumerate(measurement['appliedRulings']) if r['case'].endswith('C4(c)' if target == 'C4c' else 'C5(d)'))
                decision = measurement['appliedRulings'][ruling_index]
                rows[j:j+1] = split_rows([rows[j]], allocations, evidence(measurement_loc, f'/appliedRulings/{ruling_index}'), decision['basis'])
        if year == 2025:
            indices = [i for i, r in enumerate(rows) if r['readingRef'].startswith('B1.')]
            assert len(indices) == 4 and indices == list(range(indices[0], indices[0]+4))
            ruling_index = next(i for i, r in enumerate(measurement['appliedRulings']) if r['case'] == '2025 June B1')
            decision = measurement['appliedRulings'][ruling_index]
            rows[indices[0]:indices[-1]+1] = split_rows([rows[i] for i in indices], [6], evidence(measurement_loc, f'/appliedRulings/{ruling_index}'), decision['basis'])

    sources = []
    for source in source_reading['sources']:
        path = Path(source['path'])
        if 'paper-trail-corpus/' not in str(path):
            continue
        relative = 'paper-trail-corpus/' + str(path).split('paper-trail-corpus/', 1)[1]
        physical = path if path.is_absolute() and path.exists() else APP / relative
        if not physical.exists():
            physical = Path('/Users/alexlinehan/Documents/Nextstepuni-Mathematics-Completion-20261007') / relative
        digest = sha(physical.read_bytes())
        assert digest == source['sha256'], (key, str(physical), digest)
        kind = relative.split('/')[1]
        role = source.get('role') or ('scheme' if kind == 'markingschemes' else 'paper')
        if '016EV' in relative:
            role = 'case-supplement'
        if kind == 'deferredexams':
            assert session == 'deferred'
        read_pages = source.get('pagesRead', source.get('physicalPagesReadForThisAudit'))
        if read_pages is None:
            read_pages = source_reading.get('paperPagesRead' if role == 'paper' else 'schemePagesRead')
        page_count = source.get('pages', source.get('pageCount'))
        if page_count is None and read_pages:
            page_count = max(read_pages)
        sources.append({'role': role, 'path': relative, 'sha256': digest,
                        'pageCountFromReadingRecord': page_count})
        source_manifest[relative] = {'sha256': digest, 'verifiedLocalPath': str(physical)}
    assert any(s['role'] == 'paper' for s in sources), (key, sources)
    # Some original records call the deferred scheme "scheme" in the role field;
    # preserve that supplied role rather than inferring it from archive directory.
    assert any(s['role'] == 'scheme' for s in sources), (key, sources)
    page_limits = {s['role']: s['pageCountFromReadingRecord'] for s in sources if s['role'] in ('paper', 'scheme')}
    assert all(isinstance(page_limits.get(role), int) for role in ('paper', 'scheme')), (key, page_limits)

    for i, r in enumerate(rows):
        r['sourceAskId'] = f'lcvp:{year}:cl:{session}:{ref(r["readingRef"])}'
        assert r['paperPhysicalPages'] and r['schemePhysicalPages'], (key, r)
        assert isinstance(r['marks'], int) and r['marks'] >= 0
        assert all(isinstance(p, int) and p > 0 for p in r['paperPhysicalPages'] + r['schemePhysicalPages'])
        assert max(r['paperPhysicalPages']) <= page_limits['paper'], (key, r)
        assert max(r['schemePhysicalPages']) <= page_limits['scheme'], (key, r)
        r['sourceIdentity'] = {'subject': 'lcvp', 'year': year, 'level': 'cl', 'language': 'ev', 'sitting': session}
    assert len({r['sourceAskId'] for r in rows}) == len(rows), key
    assert len(rows) == sitting['asks'], (key, len(rows), sitting['asks'])
    assert sum(r['marks'] for r in rows) == sitting['offeredMarks'], key
    for transform in transforms[transform_start:]:
        transform['sitting'] = key
    result = {'status': 'Review-only source census; no live-card or filing completion claim',
              'sitting': key, 'sources': sources, 'provenance': provenance,
              'count': len(rows), 'offeredMarks': sum(r['marks'] for r in rows),
              'rows': rows, 'boundaryChanges': transforms[transform_start:]}
    dump(OUT / 'sittings' / f'{key}.json', result)
    all_sittings.append({'sitting': key, 'asks': len(rows), 'offeredMarks': result['offeredMarks'],
                         'sections': dict(Counter(r['readingRef'][0] for r in rows)),
                         'file': f'sittings/{key}.json', 'sha256': sha((OUT / 'sittings' / f'{key}.json').read_bytes())})

assert sum(s['asks'] for s in all_sittings) == measurement['asksCountedFromPapers'] == 905
dump(OUT / 'original-evidence-manifest.json', input_manifest)
dump(OUT / 'original-pdf-hashes.json', source_manifest)
summary = {'status': 'Review-only paper-derived census for coordinator item 10',
           'asks': sum(s['asks'] for s in all_sittings), 'sittings': all_sittings,
           'juneAsks': sum(s['asks'] for s in all_sittings if s['sitting'].endswith('-main')),
           'deferredAsks': sum(s['asks'] for s in all_sittings if s['sitting'].endswith('-deferred')),
           'originalEvidenceFiles': len(input_manifest), 'originalPdfHashesVerified': len(source_manifest),
           'noAuthoredCardRuntimeOrFilingInputRead': True, 'applicationChanged': False,
           'limits': ['No new independent reader or source rereading is claimed.',
                      'Original exposure statements and superseded boundary readings remain in inputs.',
                      'Original PDF hashes are verified locally; no SEC request or recording download.',
                      'Exact source-ask-to-card bindings and negative coverage checks remain to be prepared.',
                      'This does not implement or replace the shared reconciler. Final headings remain separate.']}
dump(OUT / 'summary.json', summary)
print(json.dumps({k: v for k, v in summary.items() if k != 'sittings'}, ensure_ascii=False, indent=2))
