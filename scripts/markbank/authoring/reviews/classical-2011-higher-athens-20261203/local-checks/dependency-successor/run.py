from pathlib import Path
import subprocess,hashlib,json,datetime,shutil
r=Path(__file__).parent;root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Source-Contracts-20261203')
for name,cmd in [('test-types',['env','NODE_OPTIONS=--max-old-space-size=12288','npm','run','typecheck:test']),('lint',['npx','--no-install','eslint','test/classical2011HigherAthens.test.tsx','test/markBankCardPreservation.test.ts'])]:
 assert shutil.disk_usage(root).free>=8*1024**3
 p=r/('union-'+name+'.log');assert not p.exists()
 with p.open('w')as f:code=subprocess.run(cmd,cwd=root,stdout=f,stderr=subprocess.STDOUT).returncode
 with (r/'union-check-exits.jsonl').open('a')as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':code})+'\n')
 print(name,code,flush=True)
 if code:print(p.read_text()[-5000:]);raise SystemExit(code)
