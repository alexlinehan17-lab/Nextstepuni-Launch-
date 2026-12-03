import pathlib,subprocess,json,hashlib,datetime,shutil,re
root=pathlib.Path('.');out=root/'scripts/markbank/audit-20261130/combined-release-20261203';sha=lambda b:hashlib.sha256(b).hexdigest();athens='37894721286229b67030d0c8714ca5fb57105e65';business='65979e789a1ac25ef560b84886d71999b5baf035';main='fc47f4713c5728a380a7872a43e59a0f5a048636';git=lambda ref,p:subprocess.check_output(['git','show',ref+':'+p])
assert subprocess.check_output(['git','rev-parse','MERGE_HEAD'],text=True).strip()==athens
remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0];assert remote==main
subprocess.run(['git','merge-base','--is-ancestor',main,athens],check=True)
checks=json.loads((out/'local-checks.json').read_text())
for r in checks['results']:
 assert sha((root/r['log']).read_bytes())==r['sha256']
 if r['name']!='test-types':assert r['exitCode']==0
assert (out/'test-types-successor.log').read_bytes()==b''
assert re.search(r'Test Files\s+28 passed', (out/'local-checks/required-and-affected-tests.log').read_text())
assert re.search(r'Tests\s+1327 passed',(out/'local-checks/required-and-affected-tests.log').read_text())
assert 'pass 19' in (out/'local-checks/serving-provenance.log').read_text()
canonical=json.loads((out/'canonical-checks.json').read_text());assert len(canonical['results'])==8
for r in canonical['results']:
 assert r['exitCode']==(120 if r['name']=='classical-baseline' else 0);assert sha((root/r['log']).read_bytes())==r['sha256']
assert re.search(r'built 737 cards, dropped 0',(out/'canonical/classical-deck.log').read_text())
proof=json.loads((out/'runtime-main-fc47/runtime-preservation.json').read_text());assert proof['base']==main and proof['finalMain'];assert proof['total']==81679 and proof['unchangedFullObjects']==81642 and len(proof['changed'])==31 and len(proof['added'])==6
source=json.loads((out/'serving-source.json').read_text());assert len(source['decks'])==95 and len({d['subjectId'] for d in source['decks']})==55 and sum(d['loadedCount'] for d in source['decks'])==81679
for d in source['decks']:
 assert not d['fallbackMenu'] and not d['missingFromMenu'] and not d['missingFromStudio'] and not d['misroutedMenuTopics'],(d['subjectId'],d['level'])
 assert d['loadedCount']==d['advertisedCount']
sourceCards={c['id']:c['hash'] for d in source['decks'] for c in d['cards']};runtime=json.loads((out/'runtime-main-fc47/runtime-after.json').read_text());assert sourceCards=={c['id']:c['sha256'] for d in runtime['decks'] for c in d['cards']}
generated=['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','components/MarkBank/cards/business/higher.ts','components/MarkBank/cards/business/ordinary.ts','components/MarkBank/cards/sizes.json','components/landing/subjectShowcase.json','data/atlasModel/classical-studies.json','data/atlasModel/business.json','data/atlasModel/headings.json','test/fixtures/atlasModelKnownMisses.json','test/fixtures/studyclixModelTopicDifferences.json'];gb=[]
for p in generated:
 b=(root/p).read_bytes();assert b==git(athens,p),p;gb.append({'path':p,'sha256':sha(b),'canonicalRebuildExactReviewedAthens':True})
p='scripts/markbank/coverage-baseline.json';actual=json.loads((root/p).read_text());expected=json.loads(git(athens,p));expected['business']=json.loads(git(business,p))['business'];assert actual==expected
assert json.loads((out/'canonical/classical-measurement.json').read_text())['cards']==737
assert json.loads((out/'canonical/business-measurement.json').read_text())['cards']==2163
gb.append({'path':p,'sha256':sha((root/p).read_bytes()),'canonicalRebuildExactDisjointReviewedCoverageUnion':True})
component=json.loads((out/'component-provenance.json').read_text())
for b in component['bindings']:assert sha((root/b['path']).read_bytes())==b['sha256']
for file in ['/tmp/combined516-canonical-20261203.py','/tmp/combined516-canonical-successor-20261203.py','/tmp/combined516-local-checks-20261203.py','/tmp/combined516-restore-test-figures-20261203.py']:
 shutil.copy2(file,out/pathlib.Path(file).name)
receipt={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_COMBINED_REVIEWED_SOURCE_CANONICAL_RUNTIME_COMPONENTS_AND_LOCAL_CHECKS','releasePr':516,'mainIntegratedOnce':main,'mainIntegrationMethod':'Current main is an exact ancestor of reviewed Athens integration parent378947; merge of that parent brings current main into this carrier. No unrelated design branch. Remote main checked unchanged at finalization.','reviewedAthensParent':athens,'previousBusinessHead':business,'currentCarrierBeforeMergeCommit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'counts':{'decks':95,'subjects':55,'cards':81679,'classical':737,'business':2163,'addedClassical':6,'changedBusiness':31,'unchangedPreviousFullObjects':81642},'allPriorIdsRelativeOrderAndWholeObjectsExceptReviewedBusinessPreserved':True,'tests':{'vitest':1327,'suites':28,'nodeProvenanceTests':19,'appTypes':'PASS8GiB','testTypes':'PASS12GiB after restoring four exact-index sparse JSON fixtures','lint':'PASS'},'generated':gb,'historicalFailures':'Initial sparse-source and figure missing builds rejected by zero-drop guard; source paper alias failure, transient low disk and sparse test fixture failure retained. No rejected compiler output committed.','approvedReviewInheritance':'Exact reviewed Business31, Music132 bindings,518 twoAthens/520fourAthens, published allocations314, guard517 and serving514 patches retained and independently bound.24 frame paths unchanged; no new visual claim.','remaining':['Independent immutable carrier acceptance','All required latest-head CI including approved serving browser review','Serialized production merge after515 owner+peer live','Owner and independent whole runtime/source live verification'],'evidence':[]}
for p in sorted(out.rglob('*')):
 if p.is_file() and p.name!='local-acceptance.json':receipt['evidence'].append({'path':str(p.relative_to(root)),'sha256':sha(p.read_bytes())})
(out/'local-acceptance.json').write_text(json.dumps(receipt,indent=2)+'\n')
subprocess.run(['git','add','-f','--',*generated,'scripts/markbank/coverage-baseline.json',str(out)],check=True)
for p in generated+['scripts/markbank/coverage-baseline.json']:
 assert git('',p)==(root/p).read_bytes(),p
print(json.dumps({'acceptanceSha256':sha((out/'local-acceptance.json').read_bytes()),'generatedIndexExact':len(gb),'evidenceFiles':len(receipt['evidence'])}))
