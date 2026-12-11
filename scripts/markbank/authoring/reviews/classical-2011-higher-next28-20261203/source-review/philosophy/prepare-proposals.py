from pathlib import Path
import json, re, hashlib, datetime

r = Path(__file__).parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
norm = lambda s: ' '.join(s.split())
regions = json.loads((r / 'regions.json').read_text())
R = {x['key']: x for x in regions}
assert len(R) == 20 and all(x['actuallyInspected'] for x in regions)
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

tasks = [('t9ia','i','a',25,[9,8,8]),('t9ib','i','b',10,[5,5]),('t9ic','i','c',15,[]),('t9ii','ii','',50,[17,17,16]),('t9iiia','iii','a',15,[5,5,5]),('t9iiib','iii','b',20,[7,7,6]),('t9iiic','iii','c',15,[8,7]),('t9iva','iv','a',35,[12,12,11]),('t9ivb','iv','b',15,[])]
B={t['proposedId'].removeprefix('clas-2011-hl-'):t for t in json.loads((r/'author-boundaries-frozen.json').read_text())['tasks']}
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
    assert norm(guidance) == norm(source)
    if ident in ['t9ic','t9ivb']:
        rows = [{'id': 'guidance', 'kind': 'point', 'verbatim': guidance, 'marks': None},
                {'id': 'other-valid-points', 'kind': 'point', 'verbatim': general, 'marks': None}]
    else:
        assert sum(allocations) == total
        rows = [{'id': 'response', 'kind': 'criterion', 'verbatim': guidance, 'marks': total,
                 'permittedMarks': list(range(total + 1)), 'publishedAllocations': True,
                 'parts': [{'id': 'allocation-' + str(i + 1), 'verbatim': str(m), 'marks': m,
                            'permittedMarks': list(range(m + 1))} for i, m in enumerate(allocations)],
                 'contextNote': general}]
    c = {'id': 'clas-2011-hl-' + ident, 'subjectId': 'classical-studies', 'level': 'higher', 'year': 2011,
         'section': 'Topic 9(' + roman + ')', 'topicId': 'classical-studies-legacy-9',
         'conceptId': '2011-higher-philosophy-' + ident,
         'questionRef': '2011 HL Topic 9(' + roman + ')' + (' Q(' + letter + ')' if letter else ''),
         'questionText': q, 'totalMarks': total, 'coversAsks': 1,
         'tariffModel': {'kind': 'questionTotal' if ident in ['t9ic','t9ivb'] else 'fixed'}, 'rows': rows}
    qregions=[ident+'-question'];contextEvidence=[]
    if roman=='iii':
        c['stem']=re.sub(r'^\(iii\)\s*','',norm(R['education-stem']['text']));qregions.insert(0,'education-stem');contextEvidence=['education-stem']
    elif ident in ['t9ib','t9ic','t9ivb']:
        c['stem']=B[ident]['necessaryContext'];contextEvidence=['t9iva-question'] if ident=='t9ivb' else ['t9ia-question']
    if ident in ['t9ic','t9ivb']:c['answerPresentation']='reference'
    c['sourceMaterial']=material(qregions)
    c['additionalSourceMaterials'] = [material(schemes + ['general-valid-points'], True)]
    cards.append(c)
    assessment=B[ident]['assessmentBoundaryReason']+' Whole unpriced reference for the two no-split15mark tasks; exact neutral published allocations for the other seven. All original guidance/qualifications retained. Shared acceptance and own runtime/approved UI proof remain required.'
    contracts.append({'id': c['id'], 'totalMarks': total, 'questionRegions': qregions,
                      'contextEvidenceRegions': contextEvidence,
                      'schemeRegions': schemes + ['general-valid-points'], 'publishedAllocations': allocations,
                      'proposedAssessment': assessment, 'wholeTaskAndCompleteGuidance': True, 'independentAcceptance': False})
assert len(cards) == 9 and sum(c['totalMarks'] for c in cards) == 200
findings = json.loads((r/'source-findings.json').read_text())
template = json.loads((r.parent / 'classical-2011-higher-republic-next-20261203/audit-25-source-checks.json').read_text())
assert len(findings) == len(template['categories']) == 25
for c in template['categories']:
    c['sourceDisposition'] = findings[c['id']]
    c['releaseAccepted'] = False
template['scope'] = 'Nine2011 Higher Philosophy source proposals. Four original pages and20 native crops actually inspected. Seven published-allocation tasks andtwo whole15reference tasks, exact context/guidance retained. Independent source/control/ownruntimeUI/live gates remain open.'
for name, value in [('cards-source-proposal.json', cards), ('assessment-contracts.json', contracts), ('audit-25-source-checks.json', template)]:
    p = r / name
    assert not p.exists()
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
packet = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': 'SOURCE_PROPOSAL_ONLY_INDEPENDENT_RECONCILIATION_REQUIRED',
          'tasks': 9, 'optionalPracticeMarks': 200, 'originalWholePaperMarks': 300,
          'proposalSha256': sha(r / 'cards-source-proposal.json'), 'sourceRegionsSha256': sha(r / 'regions.json'),
          'authorBoundaryFreezeSha256': sha(r / 'author-boundaries-frozen.json'),
          'authorFilingFreezeSha256': sha(r / 'author-filings-frozen.json'),
          'allocationContractsSha256': sha(r / 'assessment-contracts.json'),
          'all25SourceCategoriesReviewed': True, 'runtimeImported': False,
          'controlGate': 'Shared2011 allocations/descriptor support and two whole15reference flows need source acceptance and own runtime/approved UI checks; original text remains exact.'}
(r / 'review-packet.json').write_text(json.dumps(packet, indent=2) + '\n')
print(json.dumps(packet, indent=2))
