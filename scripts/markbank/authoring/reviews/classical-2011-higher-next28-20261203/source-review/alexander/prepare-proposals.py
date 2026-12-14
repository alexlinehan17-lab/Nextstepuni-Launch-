from pathlib import Path
import json, re, hashlib, datetime

r = Path(__file__).parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
norm = lambda s: ' '.join(s.split())
regions = json.loads((r / 'regions.json').read_text())
R = {x['key']: x for x in regions}
assert len(R) == 16 and all(x['actuallyInspected'] for x in regions)
for x in regions:
    assert sha(Path(x['imagePath'])) == x['imageSha256'] and x['normalizedReconstructionTextExact']
general = norm(R['general-valid-points']['text'])
assert general == 'N.B Candidates may make valid points other than those listed in these notes'
quote = re.sub(r'^\(ii\)\s*', '', norm(R['arrian-quotation']['text']))

def material(keys, scheme=False):
    rows = [R[k] for k in keys]
    d = {'kind': 'source-question', 'label': 'ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION',
         'title': 'The original marking guidance for this question' if scheme else 'The printed question and necessary context',
         'pages': list(dict.fromkeys(x['pdfPage'] for x in rows)),
         'regions': [{'p': x['pdfPage'], 'r': x['region']} for x in rows],
         'sourceFileid': 'LC008ALP000EV',
         'attribution': 'SEC Leaving Certificate Classical Studies 2011 Higher Level — © State Examinations Commission.',
         'presentationNote': 'The original marking guidance and general instruction for this question.' if scheme else 'The original printed material required for this question.'}
    if scheme:
        d['documentKind'] = 'scheme'
    return d

tasks = [('t2i', 'i', '', 50, [13, 13, 12, 12]),
         ('t2iia', 'ii', 'a', 30, [10, 10, 10]),
         ('t2iib', 'ii', 'b', 20, [10, 10]),
         ('t2iiia', 'iii', 'a', 10, []),
         ('t2iiib', 'iii', 'b', 40, [14, 13, 13]),
         ('t2iva', 'iv', 'a', 20, [7, 7, 6]),
         ('t2ivb', 'iv', 'b', 30, [10, 10, 10])]
cards, contracts = [], []
for ident, roman, letter, total, allocations in tasks:
    raw = norm(R[ident + '-question']['text'])
    q = re.sub(r'^\(' + roman + r'\)\s*', '', raw)
    q = re.sub(r'\s*\(' + str(total) + r'\)\s*$', '', q)
    source = R[ident + '-scheme']['text']
    match = re.search(r'\b' + str(total) + r' marks\b', source)
    assert match
    source = source[match.start():].strip()
    guidance = '\n\n'.join(norm(p) for p in re.split(r'\n[ \t]*\n+', source) if p.strip())
    assert norm(guidance) == norm(source)
    if ident == 't2iiia':
        assert 'One developed point' in guidance
        rows = [{'id': 'developed-point', 'kind': 'criterion', 'verbatim': 'One developed point',
                 'marks': 10, 'permittedMarks': list(range(11)), 'contextNote': guidance + '\n\n' + general}]
        assessment = 'Exactly one published developed-point criterion, maximum10. Complete possible reasons remain unpriced guidance. Integer placements are student assessments within the published maximum, not invented SEC bands, fixed fact prices or a5+5 split. Explicit pending/zero/partial/full control proof required.'
    else:
        assert sum(allocations) == total
        rows = [{'id': 'response', 'kind': 'criterion', 'verbatim': guidance, 'marks': total,
                 'permittedMarks': list(range(total + 1)), 'publishedAllocations': True,
                 'parts': [{'id': 'allocation-' + str(i + 1), 'verbatim': str(m), 'marks': m,
                            'permittedMarks': list(range(m + 1))} for i, m in enumerate(allocations)],
                 'contextNote': general}]
        assessment = 'Complete task before neutral published allocation controls with exact maxima ' + ','.join(map(str, allocations)) + '. Intermediate integers are student assessment placements, not source-published band descriptors or named-example prices. No any-N checklist. Shared2011 control extension and approved visual acceptance required before runtime import.'
    c = {'id': 'clas-2011-hl-' + ident, 'subjectId': 'classical-studies', 'level': 'higher', 'year': 2011,
         'section': 'Topic 2(' + roman + ')', 'topicId': 'classical-studies-legacy-2',
         'conceptId': '2011-higher-alexander-' + ident,
         'questionRef': '2011 HL Topic 2(' + roman + ')' + (' Q(' + letter + ')' if letter else ''),
         'questionText': q, 'totalMarks': total, 'coversAsks': 1, 'tariffModel': {'kind': 'fixed'}, 'rows': rows}
    questions = [ident + '-question']
    if ident == 't2iia':
        c['stem'] = quote
        questions.insert(0, 'arrian-quotation')
    if ident == 't2iiib':
        c['stem'] = 'Context: The fortress is the Rock of Aornos.'
    c['sourceMaterial'] = material(questions)
    c['additionalSourceMaterials'] = [material([ident + '-scheme', 'general-valid-points'], True)]
    cards.append(c)
    contracts.append({'id': c['id'], 'totalMarks': total, 'questionRegions': questions,
                      'contextEvidenceRegion': 't2iiia-question' if ident == 't2iiib' else None,
                      'schemeRegions': [ident + '-scheme', 'general-valid-points'],
                      'publishedAllocations': allocations, 'proposedAssessment': assessment,
                      'wholeTaskAndCompleteGuidance': True, 'independentAcceptance': False})
