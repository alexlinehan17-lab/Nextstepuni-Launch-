from pathlib import Path
import subprocess,shutil,json,datetime
assert shutil.disk_usage('.').free>=8*1024**3
r=Path('scripts/markbank/authoring/reviews/classical-corrections-20261130/answer-followup-20261202')
tests=sorted(str(p) for p in Path('test').glob('classical*.test.*'))+['test/markBankCardPreservation.test.ts','test/curriculumRegistry.test.ts','test/markBankDeck.test.ts','test/markBankCoverage.test.ts']
steps=[('tests',['npx','--no-install','vitest','run',*tests,'--maxWorkers=1']),('types',['npm','run','typecheck:test']),('verify',['node',str(r/'verify.mjs')])]
for name,cmd in steps:
 with (r/('released-additions-'+name+'.log')).open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 with (r/'released-additions-exits.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':p.returncode})+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode:print((r/('released-additions-'+name+'.log')).read_text()[-5000:]);raise SystemExit(p.returncode)
