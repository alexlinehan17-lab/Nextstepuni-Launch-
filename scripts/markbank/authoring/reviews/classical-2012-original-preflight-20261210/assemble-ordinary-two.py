"""Two bounded source proposals: an explicit named split and a published conflict."""
import copy
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

B = Path(__file__).resolve().parent
HEAD = '6303aacb5d36a18ef5a59063831365975fc13ef7'
REPO = '/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203'
PREFIX = 'scripts/markbank/authoring/reviews/classical-2012-original-preflight-20261210/'
ENV = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_OPTIONAL_LOCKS='0')
sha = lambda b: hashlib.sha256(b).hexdigest()
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
bindings = {}
def load(name):
    raw = (B / name).read_bytes()
    assert raw == subprocess.check_output(['git', '-C', REPO, 'show', HEAD + ':' + PREFIX + name], env=ENV)
    bindings[name] = sha(raw)
    return json.loads(raw)

sets = {}
peer_bindings = {}
for group, region_suffix, peer_digest in [
    ('history', 'corrected', 'bfd5dfb88ea441de86533fb79f70e98294ff1010c465d157f4c1968531c97022'),
    ('literature', 'prepared', 'e32520d211616f3814d75efd355c3d7b366b45161efe730bf0da71c5ccc75d0d')]:
    names = [f'ordinary-{group}-source-contracts.json', f'ordinary-{group}-source-regions-{region_suffix}.json', f'ordinary-{group}-filings-and25-source-categories.json']
    values = [load(n) for n in names]
    peer = B.parent.parent / 'serving-review' / f'classical2012-ordinary-{group}{31 if group == "history" else 25}-independent-20261210/independent-source-review.json'
    assert sha(peer.read_bytes()) == peer_digest
    accepted = json.loads(peer.read_text())
    for field, name in zip(['ownerContractsSha256', 'ownerRegionsSha256', 'ownerFilingsAndCategoriesSha256'], names):
        assert accepted[field] == bindings[name]
    sets[group] = values
    peer_bindings[str(peer)] = peer_digest
general = load('ordinary-general-guidance.json')['generalScheme']['text']
note = general[general.index('Where a specified number of points are required,'):]
assert 'cumulative scale' in note
standard = B.parent.parent / 'CARD-STANDARD.md'
assert sha(standard.read_bytes()) == '4328be8166e1d2a8f04f66a3b66884b077c0ba2b66ea7947d384103639976368'
assert 'if two printed lines conflict, card the printed total and quote both lines' in standard.read_text()
previous = [c for n in ['higher-existing-shapes13-cards-proposal-scale17-v1.json', 'ordinary-literature-whole18-cards-proposal-scale17-v2.json', 'ordinary-history-art-whole31-cards-proposal-scale17-v2.json', 'named-six-cards-proposal.json'] for c in load(n)]
assert len(previous) == len({c['id'] for c in previous}) == 68

def material(entries, kind):
    s = {'kind':'source-question', 'label':'PRINTED QUESTION' if kind == 'paper' else 'ORIGINAL MARKING GUIDANCE',
         'title':'The printed question and necessary context' if kind == 'paper' else 'The original marking guidance for this question',
         'pages':list(dict.fromkeys(e['region']['p'] for e in entries)),
         'regions':[{'p':e['region']['p'], 'r':[e['region'][k] for k in ['x0','y0','x1','y1']]} for e in entries],
         'sourceFileid':'LC008GLP000EV',
         'attribution':'SEC Leaving Certificate Classical Studies 2012 Ordinary Level — © State Examinations Commission.',
         'presentationNote':'The original printed material required for this question.' if kind == 'paper' else 'The original marking guidance and general instruction for this question.'}
    if kind == 'scheme': s['documentKind'] = 'scheme'
    return s

