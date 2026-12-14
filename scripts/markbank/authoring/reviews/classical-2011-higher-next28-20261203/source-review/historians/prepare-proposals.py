from pathlib import Path
import json, re, hashlib, datetime

r = Path(__file__).parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
norm = lambda s: ' '.join(s.split())
regions = json.loads((r / 'regions.json').read_text())
R = {x['key']: x for x in regions}
assert len(R) == 14 and all(x['actuallyInspected'] for x in regions)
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

tasks = [('t4ia', 'i', 'a', 35, [12, 12, 11]), ('t4ib', 'i', 'b', 15, [8, 7]),
         ('t4ii', 'ii', '', 50, [10, 10, 10, 10, 10]), ('t4iiia', 'iii', 'a', 40, [10, 10, 10, 10]),
         ('t4iiib', 'iii', 'b', 10, []), ('t4iv', 'iv', '', 50, [13, 13, 12, 12])]
cards, contracts = [], []
for ident, roman, letter, total, allocations in tasks:
    raw = norm(R[ident + '-question']['text'])
    q = re.sub(r'^\(' + roman + r'\)\s*', '', raw)
    q = re.sub(r'\s*\(' + str(total) + r'\)\s*$', '', q)
    schemes = [ident + '-scheme-1', ident + '-scheme-2'] if ident == 't4iiia' else [ident + '-scheme']
    source = '\n'.join(R[k]['text'] for k in schemes)
    match = re.search(r'\b' + str(total) + r' marks\b', source)
    assert match
    source = source[match.start():].strip()
    guidance = '\n\n'.join(norm(p) for p in re.split(r'\n[ \t]*\n+', source) if p.strip())
    assert norm(guidance) == norm(source)
    if ident == 't4iiib':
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
         'section': 'Topic 4(' + roman + ')', 'topicId': 'classical-studies-legacy-4',
         'conceptId': '2011-higher-historians-' + ident,
         'questionRef': '2011 HL Topic 4(' + roman + ')' + (' Q(' + letter + ')' if letter else ''),
         'questionText': q, 'totalMarks': total, 'coversAsks': 1,
         'tariffModel': {'kind': 'questionTotal' if ident == 't4iiib' else 'fixed'}, 'rows': rows}
    if ident == 't4ib':
        c['stem'] = 'Context: The Emperor is Tiberius.'
    if ident == 't4iiib':
        c['answerPresentation'] = 'reference'
    c['sourceMaterial'] = material([ident + '-question'])
    c['additionalSourceMaterials'] = [material(schemes + ['general-valid-points'], True)]
    cards.append(c)
    qualification = {'t4ia': 'Three developed points12/12/11; preserve the literal descriptor before the vector.',
                     't4ib': 'Opinion required for full marks; two printed allocations8/7.',
                     't4ii': 'FIVE allocations10 each. At least three reasons for the chosen better emperor and at least one point on the other; remaining allocation not assigned to a particular emperor. Full both-emperors question stays one choice card.',
                     't4iiia': 'Four points10 each, at least one on EACH emperor; no invented2+2 split. Literal descriptor and full two-page guidance retained.',
                     't4iv': 'Four developed points13/13/12/12. Preserve50 marks. and the literal descriptor before the vector.'}.get(ident)
    assessment = 'Published whole10 with no component split: questionTotal/reference. Opinion AND explanation guidance retained; no invented5+5, partial bands or automatic numeric award.' if ident == 't4iiib' else 'Complete own guidance before neutral controls with exact printed maxima. Integer placements are user assessments, not published SEC bands or named-example prices. Shared-owner parser/control acceptance required without rewriting source text to satisfy the parser. ' + qualification
    contracts.append({'id': c['id'], 'totalMarks': total, 'questionRegions': [ident + '-question'],
                      'contextEvidenceRegions': ['t4ia-question'] if ident == 't4ib' else [],
                      'schemeRegions': schemes + ['general-valid-points'], 'publishedAllocations': allocations,
                      'proposedAssessment': assessment, 'wholeTaskAndCompleteGuidance': True, 'independentAcceptance': False})
