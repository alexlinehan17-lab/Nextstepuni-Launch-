from pathlib import Path
import json, re, hashlib, datetime

r = Path(__file__).parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
norm = lambda s: ' '.join(s.split())
regions = json.loads((r / 'regions.json').read_text())
R = {x['key']: x for x in regions}
assert len(R) == 13 and all(x['actuallyInspected'] for x in regions)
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

tasks = [('t6ia', 'i', 'a', 30, [10, 10, 10]), ('t6ib', 'i', 'b', 20, [10, 10]), ('t6iia', 'ii', 'a', 25, [9, 8, 8]), ('t6iib', 'ii', 'b', 25, [9, 8, 8]), ('t6iii', 'iii', '', 50, [12, 12, 12, 14]), ('t6iv', 'iv', '', 50, [13, 13, 12, 12])]
contexts = {'t6ib': 'Context: Homer\u2019s Odyssey.'}
cards, contracts = [], []
for ident, roman, letter, total, allocations in tasks:
    raw = norm(R[ident + '-question']['text'])
    q = re.sub(r'^\(' + roman + r'\)\s*', '', raw)
    q = re.sub(r'\s*\(' + str(total) + r'\)\s*$', '', q)
    schemes = [ident + '-scheme']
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
         'section': 'Topic 6(' + roman + ')', 'topicId': 'classical-studies-legacy-6',
         'conceptId': '2011-higher-epic-' + ident,
         'questionRef': '2011 HL Topic 6(' + roman + ')' + (' Q(' + letter + ')' if letter else ''),
         'questionText': q, 'totalMarks': total, 'coversAsks': 1, 'tariffModel': {'kind': 'fixed'}, 'rows': rows}
    if ident in contexts:
        c['stem'] = contexts[ident]
    c['sourceMaterial'] = material([ident + '-question'])
    c['additionalSourceMaterials'] = [material(schemes + ['general-valid-points'], True)]
    cards.append(c)
    qualification = {'t6ia': 'Three of full four indicative event groups, one30mark account and three10mark allocations; no combination cards.', 't6ib': 'Opinion required for full marks; preserve full contrast and optional Calypso example.', 't6iia': 'Books2to6 in question, mainly2/3/6 in scheme; preserve all role/destiny guidance.', 't6iib': 'Three developed points9/8/8; full fatherhood discussion and all possible named examples retained.', 't6iii': 'PROVISIONAL ONLY: literal12/12/12/14 (4+3/4+3) and accumulation-of-minor-points instruction remain exact. Four top-level controls alone are NOT accepted until independent interpretation and shared-owner assessment reconciliation; no runtime import.', 't6iv': 'Four features13/13/12/12, examples from BOTH epics. Full indicative feature pool; no fixed named-feature checklist.'}.get(ident)
    contracts.append({'id': c['id'], 'totalMarks': total, 'questionRegions': [ident + '-question'],
                      'contextEvidenceRegions': ['t6ia-question'] if ident == 't6ib' else [],
                      'schemeRegions': schemes + ['general-valid-points'], 'publishedAllocations': allocations,
                      'proposedAssessment': 'Complete own guidance before neutral controls with exact printed maxima. Intermediate integers are user assessment placements, not SEC bands or named-example prices. Shared2011 control acceptance and actual approved browser proof required. ' + qualification,
                      'wholeTaskAndCompleteGuidance': True, 'independentAcceptance': False})
for contract in contracts:
    if contract['id'] == 'clas-2011-hl-t6iii':
        contract['unresolvedSuballocationNotation'] = '(4+3/4+3)'
        contract['runtimeImportGate'] = 'INDEPENDENT_SOURCE_AND_SHARED_CONTROL_RECONCILIATION_REQUIRED'
assert len(cards) == 6 and sum(c['totalMarks'] for c in cards) == 200
findings = json.loads((r / 'source-findings.json').read_text())
template = json.loads((r.parent / 'classical-2011-higher-alexander-next-20261203/audit-25-source-checks.json').read_text())
assert len(findings) == len(template['categories']) == 25
for c in template['categories']:
    c['sourceDisposition'] = findings[c['id']]
    c['releaseAccepted'] = False
template['scope'] = 'Six2011 Higher Ancient Epic source proposals. Four full pages and13 native crops actual/inherited-byte-exact inspected. Independent source reconciliation and explicit voyage suballocation decision required before runtime; all UI/live gates open.'
for name, value in [('cards-source-proposal.json', cards), ('assessment-contracts.json', contracts), ('audit-25-source-checks.json', template)]:
    p = r / name
    assert not p.exists()
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
packet = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': 'SOURCE_PROPOSAL_ONLY_INDEPENDENT_RECONCILIATION_REQUIRED',
          'tasks': 6, 'optionalPracticeMarks': 200, 'originalWholePaperMarks': 300,
          'proposalSha256': sha(r / 'cards-source-proposal.json'), 'sourceRegionsSha256': sha(r / 'regions.json'),
          'authorBoundaryFreezeSha256': sha(r / 'author-boundaries-frozen.json'),
          'authorFilingFreezeSha256': sha(r / 'author-filings-frozen.json'),
          'allocationContractsSha256': sha(r / 'assessment-contracts.json'),
          'all25SourceCategoriesReviewed': True, 'runtimeImported': False,
          'controlGate': 'Literal descriptor/punctuation and voyage(4+3/4+3)/minor-point-credit contracts require independent source and shared-owner acceptance. No runtime import.'}

(r / 'review-packet.json').write_text(json.dumps(packet, indent=2) + '\n')
print(json.dumps(packet, indent=2))
