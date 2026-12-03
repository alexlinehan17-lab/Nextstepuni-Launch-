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

tasks = [('t7ia','i','a',35,[12,12,11]),('t7ib','i','b',15,[8,7]),('t7ii','ii','',50,[13,13,12,12]),('t7iiia','iii','a',35,[9,9,9,8]),('t7iiib','iii','b',15,[8,7]),('t7iva','iv','a',25,[9,8,8]),('t7ivb','iv','b',25,[9,8,8])]
contexts = {'t7iiib': 'Context: The poem is Horace’s The Journey to Brundisium.', 't7iva': re.sub(r'^\(iv\)\s*', '', norm(R['ovid-stem']['text'])), 't7ivb': re.sub(r'^\(iv\)\s*', '', norm(R['ovid-stem']['text']))}
cards, contracts = [], []
for ident, roman, letter, total, allocations in tasks:
    raw = norm(R[ident + '-question']['text'])
    q = re.sub(r'^\(' + roman + r'\)\s*', '', raw)
    q = re.sub(r'\s*\(' + str(total) + r'\)\s*$', '', q)
    schemes = ['t7ivb-scheme-1','t7ivb-scheme-2'] if ident == 't7ivb' else [ident + '-scheme']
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
         'section': 'Topic 7(' + roman + ')', 'topicId': 'classical-studies-legacy-7',
         'conceptId': '2011-higher-augustan-' + ident,
         'questionRef': '2011 HL Topic 7(' + roman + ')' + (' Q(' + letter + ')' if letter else ''),
         'questionText': q, 'totalMarks': total, 'coversAsks': 1, 'tariffModel': {'kind': 'fixed'}, 'rows': rows}
    if ident in contexts:
        c['stem'] = contexts[ident]
    question_regions = ['ovid-stem',ident + '-question'] if ident in ['t7iva','t7ivb'] else [ident + '-question']
    c['sourceMaterial'] = material(question_regions)
    c['additionalSourceMaterials'] = [material(schemes + ['general-valid-points'], True)]
    cards.append(c)
    qualification = {'t7ia':'Three poems12/12/11; all eight prescribed poems and mood range retained, no named-poem prices or combinations.', 't7ib':'At least two poems for humour; all indicative examples retained.', 't7ii':'Four developed points13/13/12/12, at least three extracts and full four-extract list; no four mandatory named qualities.', 't7iiia':'Four points9/9/9/8, complete journey narrative and exact original wording.', 't7iiib':'Full personality guidance; named source poem supplied as neutral context.', 't7iva':'Full shared printed Ovid stem and own misery guidance; illustrative myth names not extra tasks.', 't7ivb':'Full shared stem and comparative guidance across scheme13/14; at least three other poems from full five-poem list, all moods and Unfair exception.'}[ident]
    contracts.append({'id': c['id'], 'totalMarks': total, 'questionRegions': question_regions,
                      'contextEvidenceRegions': ['t7iiia-question'] if ident == 't7iiib' else (['ovid-stem'] if ident in ['t7iva','t7ivb'] else []),
                      'schemeRegions': schemes + ['general-valid-points'], 'publishedAllocations': allocations,
                      'proposedAssessment': 'Complete own guidance before neutral controls with exact printed maxima. Intermediate integers are user assessment placements, not SEC bands or named-example prices. Shared2011 control acceptance and actual approved browser proof required. ' + qualification,
                      'wholeTaskAndCompleteGuidance': True, 'independentAcceptance': False})
assert len(cards) == 7 and sum(c['totalMarks'] for c in cards) == 200
findings = json.loads((r / 'source-findings.json').read_text())
template = json.loads((r.parent / 'classical-2011-higher-alexander-next-20261203/audit-25-source-checks.json').read_text())
assert len(findings) == len(template['categories']) == 25
for c in template['categories']:
    c['sourceDisposition'] = findings[c['id']]
    c['releaseAccepted'] = False
template['scope'] = 'Seven2011 Higher Augustan Writers source proposals. Five full pages and17 native crops actually inspected. Independent source, six unresolved poetry discovery filings, literal descriptor controls and all own runtime/UI/live gates remain required.'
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
          'controlGate': 'Literal Three poems/Four points/Four developed points and minimum text-count contracts require independent source and shared-owner acceptance. Six poetry discovery filings unresolved. No runtime import.'}

(r / 'review-packet.json').write_text(json.dumps(packet, indent=2) + '\n')
print(json.dumps(packet, indent=2))
