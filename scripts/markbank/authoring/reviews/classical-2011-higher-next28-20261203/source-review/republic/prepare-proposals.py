from pathlib import Path
import json, re, hashlib, datetime

r = Path(__file__).parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
norm = lambda s: ' '.join(s.split())
regions = json.loads((r / 'regions.json').read_text())
R = {x['key']: x for x in regions}
assert len(R) == 17 and all(x['actuallyInspected'] for x in regions)
for x in regions:
    assert sha(Path(x['imagePath'])) == x['imageSha256'] and x['normalizedReconstructionTextExact']
general = norm(R['general-valid-points']['text'])
assert general == 'N.B Candidates may make valid points other than those listed in these notes'

def material(keys, scheme=False):
    rows = [R[k] for k in keys]
    d = {'kind': 'source-question', 'label': 'ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION',
         'title': 'The original marking guidance for this question' if scheme else 'The printed question and necessary context',
         'pages': list(dict.fromkeys(x['pdfPage'] for x in rows)),
         'regions': [{'p': x['pdfPage'], 'r': x['region']} for x in rows],
         'sourceFileid': 'LC008ALP000EV',
         'attribution': 'SEC Leaving Certificate Classical Studies 2011 Higher Level - Copyright State Examinations Commission.',
         'presentationNote': 'The original marking guidance and general instruction for this question.' if scheme else 'The original printed material required for this question.'}
    if scheme:
        d['documentKind'] = 'scheme'
    return d

tasks = [('t3ia', 'i', 'a', 30, [10, 10, 10]), ('t3ib', 'i', 'b', 20, [7, 7, 6]),
         ('t3ii', 'ii', '', 50, [15, 15, 10, 10]), ('t3iiia', 'iii', 'a', 15, [8, 7]),
         ('t3iiib', 'iii', 'b', 25, [9, 8, 8]), ('t3iiic', 'iii', 'c', 10, [5, 5]),
         ('t3iv', 'iv', '', 50, [13, 13, 12, 12])]
contexts = {'t3iiib': 'Context: The threat is piracy against Rome during the Late Republic.',
            't3iiic': 'Context: This episode is Pompey\u2019s elimination of the pirate threat to Rome.'}
cards, contracts = [], []
for ident, roman, letter, total, allocations in tasks:
    raw = norm(R[ident + '-question']['text'])
    q = re.sub(r'^\(' + roman + r'\)\s*', '', raw)
    q = re.sub(r'\s*\(' + str(total) + r'\)\s*$', '', q)
    schemes = [ident + '-scheme-1', ident + '-scheme-2'] if ident in ['t3ia', 't3iv'] else [ident + '-scheme']
    source = '\n'.join(R[k]['text'] for k in schemes)
    match = re.search(r'\b' + str(total) + r' marks\b', source)
    assert match
    source = source[match.start():].strip()
    guidance = '\n\n'.join(norm(p) for p in re.split(r'\n[ \t]*\n+', source) if p.strip())
    assert norm(guidance) == norm(source) and sum(allocations) == total
    rows = [{'id': 'response', 'kind': 'criterion', 'verbatim': guidance, 'marks': total,
             'permittedMarks': list(range(total + 1)), 'publishedAllocations': True,
             'parts': [{'id': 'allocation-' + str(i + 1), 'verbatim': str(m), 'marks': m,
                        'permittedMarks': list(range(m + 1))} for i, m in enumerate(allocations)],
             'contextNote': general}]
    c = {'id': 'clas-2011-hl-' + ident, 'subjectId': 'classical-studies', 'level': 'higher', 'year': 2011,
         'section': 'Topic 3(' + roman + ')', 'topicId': 'classical-studies-legacy-3',
         'conceptId': '2011-higher-republic-' + ident,
         'questionRef': '2011 HL Topic 3(' + roman + ')' + (' Q(' + letter + ')' if letter else ''),
         'questionText': q, 'totalMarks': total, 'coversAsks': 1, 'tariffModel': {'kind': 'fixed'}, 'rows': rows}
    if ident in contexts:
        c['stem'] = contexts[ident]
    c['sourceMaterial'] = material([ident + '-question'])
    c['additionalSourceMaterials'] = [material(schemes + ['general-valid-points'], True)]
    cards.append(c)
    qualification = {'t3ii': 'Both themes, unequal length allowed, at least four prescribed poems. The four allocation maxima are not fixed poem/theme prices.',
                     't3iiic': 'Two qualities assessed in one response; all possible qualities retained. Two5-mark allocation controls, not five priced compulsory facts.',
                     't3iv': 'Any three/four factors discussed with understanding; four published maxima are not a requirement for exactly four named factors.'}.get(ident, '')
    contracts.append({'id': c['id'], 'totalMarks': total, 'questionRegions': [ident + '-question'],
                      'contextEvidenceRegions': ['t3iiia-question'] if ident == 't3iiib' else ['t3iiia-question', 't3iiib-question'] if ident == 't3iiic' else [],
                      'schemeRegions': schemes + ['general-valid-points'], 'publishedAllocations': allocations,
                      'proposedAssessment': 'Complete own guidance before neutral controls with exact printed maxima. Intermediate integers are user assessment placements, not SEC bands or named-example prices. Shared2011 control acceptance and actual approved browser proof required. ' + qualification,
                      'wholeTaskAndCompleteGuidance': True, 'independentAcceptance': False})
