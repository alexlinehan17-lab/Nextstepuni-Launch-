from pathlib import Path
import datetime
import hashlib
import json
import re

base = Path(__file__).parent
out = base / 'concrete-six'
assert not out.exists()
out.mkdir()
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
write = lambda p, d: p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
contracts = read(base / 'assessment-contracts.json')
task = next(t for t in contracts['tasks'] if t['id'] == 't1iia')
records = {r['name']: r for r in read(base / 'own-crops.json')['records']}
prior = read(base / 'concrete-five/draft-cards.json')
assert sha(base / 'concrete-five/draft-cards.json') == 'fd0aef39b83f4849b11fdd484f7591ba091bcabd6c804be42f7b7eedb29737ab'
proposal = read(base / 'audit-complete-account-allocation-proposal-20261202.json')
assert task['completeOwnPrintedGuidance'] == proposal['completeOwnPrintedGuidance']
raw = task['completeOwnPrintedGuidance'].replace('\uf0b7', '•').strip()
raw = re.sub(r'•\s*\n\s*', '• ', raw)
paragraphs = []
for paragraph in re.split(r'\n[ \t]*\n+', raw):
    paragraphs.append('\n'.join(' '.join(x.split()) for x in re.split(r'(?=•)', paragraph) if x.strip()))
guidance = '\n\n'.join(paragraphs)
assert guidance.split() == raw.split()
assert guidance.count('•') == 5
general = ' '.join((base / 'general-valid-points.txt').read_text().split())
assert general == 'N.B. Answers may contain valid points other than those listed.'

def material(names, scheme=False):
    chosen = [records[n] for n in names]
    result = dict(kind='source-question', label='ORIGINAL MARKING GUIDANCE' if scheme else 'PRINTED QUESTION',
                  title='The original marking guidance for this question' if scheme else 'The printed question and necessary context',
                  pages=list(dict.fromkeys(r['page'] for r in chosen)),
                  regions=[dict(p=r['page'], r=r['region']) for r in chosen],
                  sourceFileid=Path(chosen[0]['source']).stem,
                  attribution='SEC Leaving Certificate Classical Studies 2010 Higher Level — © State Examinations Commission.',
                  presentationNote='The original marking guidance and general instruction for this question.' if scheme else 'The original printed material required for this question.')
    if scheme:
        result['documentKind'] = 'scheme'
    return result

card = dict(id=task['futureCardId'], subjectId='classical-studies', level='higher', year=2010,
            section='Topic 1(ii)', topicId='classical-studies-legacy-1', conceptId='2010-higher-athens-t1iia',
            questionRef='2010 HL Topic 1(ii) Q(a)', questionText=task['question'], totalMarks=35,
            coversAsks=1, tariffModel={'kind': 'fixed'},
            rows=[dict(id='account', kind='criterion', marks=35, verbatim=guidance,
                       permittedMarks=list(range(36)), publishedAllocations=True,
                       parts=[dict(id=f'allocation-{i+1}', verbatim=str(marks), marks=marks,
                                   permittedMarks=list(range(marks+1))) for i, marks in enumerate([12, 12, 11])],
                       contextNote=general)],
            sourceMaterial=material(task['questionSourceNames']),
            additionalSourceMaterials=[material(task['schemeSourceNames'], True)],
            notes='Source-only concrete draft. Original complete five-event guidance and all qualifications retained. Neutral published allocations are explicit user assessments, not event prices. Runtime acceptance awaits the checked incomplete-callback successor and independent concrete review.')
cards = prior[:1] + [card] + prior[1:]
assert [c for c in cards if c['id'] != card['id']] == prior
proof = read(base / 'concrete-five/source-proof.json')
for source in proof['originalSources']:
    assert sha(Path(source['path'])) == source['sha256']
for material_value, names in [(card['sourceMaterial'], task['questionSourceNames']), (card['additionalSourceMaterials'][0], task['schemeSourceNames'])]:
    for name in names:
        r = records[name]
        assert sha(base / r['file']) == r['sha256']
        proof['ownSourceRegionBindings'].append(dict(id=card['id'], label=material_value['label'],
            documentKind='markingschemes' if material_value.get('documentKind') == 'scheme' else 'exampapers',
            sourceFileid=material_value['sourceFileid'], page=r['page'], region=r['region'], file='../'+r['file'], sha256=r['sha256']))
assert len(cards) == 6 and sum(c['totalMarks'] for c in cards) == 200
assert len(proof['ownSourceRegionBindings']) == 23
filings = read(base / 'concrete-five/author-final-filings.json')
filing = next(f for f in read(base / 'reader-a-filings.json')['filings'] if f['id'] == card['id'])
filings['filings'].insert(1, filing)
write(out / 'draft-cards.json', cards)
write(out / 'source-proof.json', proof)
write(out / 'author-final-filings.json', filings)
write(out / 'formatting-proof.json', {'wordsExactAfterDeclaredBulletGlyphMapping': True,
      'paragraphsAndFiveBulletsRetained': True, 'sameNormalizerAsAcceptedFive': True,
      'previousFiveFullObjectsExact': True, 'sourceContractSha256': sha(base / 'assessment-contracts.json')})
write(out / 'independent-review-packet.json', {
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'draftSha256': sha(out / 'draft-cards.json'), 'sourceProofSha256': sha(out / 'source-proof.json'),
    'priorFiveSha256': sha(base / 'concrete-five/draft-cards.json'),
    'allocationProposalSha256': sha(base / 'audit-complete-account-allocation-proposal-20261202.json'),
    'newConcreteCard': card['id'], 'cards': 6, 'printedPracticeMarks': 200, 'ownReaderBindings': 23,
    'previousFiveFullObjectsExact': True,
    'assessment': 'Complete original guidance before neutral First/Second/Third published allocation controls, explicit integer practice inputs capped12/12/11. Source publishes maxima, not intermediate descriptors or named-event prices. General instruction unpriced context.',
    'requiredCallbackSuccessor': 'Manualgrade before allthree placements must preserve chosen grade but report0/0 unassessed. Completed0/0/0 reports0/35. Both normal and studyReview paths require actual regressions before runtime acceptance.',
    'noFallback': 'No any3of5, named-event prices, generic point slots, allfivegate, omissioncap or questionTotal conversion.',
    'requiredReview': ['Full own question and all original two-page guidance/5events/combined-unequal qualification/general instruction.', 'Four own reader bindings exactly match the previously inspected source crops.', 'Exact preserved five earlier objects and per-ask Power/Identity filing.', 'Concrete published-allocation shape agrees with the accepted source proposal.'],
    'runtimeAuthored': False, 'visualAccepted': False, 'liveVerified': False})
print('Prepared six source-only cards:', sha(out / 'draft-cards.json'))
