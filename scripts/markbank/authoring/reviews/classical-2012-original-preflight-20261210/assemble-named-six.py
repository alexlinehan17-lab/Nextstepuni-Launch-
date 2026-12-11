"""Prepare six source-bound candidates; no authored import or shared product edit."""
import copy,datetime,hashlib,json,os,pathlib,re,subprocess
B=pathlib.Path(__file__).resolve().parent
HEAD='81b83da501bca5aad66786aeee881bde54a5462f'
REPO='/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203'
PREFIX='scripts/markbank/authoring/reviews/classical-2012-original-preflight-20261210/'
ENV={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_OPTIONAL_LOCKS':'0'}
sha=lambda b:hashlib.sha256(b).hexdigest()
norm=lambda s:re.sub(r'\s+',' ',s).strip()
bindings={}
def load(name):
    raw=(B/name).read_bytes()
    assert raw==subprocess.check_output(['git','-C',REPO,'show',HEAD+':'+PREFIX+name],env=ENV)
    bindings[name]=sha(raw);return json.loads(raw)
datasets={
 'higher':(load('higher-art-philosophy-source-contracts-context-v3.json'),load('higher-art-philosophy-source-regions-context-v4.json'),load('higher-art-philosophy-filings-and25-source-categories.json')),
 'ordinary':(load('ordinary-art-philosophy-source-contracts-guardians-v2.json'),load('ordinary-art-philosophy-source-regions-guardians-v2.json'),load('ordinary-art-philosophy-filings-and25-source-categories.json'))}
old_hc=load('higher-art-philosophy-source-contracts-v2.json');old_hr=load('higher-art-philosophy-source-regions-corrected.json')
general_ordinary=load('ordinary-general-guidance.json')['generalScheme']['text']
selection={
 ('higher','t8ia'):[('vase-type','type of vase',5),('vase-use','what it was used for',5)],
 ('higher','t8iiia'):[('god','Which god',5),('identifying-evidence','what reveals his identity',5)],
 ('higher','t10ia'):[('aa','aa',3),('c','c',3),('f','f',3),('g','g',3),('k','k',3)],
 ('ordinary','t8ic'):[('a','a',5),('b','b',5),('c','c',5)],
 ('ordinary','t8iiia'):[('hermes','Hermes',5),('dionysos','Dionysos',5)],
 ('ordinary','t10iiia'):[('achilles','Achilles',5),('second-figure','Diomedes (or Odysseus)',5)]}
peers={
 'classical2012-art-philosophy34-independent-20261210/combined34-source-acceptance.json':'4686f13465bf564ba8aed2f13ed6485bdc74669fc7f6b43186def0589b2d49ce',
 'classical2012-ordinary-art-philosophy34-independent-20261210/independent-guardians-successor-acceptance.json':'f6c51a6ced23b0690f2e8f5dcd4530d43b2144607cfc9acf551d25fe9b6450cb'}
for path,h in peers.items():assert sha((B.parent.parent/'serving-review'/path).read_bytes())==h
assert sha((B/'higher-art-philosophy-filings-and25-source-categories.json').read_bytes())==json.loads((B.parent.parent/'serving-review'/next(iter(peers))).read_text())['filingsSha256']
previous_ids=set()
for name in ['higher-existing-shapes13-cards-proposal-scale17-v1.json','ordinary-literature-whole18-cards-proposal-scale17-v2.json','ordinary-history-art-whole31-cards-proposal-scale17-v2.json']:
    previous_ids.update(c['id'] for c in load(name))
assert len(previous_ids)==62
cards=[];filings=[];checks=[]
def material(entries,kind,level):
    code='A' if level=='higher' else 'G'
    out={'kind':'source-illustration' if kind=='picture' else 'source-question','label':{'paper':'PRINTED QUESTION','scheme':'ORIGINAL MARKING GUIDANCE','picture':'PAPER X'}[kind],
      'title':{'paper':'The printed question and necessary context','scheme':'The original marking guidance for this question','picture':'The required original photograph'}[kind],
      'pages':list(dict.fromkeys(e['region']['p'] for e in entries)),
      'regions':[{'p':e['region']['p'],'r':[e['region'][k] for k in ['x0','y0','x1','y1']]} for e in entries],
      'sourceFileid':'LC008'+code+('LP004EV' if kind=='picture' else 'LP000EV'),
      'attribution':'SEC Leaving Certificate Classical Studies 2012 '+level.title()+' Level — © State Examinations Commission.',
      'presentationNote':'The original marking guidance and general instruction for this question.' if kind=='scheme' else 'The original printed material required for this question.'}
    if kind=='scheme':out['documentKind']='scheme'
    if kind=='picture':
        out['displayInline']=True
        credits=list(dict.fromkeys(e.get('publishedCredit','') for e in entries))
        if any(credits):out['attribution']+=' '+' '.join(c for c in credits if c)
    return out
for (level,key),parts in selection.items():
    dc,dr,df=datasets[level]
    c=next(x for x in dc['contracts'] if x['sourceKey']==key)
    regions=next(x for x in dr['tasks'] if x['sourceKey']==key)
    filing=next(x for x in df['filings'] if x['sourceKey']==key)
    assert len(df['categories'])==25 and filing['headings']
    if level=='higher':
        assert c==next(x for x in old_hc['contracts'] if x['sourceKey']==key)
        assert regions==next(x for x in old_hr['tasks'] if x['sourceKey']==key)
    assert not c['additionalContext'] and not c['finiteSelection']
    m=re.fullmatch(r't(\d+)(iv|iii|ii|i)([a-d]?)',key);topic,roman,letter=int(m[1]),m[2],m[3]
    short='hl' if level=='higher' else 'ol';cardid='clas-2012-'+short+'-'+key;assert cardid not in previous_ids
    guide=re.sub(r'^\([a-d]\)\s*','',c['scheme']['text'])
    assert sum(p[2] for p in parts)==c['totalMarks']
    for _,label,_ in parts:assert norm(label) in norm(c['question']['text']+' '+guide)
    general=dc['generalScheme']['text'] if level=='higher' else general_ordinary
    note=general[general.index('In marking a candidate’s work,'):] if level=='higher' else general[general.index('Where a specified number of points are required,'):]
    rows=[{'id':'response','kind':'criterion','verbatim':guide,'marks':c['totalMarks'],'permittedMarks':list(range(c['totalMarks']+1)),
      'contextNote':note,'parts':[{'id':i,'verbatim':label,'marks':marks,'permittedMarks':list(range(marks+1))} for i,label,marks in parts]}]
    card={'id':cardid,'subjectId':'classical-studies','level':level,'year':2012,'section':f'Topic {topic}({roman})','topicId':filing['canonicalTopicId'],
      'conceptId':f'2012-{level}-'+('greek-art' if topic==8 else 'roman-art')+'-'+key,
      'questionRef':f'2012 {short.upper()} Topic {topic}({roman}) Q({letter})','questionText':f'({letter}) '+norm(c['question']['text']),
      'totalMarks':c['totalMarks'],'coversAsks':1,'tariffModel':{'kind':'fixed'},'rows':rows,'sourceMaterial':material(regions['paper'],'paper',level),'additionalSourceMaterials':[]}
    if c['sharedStem']:card['stem']=norm(c['sharedStem']['text'])
    pictures=regions['picture' if level=='higher' else 'paperX'];assert pictures
    card['additionalSourceMaterials']=[material(pictures,'picture',level),material(regions['scheme']+dr['generalScheme'],'scheme',level)]
    cards.append(card);filings.append({'id':cardid,'headings':filing['headings']})
    checks.append({'id':cardid,'sourceRequirements':c['requirements'],'sourceQuestionAndStemExact':True,'schemeWordsAndParagraphsExactExceptLocalPartLabel':True,
      'namedParts':[{'id':i,'sourceLabel':label,'publishedMaximum':marks} for i,label,marks in parts],
      'sourceRegionsAndFiguresExact':True,'generalGuidanceRetained':True,'all25CategoriesBoundTo':df['categories'],
      'modelEligibility':'Candidate only. Verify explicit named identities rather than anonymous allocations; zero/partial/full, each named maximum, alternative second figure and final callback require current-component tests.',
      'controlAccepted':False,'actualUIAccepted':False,'releaseAccepted':False})
assert len(cards)==6 and len({c['id'] for c in cards})==6
assert sum(len(c['rows'][0]['parts']) for c in cards)==16
outputs={'named-six-cards-proposal.json':cards,'named-six-filings-proposal.json':filings}
for name,data in outputs.items():
    p=B/name;assert not p.exists();p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'SIX_SOURCE_BOUND_NAMED_CRITERION_CANDIDATES_NO_IMPORT_OR_RUNTIME_ACCEPTANCE','sourceHead':HEAD,
  'inputBindings':bindings,'independentSourceReceipts':peers,'candidateCount':6,'namedPublishedParts':16,'filingReady':6,'sourceRequirements':checks,
  'outputs':{name:sha((B/name).read_bytes()) for name in outputs},'scriptSha256':sha(pathlib.Path(__file__).read_bytes()),
  'sharedCodeChanged':False,'productImported':False,'runtimeAccepted':False,'remaining':'Independent source-to-proposal comparison, current-model controls and all actual approved UI modes. These candidates do not waive shared2012 published-allocation or source-mask decisions.'}
p=B/'named-six-proposal-assembly.json';assert not p.exists();p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'cards':len(cards),'namedParts':16,'receiptSha256':sha(p.read_bytes()),'outputs':receipt['outputs']}))