assert len(cards) == 7 and sum(c['totalMarks'] for c in cards) == 200
findings = {
    'S1': 'Exact original2011 paper and scheme PDFs bound by full hashes. No recording/video. Own hosted routes remain a release gate.',
    'S2': 'Own paperPDF3 and schemePDF6/7/8, general notePDF3. Four full pages and17 native crops actually inspected. Catiline and fall-of-Republic guidance each crosses pages; all continuations retained. Endpoint reconstruction and horizontal text checks pass.',
    'S3': 'Seven complete printed tasks and marks readable in native crops. Phone/laptop light/dark readers still need actual approved-frame proof.',
    'S4': 'Pompey(b) receives labelled piracy threat context from(a); Pompey(c) receives labelled elimination-of-pirate-threat episode context from(a)/(b). Separate sibling commands and15/25marks are not imported. Other tasks are self-contained.',
    'S5': 'Seven separate published boundaries30/20/50/15/25/10/50. No combinations from overall paper choice, at leastfour poems or anythree/four factors. Two qualities stay one10mark task.',
    'S6': 'No gap fill. Original wording retained apart from separate task-number/end-mark labels.',
    'S7': 'No question grid/table. Complete poem and quality lists retained; lists are not independently priced rows.',
    'S8': 'Love AND loss are both required but unequal length permitted; at leastfour poems. Pompey two qualities may use any valid source-supported qualities. Fall of Republic permits three/four developed factors. No fixed mandatory example checklist.',
    'S9': 'Complete own guidance once, plus global valid-other-points instruction for every task. Cross-page continuations joined in source order; no sibling scoring pool.',
    'S10': 'No authoring-status text in student content. Original source grammar and cited page ranges retained. Neutral context is explicitly labelled.',
    'S11': 'Exact printed totals and maxima retained:30=10+10+10;20=7+7+6;50=15+15+10+10;15=8+7;25=9+8+8;10=5+5;50=13+13+12+12. Optional practice200 is distinct from whole-paper300.',
    'S12': 'No scheme drawings. Full original text and global note included in own guidance reader.',
    'S13': 'All tasks have published scoring splits and complete guidance; no unscored substitute or invented model answer.',
    'S14': 'Catullus preserves all named poems, both themes, four-poem minimum and complete illustrative themes. Catiline requires both authors for full marks; Republic decline requires discussion and insight, not bare facts.',
    'S15': 'Catiline PDF6to7 and Republic PDF7to8 continuations retained fully. No neighbouring Topic2/Topic4 guidance included. Precise own-task source association verified.',
    'S16': 'Native crops complete and readable; app scrolling, fit/zoom/pan and final-control visibility remain unproved until approved QA.',
    'MATHS': 'No maths/formula. Original print remains available.',
    'O1': 'Original smart apostrophes, italic poem titles and source punctuation visible in original images; no replacement-box glyphs observed.',
    'O2': 'No Accounting content. Original possessive apostrophes preserved.',
    'O3': 'Revealed answer and neutral allocation controls need full approved normal/Study four-mode browser evidence.',
    'O4': 'No app-added underlining. Approved shared frame required.',
    'T1': 'Scoring confined to own task, with no parent50 or practice200 score. Two qualities one10, Catullus one50, Republic discussion one50; no scored per-combination cards.',
    'T2': 'Discussion/evaluation and prescribed-text requirements remain in complete guidance. No invented opinion/reason tariff or automatic keyword award.',
    'T3': 'Only printed maxima proposed; no inferred per-theme, per-poem or named-fact prices. Anythree/four factors is preserved and does not become exactlyfour named facts.',
    'T4': 'Explicit pending/zero/partial/full placements, integer bounds, full aggregate and invalid-input rejection require accepted helper and runtime/browser checks. Untouched must not produce assessed zero.'
}
template = json.loads((r.parent / 'classical-2011-higher-alexander-next-20261203/audit-25-source-checks.json').read_text())
assert len(findings) == len(template['categories']) == 25
for c in template['categories']:
    c['sourceDisposition'] = findings[c['id']]
    c['releaseAccepted'] = False
template['scope'] = 'Seven2011 Higher Topic3 original-source proposals. Four complete pages and17 native crops inspected. Independent source reconciliation and Catullus discovery-taxonomy decision remain required; no runtime/UI/live acceptance.'
for name, value in [('cards-source-proposal.json', cards), ('assessment-contracts.json', contracts), ('audit-25-source-checks.json', template)]:
    p = r / name
    assert not p.exists()
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
packet = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': 'SOURCE_PROPOSAL_ONLY_INDEPENDENT_RECONCILIATION_REQUIRED',
          'tasks': 7, 'optionalPracticeMarks': 200, 'originalWholePaperMarks': 300,
          'proposalSha256': sha(r / 'cards-source-proposal.json'), 'sourceRegionsSha256': sha(r / 'regions.json'),
          'authorBoundaryFreezeSha256': sha(r / 'author-boundaries-frozen.json'),
          'authorFilingFreezeSha256': sha(r / 'author-filings-frozen.json'),
          'allocationContractsSha256': sha(r / 'assessment-contracts.json'),
          'all25SourceCategoriesReviewed': True, 'runtimeImported': False,
          'filingGate': 'All canonical legacy3; six proposed PowerIdentity, Catullus discovery unresolved. Metadata diagnostic accidental heading exposure disclosed in filing freeze; independent original-first peer reconciliation required.'}
(r / 'review-packet.json').write_text(json.dumps(packet, indent=2) + '\n')
print(json.dumps(packet, indent=2))