cards, filings, checks = [], [], []
for group, key, topic, roman, letter in [('history','t4ii',4,'ii',''), ('literature','t6ivc',6,'iv','c')]:
    dc, dr, df = sets[group]
    c = next(x for x in dc['contracts'] if x['sourceKey'] == key)
    regions = next(x for x in dr['tasks'] if x['sourceKey'] == key)
    filing = next(x for x in df['filings'] if x['sourceKey'] == key)
    assert filing['headings'] and len(df['categories']) == 25
    card = {'id':'clas-2012-ol-'+key, 'subjectId':'classical-studies', 'level':'ordinary', 'year':2012,
            'section':f'Topic {topic}({roman})', 'topicId':filing['canonicalTopicId'],
            'conceptId':f'2012-ordinary-{"roman-historians" if group == "history" else "aeneid"}-{key}',
            'questionRef':f'2012 OL Topic {topic}({roman})'+(f' Q({letter})' if letter else ''),
            'questionText':f'({letter}) '+norm(c['question']['text']) if letter else c['question']['text'],
            'totalMarks':c['totalMarks'], 'coversAsks':2 if key == 't4ii' else 1,
            'sourceMaterial':material(regions['paper'],'paper'),
            'additionalSourceMaterials':[material(regions['scheme']+dr['generalScheme'],'scheme')]}
    assert card['id'] not in {x['id'] for x in previous} and not c['additionalContext']
    if c['sharedStem']: card['stem'] = norm(c['sharedStem']['text'])
    original_regions = copy.deepcopy(card['sourceMaterial']['regions'])
    if key == 't4ii':
        assert c['assessmentKind'] == 'combined-conflicting-published-total' and c['totalMarks'] == 50
        assert c['conflictResolution']['contract']['numericPartScoringForbidden']
        discrepancy = 'Printed paper: 40 marks for (a); 10 marks for (b).\n\nPublished marking scheme:\n' + '\n'.join(c['conflictResolution']['scheme']['lines'])
        card.update(answerPresentation='reference', tariffModel={'kind':'questionTotal'}, rows=[
            {'id':'guidance','kind':'point','verbatim':c['scheme']['text'],'marks':None,'contextNote':discrepancy},
            {'id':'general-guidance','kind':'point','verbatim':note,'marks':None}])
        assert all(not x.get('parts') and not x.get('permittedMarks') for x in card['rows'])
    else:
        assert c['publishedAllocations'] == [13,12] and c['totalMarks'] == 25
        guide = re.sub(r'^\(c\)\s*','',c['scheme']['text'])
        parts = [('own-future','his own future',13),('descendants','that of his descendants',12)]
        assert all(label in guide for _,label,_ in parts)
        card.update(tariffModel={'kind':'fixed'}, rows=[{'id':'response','kind':'criterion','verbatim':guide,'marks':25,
            'permittedMarks':list(range(26)), 'contextNote':note,
            'parts':[{'id':i,'verbatim':label,'marks':maximum,'permittedMarks':list(range(maximum+1))} for i,label,maximum in parts]}])
        # Retain exact original visible rectangles at one common printed scale.
        rr = card['sourceMaterial']['regions']; left=min(x['r'][0] for x in rr); right=max(x['r'][2] for x in rr)
        for region in rr:
            x0,y0,x1,y1 = region['r']; masks=[]
            if x0 > left: masks.append([0,0,(x0-left)/(right-left),1])
            if x1 < right: masks.append([(x1-left)/(right-left),0,1,1])
            region['r']=[left,y0,right,y1]
            if masks: region['h']=masks
        assert len(rr)==2 and len(rr[1]['h'])==1 and rr[1]['h'][0][2] < .012
    cards.append(card); filings.append({'id':card['id'],'headings':filing['headings']})
    checks.append({'id':card['id'],'sourceRequirements':c['requirements'],'all25CategoriesBoundTo':df['categories'],
        'questionStemSchemeAndGeneralGuidancePreserved':True,'originalPaperRegions':original_regions,
        'candidatePaperRegions':card['sourceMaterial']['regions'],'originalVisibleRectanglesPreserved':True,
        'schemeAndGeneralRegionsUnchanged':True,'filingReady':True,
        'conflictAuthority':c.get('conflictResolution'),'modelAndUiAccepted':False})
outputs={'ordinary-two-cards-proposal.json':cards,'ordinary-two-filings-proposal.json':filings}
for name,value in outputs.items():
    p=B/name;assert not p.exists();p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'TWO_SOURCE_BOUND_CANDIDATES_NO_IMPORT_OR_RUNTIME_ACCEPTANCE',
    'sourceHead':HEAD,'inputBindings':bindings,'independentSourceReceipts':peer_bindings,
    'standardSha256':sha(standard.read_bytes()),'candidateCount':2,'printedAsks':3,'filings':2,
    'checks':checks,'outputs':{n:sha((B/n).read_bytes()) for n in outputs},'scriptSha256':sha(Path(__file__).read_bytes()),
    'sharedCodeChanged':False,'productImported':False,'remaining':'Independent source-to-proposal comparison; named13/12 zero/partial/full and conflict-reference0/0 callbacks; actual approved UI/readers. No anonymous allocation or shared-mask approval implied.'}
p=B/'ordinary-two-proposal-assembly.json';assert not p.exists();p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'cards':2,'printedAsks':3,'receiptSha256':sha(p.read_bytes()),'outputs':receipt['outputs']}))
