#!/usr/bin/env python3
"""Propose exact source/reference groups AFTER the independent census is frozen.

This is a review report, not a reconciler: ambiguous groups are never auto-bound.
It reads no application code and writes only this review folder.
"""
from pathlib import Path
from collections import defaultdict, Counter
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
CANDIDATE = HERE.parent / 'post-refresh-complete-input-index/candidate-905-review-only.json'
sha = lambda data: hashlib.sha256(data).hexdigest()
summary_bytes = (HERE / 'summary.json').read_bytes()
summary = json.loads(summary_bytes)
source_groups = defaultdict(list)

def compact(value):
    value = re.sub(r'[()\s]', '', value)
    return value[0].upper() + value[1:].lower()

def question_pages(card):
    # A card may open its case/advert first and carry the question separately.
    # Source-text can also show the chart and question together (2013 C3b).
    materials = [card.get('sourceMaterial', {})] + card.get('additionalSourceMaterials', [])
    return sorted({p for material in materials for p in material.get('pages', [])})

for sitting in summary['sittings']:
    raw = (HERE / sitting['file']).read_bytes()
    assert sha(raw) == sitting['sha256']
    for r in json.loads(raw)['rows']:
        base = compact(re.split(r'[.\-]', r['readingRef'])[0])
        ident = r['sourceIdentity']
        source_groups[(ident['year'], ident['sitting'], base)].append(r)

raw = CANDIDATE.read_bytes()
cards = json.loads(raw)
card_groups = defaultdict(list)
unparsed = []
identity_disagreements = []
for c in cards:
    m = re.match(r'^(\d{4}) CL Section ([ABC]) Q(\d+(?:\([a-z]+\))*)', c['questionRef'])
    ident = re.match(r'^lcvp-(\d{4})-cl-(deferred-)?', c['id'])
    if not m or not ident:
        unparsed.append({'id': c['id'], 'questionRef': c['questionRef']})
        continue
    year = int(m.group(1))
    session = 'deferred' if ident.group(2) else 'main'
    annotated_deferred = 'Deferred sitting' in c['questionRef']
    if year != c['year'] or year != int(ident.group(1)) or annotated_deferred != (session == 'deferred'):
        identity_disagreements.append({'id': c['id'], 'questionRef': c['questionRef']})
        continue
    card_groups[(year, session, compact(m.group(2) + m.group(3)))].append(c)

proposed = []
needs_review = []
for key in sorted(set(source_groups) | set(card_groups)):
    source = source_groups[key]
    candidates = card_groups[key]
    group = {'year': key[0], 'sitting': key[1], 'printedRef': key[2],
             'sourceAsks': [{'sourceAskId': x['sourceAskId'], 'marks': x['marks'],
                             'paperPages': x['paperPhysicalPages'], 'readingNote': x['readingNote']} for x in source],
             'candidates': [{'id': c['id'], 'conceptId': c['conceptId'], 'questionRef': c['questionRef'],
                             'marks': c['totalMarks'], 'paperPages': question_pages(c),
                             'questionText': c['questionText']} for c in candidates]}
    if len(source) == len(candidates) == 1:
        s, c = source[0], candidates[0]
        pages = question_pages(c)
        problems = []
        if s['marks'] != c['totalMarks']:
            problems.append('marks differ')
        if not set(s['paperPhysicalPages']).intersection(pages):
            problems.append('no common cited paper page')
        if problems:
            group['reason'] = problems
            needs_review.append(group)
        else:
            proposed.append({'sourceAskId': s['sourceAskId'], 'cardId': c['id'],
                             'conceptId': c['conceptId'], 'marks': s['marks'],
                             'matchedBy': 'Exact year, sitting and printed reference; one source ask and one draft card; equal marks and overlapping cited paper pages.'})
    else:
        group['reason'] = ['Multiple or missing source asks/cards: explicit per-ask review required; no generic prefix or ordinal binding.']
        needs_review.append(group)

output = {'status': 'Review-only binding proposals; NOT measured live coverage',
          'sourceCensusSha256': sha(summary_bytes), 'preparedCandidateSha256': sha(raw),
          'sourceAsks': summary['asks'], 'preparedCards': len(cards),
          'unambiguousProposals': len(proposed), 'groupsNeedingExplicitReview': len(needs_review),
          'sourceAsksInReviewGroups': sum(len(g['sourceAsks']) for g in needs_review),
          'cardsInReviewGroups': sum(len(g['candidates']) for g in needs_review),
          'unparsedCards': unparsed, 'identityDisagreements': identity_disagreements,
          'proposals': proposed, 'reviewGroups': needs_review,
          'limits': ['No binding has been written to canonical data or consumed by the reconciler.',
                     'No answer, heading, recording or live completion check is implied.',
                     'Multi-ask groups remain unbound even when their counts and total marks agree.',
                     'Source census was already frozen from source readings before any card input was read.']}
(HERE / 'binding-review.json').write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: v for k, v in output.items() if k not in ('proposals', 'reviewGroups')}, indent=2))
