from pathlib import Path
import subprocess,json,hashlib,datetime
r=Path('scripts/markbank/authoring/reviews/classical-corrections-20261130/current-main-20261202');base='c3e0fc3fc7388e3f2dc68ebc4b83bd1fe7ec2bda';main='723187026853809ae985a90e939676ff634baa01'
def run(name,args):
 with (r/(name+'.log')).open('w') as f:p=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT)
 with (r/'exits.jsonl').open('a') as f:f.write(json.dumps({'step':name,'exitCode':p.returncode})+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode:print((r/(name+'.log')).read_text()[-5000:]);raise SystemExit(p.returncode)
run('retry-build',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/classical-studies.json']);assert 'built 516 cards, dropped 0' in (r/'retry-build.log').read_text()
run('retry-atlas',['node','scripts/atlas-model/build-ask-topics.mjs','classical-studies'])
run('retry-showcase',['node','scripts/build-subject-showcase.mjs'])
paths=['scripts/markbank/authored/classical-studies.json','scripts/atlas-model/filings/classical-studies.json','components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','data/atlasModel/classical-studies.json']
hashes={}
for p in paths:
 b=Path(p).read_bytes();assert b==subprocess.check_output(['git','show',base+':'+p]),p;hashes[p]=hashlib.sha256(b).hexdigest()
coverage=json.loads(Path('scripts/markbank/coverage-baseline.json').read_text());previous=json.loads(subprocess.check_output(['git','show',main+':scripts/markbank/coverage-baseline.json']))
for k,v in previous.items():
 if k!='classical-studies':assert coverage[k]==v,k
assert coverage['classical-studies']['cards']==516
source=json.loads(Path(paths[0]).read_text());original=json.loads(subprocess.check_output(['git','show',main+':'+paths[0]]));assert [c['id'] for c in source]==[c['id'] for c in original]
changed=[a['id'] for a,b in zip(source,original) if a!=b];assert len(changed)==28
(r/'integrity.json').write_text(json.dumps({'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceBase':base,'main':main,'all516AuthoredRuntimeAndJoinsByteExact':True,'hashes':hashes,'changedFromMain':changed,'unchangedFullObjectsFromMain':488,'unrelatedCoverageExact':True,'releaseAcceptance':False,'liveVerified':False},indent=2)+'\n')
print('All516 complete objects/order/joins exact;28 repairs and488 unchanged frommain.',flush=True)
run('tests',['npx','--no-install','vitest','run','test/classicalStudiesSourceCorrection.test.tsx','test/classicalAuditExamples.test.tsx','test/classicalAnalyticalScoring.test.tsx','test/classicalStudiesExamTopics.test.ts','test/markBankCardPreservation.test.ts','test/markBankCoverage.test.ts','test/subjectShowcase.test.ts','--maxWorkers=1'])
run('types',['npm','run','typecheck:test'])
run('lint',['npm','run','lint'])
