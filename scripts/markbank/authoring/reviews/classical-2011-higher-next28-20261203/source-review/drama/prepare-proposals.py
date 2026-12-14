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

tasks = [('t5ia', 'i', 'a', 20, [10, 10]), ('t5ib', 'i', 'b', 30, [10, 10, 10]), ('t5ii', 'ii', '', 50, [18, 17, 15]), ('t5iii', 'iii', '', 50, [13, 13, 12, 12]), ('t5iv', 'iv', '', 50, [17, 17, 16])]
quote = re.sub(r'^\(i\)\s*', '', norm(R['oedipus-quotation']['text']))
cards, contracts = [], []
for ident, roman, letter, total, allocations in tasks:
    raw = norm(R[ident + '-question']['text'])
    q = re.sub(r'^\(' + roman + r'\)\s*', '', raw)
    q = re.sub(r'\s*\(' + str(total) + r'\)\s*$', '', q)
    schemes = [ident + '-scheme-1', ident + '-scheme-2'] if ident == 't5iv' else [ident + '-scheme']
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
         'section': 'Topic 5(' + roman + ')', 'topicId': 'classical-studies-legacy-5',
         'conceptId': '2011-higher-drama-' + ident,
         'questionRef': '2011 HL Topic 5(' + roman + ')' + (' Q(' + letter + ')' if letter else ''),
         'questionText': q, 'totalMarks': total, 'coversAsks': 1, 'tariffModel': {'kind': 'fixed'}, 'rows': rows}
    questions = [ident + '-question']
    if ident in ['t5ia', 't5ib']:
        c['stem'] = quote
        questions.insert(0, 'oedipus-quotation')
    if ident == 't5iv':
        c['questionText'] = c['questionText'].replace('Prometheus Bound). ', 'Prometheus Bound).\n\n', 1)
        assert norm(c['questionText']) == q
    c['sourceMaterial'] = material(questions)
    c['additionalSourceMaterials'] = [material(schemes + ['general-valid-points'], True)]
    cards.append(c)
    qualification = {'t5ia': 'Two developed points10/10; literal descriptor after allocation retained.', 't5ib': 'Agreement, disagreement, mixed stance or a well-argued malevolent-fate-only view all allowed. Full support from play required.', 't5ii': 'Three developed points18/17/15; BOTH characters and chorus. No invented fixed allocation by dramatic role.', 't5iii': 'At least FOUR supported character aspects; full indicative alternatives, no finite choose-combination cards or named-trait prices.', 't5iv': 'Three developed points17/17/16, full range of character views and mortality. Scheme original erroneously prints(iii); own paper(iv) and content govern identity.'}.get(ident)
    contracts.append({'id': c['id'], 'totalMarks': total, 'questionRegions': questions,
                      'contextEvidenceRegions': [],
                      'schemeRegions': schemes + ['general-valid-points'], 'publishedAllocations': allocations,
                      'proposedAssessment': 'Complete own guidance before neutral controls with exact printed maxima. Intermediate integers are user assessment placements, not SEC bands or named-example prices. Shared2011 control acceptance and actual approved browser proof required. ' + qualification,
                      'wholeTaskAndCompleteGuidance': True, 'independentAcceptance': False})
