import json, pathlib, hashlib, datetime, copy, re, shutil
base=pathlib.Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
source=pathlib.Path('/Users/alexlinehan/Nextstepuni-MarkBank-Numeric-Assessment-20261203')
out=source/'scripts/markbank/audit-20261130/conditional-unit-count-years-20261203'
out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,d:p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
config=[
 (2024,[14,16],10,13,['paper-20.png','scheme-13.png','scheme-14.png','scheme-15.png','scheme-03.png'],'cfaefc6b306b6df9f8d8810768efa410c862cd29980055721fd3ede3c29f8cb9','e15fc5e194bfd0975a1516841164d3bd8acbb78d4c9d5ec03556108c13aa7361'),
 (2025,[12],12,11,['paper-23.png','scheme-11.png','scheme-12.png','scheme-03.png'],'17312d5b4cac1f341f2b875f9b1e0ef827221496e6e48837e2a0270193ac2795','80a164fac7f08fe24e98d73e3936de27bc06e173265c091cc66bf9b0cde1e90a'),
 (2026,[15],10,12,['paper-24.png','scheme-12.png','scheme-13.png','scheme-14.png','scheme-03.png'],'88ea099f73b2b5ab4d939925d9f8a0de64895a2c153ff18381b2451413a29e84','fc24aed500ff57e7fca005988a1b48811032455ec934710358470ec1519f49a8'),
]
fixtures=[];evidence=[]
template=json.loads((source/'test/fixtures/classicalConditionalHigher2023.json').read_text())[2]['conditionalMarks']
for year,questions,quality,page,viewed,proposal_sha,peer_sha in config:
    p=base/f'REVIEW/classical-{year}-higher-extended-next-20261203'
    proposal=p/'cards-source-proposal.json';assert sha(proposal)==proposal_sha
    original=json.loads(proposal.read_text())
    peer=base/f'serving-review/classical-{year}-higher-extended-independent-20261203/exact-source-proposal-review.json'
    assert sha(peer)==peer_sha
    peer_data=json.loads(peer.read_text())
    predecessor=p/'cards-before-reference-format-successor.json'
    assert sha(predecessor)==peer_data['proposalSha256']
    before=json.loads(predecessor.read_text());after=copy.deepcopy(original)
    for c in after:
        if c['id']==f'clas-{year}-hl-q11b':c['questionRef']=f'{year} HL Q11b'
    assert after==before
    inputs=json.loads((p/'source-inputs.json').read_text())
    for x in inputs:assert sha(pathlib.Path(x['path']))==x['sha256']
    pages=json.loads((p/'source-pages.json').read_text())
    inspected=[]
    for name in viewed:
        x=next(x for x in pages if pathlib.Path(x['imagePath']).name==name)
        assert sha(p/name)==x['imageSha256']
        inspected.append({'file':str(p/name),'sha256':x['imageSha256'],'actuallyViewedByAudit':True})
    own_page=next(x for x in pages if (x.get('kind') or x.get('role'))=='scheme' and x['pdfPage']==page)
    text=own_page['text'];start=text.index('NB:');end=text.index('Development of Material (60 marks)',start)
    condition='\n'.join(line.rstrip() for line in text[start:end].strip().splitlines())
    selected=[]
    for q in questions:
        card=copy.deepcopy(next(c for c in original if c['id']==f'clas-{year}-hl-q{q}'))
        assert 'conditionalMarks' not in card
        a=re.search(r'(?:^|\n)\(a\) (.*?)\n\n\(b\) (.*)$',card['questionText'],re.S)
        assert a,card['id']
        cm=copy.deepcopy(template)
        cm['requirements']=[{'id':f'part-{label}','label':f'My answer addresses part ({label}): {body}'} for label,body in zip(['a','b'],a.groups())]
        cm['sourceText']=condition
        cm['rows'][0]['maximumWithoutAll']=quality
        cm['rows'][0]['guidanceWithoutAll']=f'Until the full question is addressed, assess overall quality within the Low Quality range, from 0 to {quality}.'
        card['conditionalMarks']=cm
        assert {k:v for k,v in card.items() if k!='conditionalMarks'}==next(c for c in original if c['id']==card['id'])
        assert [x['marks'] for x in card['rows']]==[15,15,15,15,20]
        assert f'1-{quality}: Low Quality' in card['rows'][-1]['contextNote']
        fixtures.append(card);selected.append(card['id'])
    shutil.copyfile(peer,out/f'peer-source-{year}.json')
    evidence.append({'year':year,'selectedCardIds':selected,'sourceProposal':str(proposal),'sourceProposalSha256':proposal_sha,'reviewedPredecessorSha256':peer_data['proposalSha256'],'peerSourceSha256':peer_sha,'referenceOnlySuccessorVerified':True,'sourcePDFs':inputs,'auditActuallyViewedOriginalPages':inspected,'ownQualityMaximum':quality,'sourceText':condition,'sourceConditionPDFPage':page})
fixture=source/'test/fixtures/classicalConditionalHigher2024to2026.json'
assert not fixture.exists()
write(fixture,fixtures)
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceOnly':True,'status':'OWN_YEAR_SOURCE_BOUND_FIXTURES','baseAcceptedImplementation':'120698f0b48d584d7bd98103f6dd83d06f9655af','baseWholeVisualEvidence':'96d33c96d','fixtureSha256':sha(fixture),'onlyAddedField':'conditionalMarks on the four selected source objects; all original fields, order, markings, context, quotations, source regions and filings retained exactly.','sources':evidence,'auditOriginalPagesActuallyViewed':14,'observations':['2024 Q14 retains god/goddess significance and full Horace Odes/Epodes divine-will/human-responsibility/fate task. Q16 retains full Tacitus quotation and both Roman spectacle and modern Irish comparison parts. Own incomplete quality10.','2025 Q12 retains civilised/barbarian concept and at-least-one-text discussion with any-four-strands choice. Own unit bands15/13–14/11–12/3–10 and quality18–20/13–17/1–12; incomplete total57 from three15 units plus quality12.','2026 Q15 retains architectural design of Parthenon OR Pantheon and significance of that SAME selected temple. Own incomplete quality10, full unit bands14–15/12–13/10–11/3–9, structured Good Quality wording and published support of wording retained.','All inspected schemes preserve unit extensions OR new point alternatives, all combined H1–H6–8 descriptors through last sentence, zero annotation, and no-double-count condition.'],'remaining':['Component and canonical compiler checks','Approved-design own-card browser and complete visual review','Authoritative content import, latest-main CI and live proof']}
write(out/'source-contract.json',receipt)
shutil.copyfile(__file__,out/'prepare-fixtures.py')
print(json.dumps({'fixtures':len(fixtures),'ids':[c['id'] for c in fixtures],'fixtureSha256':sha(fixture),'sourceContractSha256':sha(out/'source-contract.json'),'actuallyViewedOriginalPages':14},indent=2))
