import json, hashlib, datetime
from pathlib import Path
B=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104');R=B/'serving-review';A=B/'REVIEW/combined-release-20261203';P=A/'owner-live-inputs';O=A/'owner-live'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();read=lambda p:json.loads(Path(p).read_text())
H='607738b5b878050298d5a0c8373d929c03a02c5f';M='db678e832810f2e8ba4e488feb3af84127b40e0b';T='65605384123c3c201fda845f389be993c5a336d1'
peer=read(R/'combined516-independent-live-acceptance-20261203.json');owner=read(O/'acceptance.json');gate=read(A/'production-gate.json');prep=read(P/'preparation-with-route-hashes.json')
assert peer['status']=='PASS_SOURCE_CARRIER_MAIN_PUBLIC_RUNTIME_AND_ROUTES' and peer['main']==M and peer['carrierHead']==H and peer['identicalSourceAndMergeTree']==T
assert owner['status']=='PASS_OWNER_WHOLE_RUNTIME_ROUTES_AND_ORIGINAL_ASSETS' and owner['reviewedHead']==H and owner['mainCommit']==M and owner['entry']==peer['asset']
assert owner['counts']=={'subjects':55,'decks':95,'cards':81679,'failures':0};assert owner['allCompleteCardHashesOrderMetadataMenusAndFilingsExact'];assert owner['publicOwnCardsPerDomain']==37 and owner['originalPdfFilesPerDomain']==42 and owner['musicSolutionFiguresPerDomain']==132
assert gate['status']=='ALL_PRODUCTION_JOBS_SUCCESS' and gate['reviewedHead']==H and gate['mainCommit']==M and gate['mergedTreeEqualsReviewedTree'] and gate['codeQL']=='success';assert set(gate['jobs'])=={'verify-functions','verify-web','deploy-backend','deploy-hosting'} and all(x=='success'for x in gate['jobs'].values());assert sha(A/'production-gate.json')==owner['productionGateSha256']
assert sha(P/'preparation-with-route-hashes.json')==owner['preparationSha256']=='2054a6732b7854c014703dd7823d3c971b3cd1e2e76835c8f77f9a9b9e663c91'
for x in prep['helpers']+prep['inputs']:assert sha(x['path'])==x['sha256']
assert sha(prep['externalLiveModulePath'])==prep['externalLiveModuleSha256'];assert sha(P/'capture-live-with-route-hashes.mjs')=='26eeb8b217697888a14e15ed8e2c1198e37ce67f518dc04ccfeef026f2e5669d'
names=set()
for x in owner['reports']:
 p=Path(x['path']);assert p.parent==O and sha(p)==x['sha256'];names.add(p.name)
assert names=={'all-decks.json','business-inputs-live.json','classical-studies-inputs-live.json','music-inputs-live.json'}
live=read(O/'all-decks.json');plive=read(R/'combined516-live-all-subjects-20261203.json');assert live['main']==plive['main']==peer['asset'] and live['totals']==plive['totals']==owner['counts'];assert live['decks']==plive['decks'] and not live['failures']
source=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Business-Release-20261203/scripts/markbank/audit-20261130/combined-release-20261203/serving-source.json');assert sha(source)==owner['sourceSha256']==prep['sourceSha256']=='1b8386e74df8e0fc9944c3332e478c400d6042bd179200299ce5797173c9cdcc'
expected=read(R/'combined516-expected-source-after520-20261203.json');assert sha(R/'combined516-expected-source-after520-20261203.json')=='c3080f9f46005038830e9ff304ab323aa0533fab4db7e19408e070a64c175d80';src=read(source)
assert len(src['decks'])==len(expected['decks'])==95
for a,b in zip(src['decks'],expected['decks']):
 for k in ['subjectId','level','title','advertisedCount','loadedCount','writtenCount','listeningCount','fallbackMenu','routeHashes','cards']:assert a[k]==b[k],(a['subjectId'],a['level'],k)
