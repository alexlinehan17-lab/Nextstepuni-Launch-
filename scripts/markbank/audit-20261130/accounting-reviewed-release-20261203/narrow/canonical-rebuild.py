import json,subprocess,hashlib,datetime
from pathlib import Path
W=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Accounting-Release-20261203');E=Path(__file__).parent
read=lambda p:json.loads(p.read_text()); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prep=read(E/'preparation.json');base=prep['base'];ids=set(prep['reviewIds'])
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=W,text=True).strip()==base
for x in prep['paths']:assert sha(W/x['path'])==x['sha256']
for label,cmd in [('canonical-accounting',['python3','scripts/markbank/accounting/build.py','--build']),('canonical-priced-rows',['python3','scripts/markbank/authoring/acc_rows.py','--write'])]:
 p=E/(label+'.log')
 with p.open('w')as f:r=subprocess.run(cmd,cwd=W,stdout=f,stderr=subprocess.STDOUT)
 print(label,'exit',r.returncode,flush=True)
 if r.returncode:print(p.read_text()[-6000:]);raise SystemExit(r.returncode)
a=read(W/'components/MarkBank/cards/accounting/authored.json');expected=read(E/'expected-authored.json');assert a==expected,'Canonical authored differs from exact24 plus unchanged1418 main objects'
rows=read(W/'components/MarkBank/cards/accounting/rows.json');er=read(E/'expected-rows.json');assert rows==er,'Canonical row file differs from exact23 plus unchanged remaining main rows'
ba=json.loads(subprocess.check_output(['git','show',base+':components/MarkBank/cards/accounting/authored.json'],cwd=W)); changed=[x['id']for x,y in zip(a['cards'],ba['cards'])if x!=y];assert set(changed)==ids
paths=subprocess.check_output(['git','diff','--name-only','HEAD','--','components/MarkBank/cards/accounting','components/MarkBank/cards/sizes.json','data/examTopics/accounting-task-runtime.json','public/paper-answers','scripts/markbank/accounting','scripts/markbank/authoring/acc_rows.py','scripts/markbank/authored/accounting-rows-residue.json'],cwd=W,text=True).splitlines()
assert 'components/MarkBank/cards/sizes.json'not in paths and 'data/examTopics/accounting-task-runtime.json'not in paths and 'scripts/markbank/authored/accounting-rows-residue.json'not in paths
sidecars=[p for p in paths if p.startswith('public/paper-answers/')];assert len(sidecars)==16,(len(sidecars),sidecars)
for path in sidecars:
 before=json.loads(subprocess.check_output(['git','show',base+':'+path],cwd=W));after=read(W/path);assert len(before['q'])==len(after['q']);assert [x['n']for x in before['q']]==[x['n']for x in after['q']]
 for x,y in zip(before['q'],after['q']):
  if x!=y:assert set(k for k in set(x)|set(y)if x.get(k)!=y.get(k))<={'paperRegion','schemeRegion','region','practiceTask'},(path,x['n'])
r={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_CANONICAL_NARROW24_SOURCE_REBUILD_RUNTIME_TESTS_VISUAL_AND_PEER_PENDING','base':base,'source':prep['source'],'qa':prep['qa'],'canonicalCards':1442,'changedCompleteAuthoredTasks':24,'unchangedCompleteAuthoredTasks':1418,'changedRowTasks':23,'excludedManualRowChanges':124,'generatedSidecarsChanged':sidecars,'allIdsAndOrderPreserved':True,'exact24SourceAuthoredAndRowsMatch':True,'generatedFilesNotHandMerged':True,'paths':[{'path':p,'sha256':sha(W/p)}for p in paths],'preparationSha256':sha(E/'preparation.json'),'logs':[{'path':str(E/(n+'.log')),'sha256':sha(E/(n+'.log'))}for n in ['canonical-accounting','canonical-priced-rows']],'limits':'Not runtime/UI/independent or release acceptance. Full24 approved visual review and independent original-first review remain required.'}
(E/'canonical-rebuild.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'status':r['status'],'changedPaths':len(paths),'sidecars':len(sidecars)}))
