from pathlib import Path
import subprocess,json,datetime,shutil
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-2023-Labels-20261203')
base=Path(__file__).parent
for name,cmd in [('application-types',['env','NODE_OPTIONS=--max-old-space-size=8192','npm','run','typecheck']),('test-types',['env','NODE_OPTIONS=--max-old-space-size=12288','npm','run','typecheck:test']),('lint',['npx','--no-install','eslint','test/classical2011HigherNextBatch.test.tsx','test/markBankCardPreservation.test.ts','--max-warnings','0'])]:
 assert shutil.disk_usage(root).free>=8*1024**3
 with (base/(name+'.log')).open('w') as stream:r=subprocess.run(cmd,cwd=root,stdout=stream,stderr=subprocess.STDOUT)
 with (base/'remaining-exits.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':r.returncode})+'\n')
 print(name,r.returncode,flush=True)
 if r.returncode:print((base/(name+'.log')).read_text()[-5000:]);raise SystemExit(r.returncode)