assert len(cards) == 7 and sum(c['totalMarks'] for c in cards) == 200
findings = {
    'S1': 'Exact original2011 Higher paper/scheme PDF identities and SHA256 hashes retained. No recording/video dependency. Hosted links need later own-card verification.',
    'S2': 'Original paperPDF2, schemePDF5/6 and general-valid-points PDF3. Four full pages and16 own crops actually inspected. Normalized endpoint coordinates reconstruct text exactly, with positive extents and full horizontal text checks.',
    'S3': 'All seven printed tasks and their published marks are complete and legible. Full Arrian quotation/attribution retained with judgement question; approved reader four-mode proof remains open.',
    'S4': 'Arrian judgement task carries full quotation and attribution. Aornos(b) carries labelled source-derived Rock of Aornos context, without(a)10-mark Why command. Other tasks name their subjects and remain self-contained.',
    'S5': 'Seven separately assessed tasks within four optional50-mark questions. Paper selection does not generate combinations. Women alternatives and both/either death accounts stay in one task, with no invented finite choice.',
    'S6': 'No gap fill or word bank. All printed question wording retained except separate roman task labels and end-mark labels; source print remains available.',
    'S7': 'No tables or grids. Six printed allocation lists are preserved. Long tactical and women lists stay guidance, not independently priced factual checklists.',
    'S8': 'Olympias is required but other women are possibilities. Darius death permits both or either account. Aornos(a) asks one developed point; its possible reasons are alternatives, not mandatory priced fragments.',
    'S9': 'Own complete guidance once per task, plus valid-other-points direction for every task. Shared quotation belongs only to the judgement task. No cross-task score pool.',
    'S10': 'No maintenance notes in student copy. Source qualifications, awkward account wording,600feet/three days and Alexander’s his are retained without invented correction.',
    'S11': 'Exact totals50/30/20/10/40/20/30; printed maxima13/13/12/12,10/10/10,10/10,one developed point10,14/13/13,7/7/6,10/10/10. Optional practice200 is not whole-paper300.',
    'S12': 'No scheme drawing dependency. Each source reader retains own guidance and global valid-other-points direction.',
    'S13': 'All seven have published assessment guidance. Six retain flexible published allocations; one explicit developed-point10 criterion remains one criterion with full guidance, not unscored practice or invented bands.',
    'S14': 'Women, Darius, Aornos and Hydaspes narrative examples retain the full analysis/evaluation qualifications. No fixed mark price assigned per named person, reason or sentence.',
    'S15': 'Each scheme passage belongs to its own question. All three Aornos(b) paragraphs and both Hydaspes(b) paragraphs retained. No neighbouring Topic3 content imported.',
    'S16': 'Native original crops show complete long guidance, no clipping. Approved phone/laptop light/dark fit/200percent, scrolling and assessment placement remain later gates.',
    'MATHS': 'No mathematical content or formula. Original paper print remains available.',
    'O1': 'Original smart apostrophes, quotation marks, italic attribution and source punctuation visible in inspected crops; no replacement-box glyphs observed.',
    'O2': 'No Accounting content. Original possessive apostrophes retained.',
    'O3': 'Revealed full guidance and neutral assessment controls need actual approved normal/Study four-mode browser evidence; source inspection alone is not UI acceptance.',
    'O4': 'No app-added underlining. Required original print and approved shared frame retained.',
    'T1': 'Assess only own task totals, not a parent50 or combined200. One developed-point10 is not a sum of factual checklist items; six flexible allocations do not multiply task maxima.',
    'T2': 'Arrian question permits either supported stance and requires evaluation; no separately priced position/reason dependency is invented. Other analysis requirements remain explicit.',
    'T3': 'Only printed maxima are proposed. Intermediate integer placements are explicit user assessments, not SEC bands. No invented5+5 or mandatory specific women/death accounts assigned to allocations.',
    'T4': 'Pending, explicit zero, partial and full placements plus invalid numeric rejection need runtime tests. Untouched controls must not manufacture zero or completed callbacks; all maxima fixed to own task.'
}
template = json.loads((r.parent / 'classical-2011-higher-athens-next-20261203/audit-25-source-checks.json').read_text())
assert len(findings) == len(template['categories']) == 25
for c in template['categories']:
    c['sourceDisposition'] = findings[c['id']]
    c['releaseAccepted'] = False
template['scope'] = 'Seven2011 Higher Alexander source proposals, four full original pages and16 own native crops actually inspected. Original-first boundary/filing freezes agree independently; concrete proposal/assessment/regions and runtime/UI/live gates remain open.'
for name, value in [('cards-source-proposal.json', cards), ('assessment-contracts.json', contracts), ('audit-25-source-checks.json', template)]:
    p = r / name
    assert not p.exists()
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
packet = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': 'SOURCE_PROPOSAL_ONLY_INDEPENDENT_CONCRETE_RECONCILIATION_REQUIRED',
          'tasks': 7, 'optionalPracticeMarks': 200, 'originalWholePaperMarks': 300,
          'proposalSha256': sha(r / 'cards-source-proposal.json'),
          'sourceRegionsSha256': sha(r / 'regions.json'),
          'authorBoundaryFreezeSha256': sha(r / 'author-boundaries-frozen.json'),
          'authorFilingFreezeSha256': sha(r / 'author-filings-frozen.json'),
          'allocationContractsSha256': sha(r / 'assessment-contracts.json'),
          'all25SourceCategoriesReviewed': True, 'runtimeImported': False,
          'sourceExposure': 'Original Topic2 task boundaries frozen17:01; filings frozen17:22 before first peer freeze body read17:29. Only standalone legacy registry and discovery heading labels used before filing freeze. No Topic2 current authored/runtime/per-question map consulted.'}
(r / 'review-packet.json').write_text(json.dumps(packet, indent=2) + '\n')
print(json.dumps(packet, indent=2))