assert len(cards) == 5 and sum(c['totalMarks'] for c in cards) == 200
findings = {'S1': 'Exact original2011 paper and scheme PDFs bound by full hashes; no recordings/video. Actual hosted links remain a release gate.', 'S2': 'PaperPDF4, schemePDF9/10/11 and generalnotePDF3. Five full pages actual/inherited-byte-exact;13 own native crops actually inspected. Prometheus guidance continues10to11. All normalized endpoints and full horizontal text checks pass.', 'S3': 'Five complete printed tasks/marks legible, with original quotations and attributions. App four-mode reader proof remains open.', 'S4': 'Both Oedipus tasks retain full shared quotation and Sophocles/Oedipus the King attribution; the play therefore has an explicit referent. Prometheus full quotation and attribution remain with own discussion. Frogs and Medea retain named plays/settings/full asks.', 'S5': 'Five separate20/30/50/50/50 tasks; no combinations from stance choice or at leastfour character aspects. Complete Oedipus disagreement/mixed position option retained.', 'S6': 'No gap fill. Original wording retained except separate roman task/end-mark labels; Prometheus quote and command separated only by paragraph spacing.', 'S7': 'No table/grid. All published allocation vectors and descriptor text retained; indicative qualities are not separate mandatory priced rows.', 'S8': 'Oedipus may be attributed solely to malevolent fate if well argued. Jason at leastfour aspects must use specific encounters. Prometheus requires character range, mortality and contrasting view. No fixed checklist of named examples.', 'S9': 'Full own guidance plus valid-other-points direction per task. Shared Oedipus quotation deliberately repeats for independently practised tasks; no sibling scoring pool.', 'S10': 'No authoring notes in student copy. Original scheme duplicated(iii) for Prometheus is preserved in original source; review records association, never silently edits printed PDF.', 'S11': 'Exact20=10+10,30=10+10+10,50=18+17+15,50=13+13+12+12,50=17+17+16. Optional200 distinct from wholepaper300.', 'S12': 'No scheme illustration. Complete textual continuations and general note included.', 'S13': 'All five have published scoring splits and complete guidance, no invented models or unscored substitute.', 'S14': 'Frogs both characters/chorus, Oedipus alternative fate explanation, Jason analysis with examples and full Prometheus mortality/Io continuation retained. No narrative-only shortcut.', 'S15': 'Precise own task association, especially duplicated scheme(iii): first is Jason13/13/12/12, second belongs to paper(iv) Prometheus17/17/16. Exclude neighbouring Topic4/6 material.', 'S16': 'Native crops legible and complete. Approved phone/laptop light/dark fit/zoom/pan, guidance scroll and controls remain required.', 'MATHS': 'No maths/formula. Original print remains available.', 'O1': 'Original smart apostrophes/quotes, ellipses, italic play titles and punctuation visible in inspected crops; no replacement-box glyphs observed.', 'O2': 'No Accounting content. Original apostrophe copy retained.', 'O3': 'Revealed guidance and all allocation controls need full approved normal/Study four-mode browser evidence.', 'O4': 'No app-added underlining. Approved shared frame required.', 'T1': 'Own task total only; Oedipus20 and30 remain separate, not a parent50 assessment. At leastfour aspects stays one50mark response.', 'T2': 'Oedipus opinion requires support and permits mixed/disagree. Source qualifications retained without invented numeric opinion/reason split or automated keyword credit.', 'T3': 'Only printed maxima; no price perquality/person/dramaticrole. Descriptor text before/after allocations and marks punctuation remain exact even if helper cannot parse yet.', 'T4': 'Accepted helper support plus explicit pending/zero/partial/full placements, numeric bounds and invalid-input rejection required before runtime/browser release. Untouched must not produce assessed zero.'}
template = json.loads((r.parent / 'classical-2011-higher-alexander-next-20261203/audit-25-source-checks.json').read_text())
assert len(findings) == len(template['categories']) == 25
for c in template['categories']:
    c['sourceDisposition'] = findings[c['id']]
    c['releaseAccepted'] = False
template['scope'] = 'Five2011 Higher Greek Drama source proposals. Five complete pages and13 native crops actual/inherited-byte-exact inspected. Independent source/filing and descriptor-control reconciliation plus runtime/UI/live gates remain open.'
for name, value in [('cards-source-proposal.json', cards), ('assessment-contracts.json', contracts), ('audit-25-source-checks.json', template)]:
    p = r / name
    assert not p.exists()
    p.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
packet = {'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
          'status': 'SOURCE_PROPOSAL_ONLY_INDEPENDENT_RECONCILIATION_REQUIRED',
          'tasks': 5, 'optionalPracticeMarks': 200, 'originalWholePaperMarks': 300,
          'proposalSha256': sha(r / 'cards-source-proposal.json'), 'sourceRegionsSha256': sha(r / 'regions.json'),
          'authorBoundaryFreezeSha256': sha(r / 'author-boundaries-frozen.json'),
          'authorFilingFreezeSha256': sha(r / 'author-filings-frozen.json'),
          'allocationContractsSha256': sha(r / 'assessment-contracts.json'),
          'all25SourceCategoriesReviewed': True, 'runtimeImported': False,
          'controlGate': 'Literal descriptor/punctuation contracts require shared-owner review; original wording must remain exact. Prior coarse discovery-heading exposure is disclosed in author freeze.'}

(r / 'review-packet.json').write_text(json.dumps(packet, indent=2) + '\n')
print(json.dumps(packet, indent=2))
