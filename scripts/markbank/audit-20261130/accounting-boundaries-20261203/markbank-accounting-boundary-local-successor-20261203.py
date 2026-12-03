import json,subprocess,hashlib,time
from datetime import datetime,timezone
from pathlib import Path
repo=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Audit-Fixes-20261130')
out=repo/'scripts/markbank/audit-20261130/accounting-boundaries-20261203/local-checks-successor';out.mkdir(exist_ok=True)
commands=[
 ('accounting-atlas-contract',['node','--max-old-space-size=6144','node_modules/vitest/vitest.mjs','run','test/markBankAccounting.test.tsx','--maxWorkers=1']),
 ('test-types',['node','--max-old-space-size=12288','node_modules/typescript/bin/tsc','--noEmit','-p','tsconfig.test.json']),
 ('lint',['node','node_modules/eslint/bin/eslint.js','components/MarkBank/cards/accounting/factory.ts','test/markBankAccounting.test.tsx','--max-warnings','0']),
]
results=[]
for name,cmd in commands:
 p=out/(name+'.log');start=time.time();result=subprocess.run(cmd,cwd=repo,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.write_bytes(result.stdout)
 results.append({'name':name,'command':cmd,'exitCode':result.returncode,'seconds':round(time.time()-start,2),'log':str(p.relative_to(repo)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 (out.parent/'local-checks-successor.json').write_text(json.dumps({'at':datetime.now(timezone.utc).isoformat(),'results':results},indent=2)+'\n')
 print(name,result.returncode,round(time.time()-start,2),flush=True)
 if result.returncode:print(result.stdout.decode()[-8000:],flush=True)
raise SystemExit(any(x['exitCode'] for x in results))