routes={};docs={};ownerids=set()
for filename,count,pdfcount in [('business-inputs-live.json',31,40),('classical-studies-inputs-live.json',6,2)]:
 d=read(O/filename);inp=P/filename.replace('-live','');i=read(inp);assert d['status']=='PASS' and d['expectedMain']==peer['asset'] and d['inputSha256']==sha(inp);assert d['cardsPerDomain']==count and d['sourceDocumentsPerDomain']==pdfcount and d['sourceFiguresPerDomain']==0 and len(d['reports'])==2
 assert not ownerids.intersection(i['cardIds']);ownerids.update(i['cardIds'])
 for r in d['reports']:
  assert r['main']==peer['asset'] and len(r['results'])==count and {x['id']for x in r['results']}==set(i['cardIds']) and all(x['ownRowContainsCard']for x in r['results']);assert len(r['documents'])==pdfcount
  routes.setdefault(r['base'],set()).update(x['id']for x in r['results']);dct=docs.setdefault(r['base'],{})
  for x in r['documents']:assert x['storagePath']not in dct;dct[x['storagePath']]=x['sha256']
assert len(ownerids)==37 and len(routes)==len(docs)==2 and all(len(x)==37 for x in routes.values()) and all(len(x)==42 for x in docs.values())
peerids=set();pdocs={}
for label in ['business31','classical2','classical4']:
 d=read(R/f'combined516-live-{label}-public-links-20261203.json')
 for r in d['reports']:
  peerids.update(x['id']for x in r['results']);m=pdocs.setdefault(r['base'],{})
  for x in r['documents']:
   if x['storagePath']in m:assert m[x['storagePath']]==x['sha256']
   m[x['storagePath']]=x['sha256']
assert peerids==ownerids and pdocs==docs
music=read(O/'music-inputs-live.json');pmusic=read(R/'combined516-live-music132-public-figures-20261203.json');assert music['status']=='PASS_PUBLIC_ASSETS_ONLY' and music['expectedMain']==peer['asset'] and music['inputSha256']==sha(P/'music-inputs.json') and music['cardsPerDomain']==132
assert len(music['reports'])==2
for a,b in zip(music['reports'],pmusic['reports']):assert a['base']==b['base'] and a['main']==b['main']==peer['asset'] and a['figures']==b['figures'] and len(a['figures'])==132
files=[R/'combined516-independent-live-acceptance-20261203.json',O/'acceptance.json',O/'all-decks.json',O/'business-inputs-live.json',O/'classical-studies-inputs-live.json',O/'music-inputs-live.json',A/'production-gate.json',P/'preparation-with-route-hashes.json',P/'capture-contract-successor.json',Path(__file__)]
out={'status':'PASS_OWNER_AND_INDEPENDENT_ALL95_PUBLIC_LIVE_GATES','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pr':516,'head':H,'main':M,'tree':T,'asset':peer['asset'],'assetSha256':peer['assetSha256'],'counts':owner['counts'],'all95OwnerAndPeerLiveDeckObjectsExact':True,'all95IndependentAndOwnerSourceRecordsExact':True,'ownRoutesPerDomain':37,'originalPdfFilesPerDomain':42,'musicPngFilesPerDomain':132,'ownerAndPeerPublicAssetHashesExact':True,'evidence':[{'path':str(p),'sha256':sha(p)}for p in files],'limits':'Read-only public runtime/source/route checks; separate retained approved functional/visual reviews. No authenticated/native/savedattempt/playback claim. Source ListeningStudio membership supported by identical whole records and separate prior browser/source tests.','remaining':'Reconcile Classical sixcard author live receipt and release closure; close superseded PRs only under serialized STATUS protocol.'}
p=R/'combined516-owner-peer-live-reconciliation-20261203.json';p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'receiptSha256':sha(p),'asset':out['asset']}))