assert len(cards) == 6 and sum(c['totalMarks'] for c in cards) == 200
findings = {
    'S1': 'Exact original2011 paper and scheme PDFs bound by full hashes. No recording/video; hosted own-card sources remain a release gate.',
    'S2': 'Own paperPDF3, schemePDF8/9, general notePDF3. Four full pages actually inspected or byte-exact inherited actual views;14 own native crops actually inspected. Livia guidance crosses8to9; positive normalized endpoints reconstruct all text exactly.',
    'S3': 'Six complete printed questions and their marks legible. Both-emperors instruction visibly bold in original. Native crops are not app four-mode acceptance.',
    'S4': 'Sejanus influence question receives labelled Tiberius identity from career question, without sibling35mark command. Other tasks explicitly name subjects; full both-emperors and Annals instructions retained.',
    'S5': 'Six published tasks35/15/50/40/10/50. Better-emperor choice stays one card with both candidates and same50rubric/topic; no one-card-per-choice or combinations.',
    'S6': 'No gap fill. Original wording preserved except separate roman task/end-mark labels.',
    'S7': 'No table/grid. All published allocation vectors and descriptor text retained; no fixed-price named historical event checklist.',
    'S8': 'Comparison permits either emperor but requires both, with at leastthree chosen-better reasons and one other point. Livia requires at leastone point per emperor, no invented2+2. Guidance remains open to other valid points.',
    'S9': 'Full own guidance and global valid-other-points direction per task. Livia continuation joined in source order; whole10 opinion has no invented component prices.',
    'S10': 'No authoring notes in student copy. Original wording, qualifications and apparent source oddities preserved. Added Tiberius context explicitly labelled.',
    'S11': 'Exact35=12+12+11,15=8+7,50=five10,40=four10,whole10,50=13+13+12+12. Whole paper300 distinct from optional practice200.',
    'S12': 'No scheme illustration; full text and general note included in own guidance reader.',
    'S13': 'Five explicit published allocation contracts. Tacitus view ofLivia is whole10 without splits, so full reference guidance rather than invented numeric criteria.',
    'S14': 'Complete Sejanus, emperor comparison, Livia and Augustus guidance retained with opinion/analysis, source-author and relative-merit qualifications. No sample sentence receives invented fixed marks.',
    'S15': 'Each answer is exact own scheme passage; Livia PDF8to9 complete. Exclude neighbouring Topic3 and Topic5 guidance.',
    'S16': 'Native original crops legible and complete. Approved phone/laptop light/dark readers and assessment controls remain later mandatory gates.',
    'MATHS': 'No mathematical content; original print retained.',
    'O1': 'Original smart apostrophes/quotes, italic Annals and printed bold both visible; no replacement-box glyphs observed.',
    'O2': 'No Accounting content. Original apostrophe copy retained.',
    'O3': 'Revealed guidance plus all FIVE neutral controls and reference ending need approved normal/Study four-mode browser evidence.',
    'O4': 'No app-added underlining. Approved shared design required.',
    'T1': 'Own task totals only. Better-emperor choice remains one50mark score, not100. Whole10 reference does not fabricate a numeric awarded score.',
    'T2': 'Opinion and explanation retained forLivia; Sejanus opinion and comparative justification retained. No invented5+5 or numerical stance-only credit.',
    'T3': 'Only explicit source maxima. No assumed3/2 or2/2 emperor allocations, no per-event prices. Descriptor/punctuation text is not rewritten to satisfy parser limits.',
    'T4': 'Five-allocation support and prefixed-descriptor parsing require shared owner acceptance. Explicit pending/zero/partial/full and invalid numeric rejection before runtime/UI release; no untouched assessed zero.'
}
template = json.loads((r.parent / 'classical-2011-higher-republic-next-20261203/audit-25-source-checks.json').read_text())
assert len(findings) == len(template['categories']) == 25
for c in template['categories']:
    c['sourceDisposition'] = findings[c['id']]
    c['releaseAccepted'] = False
template['scope'] = 'Six2011 Higher Roman Historians source proposals. Four complete original pages and14 native crops actually inspected. Independent source/filing reconciliation, five-allocation/descriptor control acceptance and runtime/UI/live gates remain open.'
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
          'controlGate': 'Five-allocation, descriptor/punctuation and minimum-discussion-scope contracts need shared-owner review; original text must remain exact.'}
(r / 'review-packet.json').write_text(json.dumps(packet, indent=2) + '\n')
print(json.dumps(packet, indent=2))
