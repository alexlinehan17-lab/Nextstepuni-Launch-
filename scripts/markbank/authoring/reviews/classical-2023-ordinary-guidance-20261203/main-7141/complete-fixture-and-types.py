import subprocess,shutil,json,datetime
from pathlib import Path
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Ordinary-20261202');o=Path(__file__).parent
steps=[('agricultural-fixture-tests',['npx','--no-install','vitest','run','test/agriculturalScienceBreedsBoundary.test.tsx','--maxWorkers=1']),('application-types',['env','NODE_OPTIONS=--max-old-space-size=8192','npm','run','typecheck']),('test-types',['env','NODE_OPTIONS=--max-old-space-size=12288','npm','run','typecheck:test']),('lint',['npx','--no-install','eslint','test/classical2023OrdinaryGuidance.test.tsx'])]
for name,cmd in steps:
 assert shutil.disk_usage(root).free>=8*1024**3
 p=o/('union-'+name+'.log')
 with p.open('w') as stream:r=subprocess.run(cmd,cwd=root,stdout=stream,stderr=subprocess.STDOUT)
 with (o/'union-check-exits.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':r.returncode})+'\n')
 print(name,r.returncode,flush=True)
 if r.returncode:print(p.read_text()[-7000:]);raise SystemExit(r.returncode)
