#!/usr/bin/env python3
"""Review data only: combine explicit mappings and check original-paper wording."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, re, unicodedata
import fitz

OUT = Path(__file__).resolve().parent
CENSUS = OUT.parent / 'ledger-source-census'
sha = lambda b: hashlib.sha256(b).hexdigest()
def load(path):
    return json.loads(path.read_text())
def dump(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
def normalize(text):
    text = unicodedata.normalize('NFKC', text).replace('\u00ad', '')
    text = text.translate(str.maketrans({'’': "'", '‘': "'", '“': '"', '”': '"', '‐': '-', '‑': '-', '–': '-', '−': '-', '\uf0b7': '•'}))
    return re.sub(r'\s+', ' ', text).strip()
def compact(ref):
    ref = re.sub(r'[()\s]', '', ref)
    return ref[0].upper() + ref[1:].lower()

summary = load(CENSUS / 'summary.json')
previous = load(CENSUS / 'binding-review.json')
assert previous['sourceCensusSha256'] == sha((CENSUS / 'summary.json').read_bytes())
candidate_path = OUT / 'candidate-905-source-prompts.json'
cards = {c['id']: c for c in load(candidate_path)}
assert len(cards) == 905
source_rows = {}
sittings = {}
for item in summary['sittings']:
    raw = (CENSUS / item['file']).read_bytes()
    assert sha(raw) == item['sha256']
    sitting = json.loads(raw)
    sittings[item['sitting']] = sitting
    for row in sitting['rows']:
        assert row['sourceAskId'] not in source_rows
        source_rows[row['sourceAskId']] = row

choices_path = OUT / 'explicit-multi-ask-choices.json'
choices = load(choices_path)
assert set(choices) == {f"{g['year']}-{g['sitting']} {g['printedRef']}" for g in previous['reviewGroups']}
bindings = []
for simple in previous['proposals']:
    bindings.append({'sourceAskId': simple['sourceAskId'], 'cardId': simple['cardId'],
                     'method': 'One source ask and one card at the exact year/sitting/reference; equal marks and source page overlap.'})
for group in previous['reviewGroups']:
    key = f"{group['year']}-{group['sitting']} {group['printedRef']}"
    source_ids = {s['sourceAskId'] for s in group['sourceAsks']}
    candidate_ids = {c['id'] for c in group['candidates']}
    source_prefix = f"lcvp:{group['year']}:cl:{group['sitting']}:"
    card_prefix = f"lcvp-{group['year']}-cl-" + ('deferred-' if group['sitting'] == 'deferred' else '')
    selected = []
    for source_ref, card_suffix, focus in choices[key]:
        selected.append({'sourceAskId': source_prefix + source_ref, 'cardId': card_prefix + card_suffix,
                         'method': 'Explicit Codex review of the dated source census, boundary record, printed ask and card scope; not an ordinal inference.',
                         'reviewFocus': focus, 'choiceEvidence': {'file': choices_path.name, 'group': key, 'sourceRef': source_ref, 'cardSuffix': card_suffix}})
    assert {b['sourceAskId'] for b in selected} == source_ids, key
    assert {b['cardId'] for b in selected} == candidate_ids, key
    assert len(selected) == len(source_ids) == len(candidate_ids), key
    bindings.extend(selected)

assert len(bindings) == len(source_rows) == len(cards) == 905
assert len({b['sourceAskId'] for b in bindings}) == len({b['cardId'] for b in bindings}) == 905
pdf_manifest = load(CENSUS / 'original-pdf-hashes.json')
text_cache = {}
question_checks = []
segment_evidence = load(OUT / 'question-segment-evidence.json')
for b in bindings:
    source = source_rows[b['sourceAskId']]
    card = cards[b['cardId']]
    ident = source['sourceIdentity']
    session = 'deferred' if '-deferred-' in card['id'] else 'main'
    assert ident['year'] == card['year'] and ident['sitting'] == session
    assert ('Deferred sitting' in card['questionRef']) == (session == 'deferred')
    match = re.match(r'^(\d{4}) CL Section ([ABC]) Q(\d+(?:\([a-z]+\))*)', card['questionRef'])
    assert match and int(match[1]) == ident['year']
    source_base = compact(re.split(r'[.\-]', source['readingRef'])[0])
    assert compact(match[2] + match[3]) == source_base
    assert card['totalMarks'] == source['marks']
    material = [card.get('sourceMaterial', {})] + card.get('additionalSourceMaterials', [])
    cited = {p for m in material for p in m.get('pages', [])}
    assert cited.intersection(source['paperPhysicalPages']), b
    key = f"{ident['year']}-{ident['sitting']}"
    paper = next(s for s in sittings[key]['sources'] if s['role'] == 'paper')
    scheme = next(s for s in sittings[key]['sources'] if s['role'] == 'scheme')
    b.update({'conceptId': card['conceptId'], 'sourceIdentity': ident, 'marks': source['marks'],
              'questionRef': card['questionRef'], 'questionText': card['questionText'],
              'questionTextSha256': sha(card['questionText'].encode()),
              'paper': paper, 'scheme': scheme,
              'paperPhysicalPages': source['paperPhysicalPages'], 'schemePhysicalPages': source['schemePhysicalPages'],
              'originalReadingEvidence': source['evidence'], 'originalReadingNote': source['readingNote']})
    pages = source['paperPhysicalPages']
    for page in pages:
        if (key, page) not in text_cache:
            path = Path(pdf_manifest[paper['path']]['verifiedLocalPath'])
            assert sha(path.read_bytes()) == paper['sha256']
            with fitz.open(path) as pdf:
                text_cache[(key, page)] = {str(order): pdf[page - 1].get_text(sort=order) for order in (False, True)}
    texts = {str(order): '\n'.join(text_cache[(key, p)][str(order)] for p in pages) for order in (False, True)}
    found = next((order for order, text in texts.items() if normalize(card['questionText']) in normalize(text)), None)
    check = {'sourceAskId': b['sourceAskId'], 'cardId': card['id'], 'paperSha256': paper['sha256'],
             'physicalPages': pages, 'questionTextSha256': b['questionTextSha256']}
    if found is not None:
        check.update({'status': 'literal-match', 'pdfTextSort': found})
    elif card['id'] in segment_evidence:
        documented = segment_evidence[card['id']]
        assert normalize(card['questionText']) == normalize(' '.join(documented['segments']))
        assert all(any(normalize(segment) in normalize(text) for text in texts.values()) for segment in documented['segments'])
        check.update({'status': 'two-literal-printed-segments', **documented})
    else:
        check.update({'status': 'needs-source-inspection', 'questionText': card['questionText'], 'sitting': key})
    question_checks.append(check)

binding_document = {'reviewedAt': datetime.now(timezone.utc).isoformat(),
                    'status': 'Complete review-only source-to-draft binding proposal; coordinator implementation pending',
                    'sourceCensusSha256': sha((CENSUS / 'summary.json').read_bytes()),
                    'candidateSha256': sha(candidate_path.read_bytes()), 'explicitChoicesSha256': sha(choices_path.read_bytes()),
                    'sourceAsks': 905, 'preparedCards': 905, 'sittings': 19, 'simpleMappings': 722, 'explicitMultiAskMappings': 183,
                    'distinctSourceIds': 905, 'distinctCardIds': 905, 'allIdentityMarksAndPageChecksPassed': True,
                    'applicationChanged': False, 'canonicalBindingsWritten': False, 'bindings': bindings,
                    'limits': ['No live coverage, accepted filing, answer completeness, recording playback or deployed result is claimed.',
                               'Explicit mappings are Codex subject-source review, not a new independent or third-reader filing decision.',
                               'The coordinator owns the shared reconciler and its deletion/cross-sitting negative checks.']}
dump('source-card-bindings-proposed.json', binding_document)
unmatched = [x for x in question_checks if x['status'] == 'needs-source-inspection']
question_document = {'checkedAt': datetime.now(timezone.utc).isoformat(), 'candidateSha256': sha(candidate_path.read_bytes()),
                     'checked': len(question_checks), 'literalMatches': sum(x['status'] == 'literal-match' for x in question_checks),
                     'documentedTwoSegmentMatches': sum(x['status'] == 'two-literal-printed-segments' for x in question_checks),
                     'requiresInspection': len(unmatched),
                     'normalization': 'NFKC, soft-hyphen removal, common quote/hyphen glyphs, the verified PDF bullet glyph U+F0B7 to U+2022, and whitespace only. Native PDF orders checked separately. No synonym or approximate matching.',
                     'checks': question_checks,
                     'limits': ['A mismatch is a flag for inspecting the original page, not an automatic card fault.',
                                'A literal question match is not an answer, mark, filing, builder or live-completion check.']}
dump('question-source-check.json', question_document)
dump('question-source-inspection-needed.json', unmatched)
print(json.dumps({'bindings': len(bindings), 'explicitMultiAskMappings': 183, 'questionLiteralMatches': question_document['literalMatches'],
                  'documentedTwoSegmentMatches': question_document['documentedTwoSegmentMatches'], 'requiresInspection': len(unmatched)}, indent=2))
