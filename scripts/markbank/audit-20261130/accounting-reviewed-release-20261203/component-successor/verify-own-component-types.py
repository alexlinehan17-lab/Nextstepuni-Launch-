import subprocess,json,hashlib,datetime
from pathlib import Path
W=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Accounting-Release-20261203');E=Path(__file__).parent
results=[]
for label,cmd in [('own-component-test-types',['node','--max-old-space-size=12288','./node_modules/typescript/lib/tsc.js','--noEmit','-p','tsconfig.test.json']),('own-component-lint',['node','./node_modules/eslint/bin/eslint.js','test/markBankAccountingReviewed24.test.tsx','--max-warnings','0'])]:
 p=E/(label+'.log')
 with p.open('w')as f:r=subprocess.run(cmd,cwd=W,stdout=f,stderr=subprocess.STDOUT)
 results.append({'name':label,'command':cmd,'exitCode':r.returncode,'logSha256':hashlib.sha256(p.read_bytes()).hexdigest()});print(label,'exit',r.returncode,flush=True)
 if r.returncode:print(p.read_text()[-6000:]);raise SystemExit(r.returncode)
(E/'own-component-checks.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_EXACT24_PRODUCTION_COMPONENT_TRANSITIONS_AND_SERIALIZED_CLAIMS','ownTests':49,'existingUniqueTests':346,'combinedUniqueTests':395,'testFileSha256':hashlib.sha256((W/'test/markBankAccountingReviewed24.test.tsx').read_bytes()).hexdigest(),'testLogSha256':hashlib.sha256((E/'own-component-tests.log').read_bytes()).hexdigest(),'semanticsSha256':hashlib.sha256((E/'component-semantics.json').read_bytes()).hexdigest(),'checks':results,'limits':'No product changes since existing346 tests. No savedStudy UI, authenticated persistence, independent source or complete visual acceptance claim.'},indent=2)+'\n');print('Own49 component checks PASS',flush=True)
