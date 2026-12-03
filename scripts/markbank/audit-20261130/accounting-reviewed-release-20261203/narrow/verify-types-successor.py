import subprocess,json,hashlib,datetime
from pathlib import Path
W=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Accounting-Release-20261203');E=Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
results=json.loads((E/'failed-successor-checks.json').read_text())[:2]
assert all(x['exitCode']==0 for x in results)
for label,cmd in [('test-types-after-fixtures',['node','--max-old-space-size=12288','./node_modules/typescript/lib/tsc.js','--noEmit','-p','tsconfig.test.json']),('lint',['node','./node_modules/eslint/bin/eslint.js','components/MarkBank/cards/accounting/factory.ts','test/markBankAccounting.test.tsx','--max-warnings','0'])]:
 p=E/(label+'.log')
 with p.open('w')as f:r=subprocess.run(cmd,cwd=W,stdout=f,stderr=subprocess.STDOUT)
 results.append({'name':label,'command':cmd,'exitCode':r.returncode,'logSha256':sha(p)});print(label,'exit',r.returncode,flush=True)
 if r.returncode:print(p.read_text()[-6000:]);(E/'failed-types-successor-checks.json').write_text(json.dumps(results,indent=2)+'\n');raise SystemExit(r.returncode)
(E/'local-checks.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_NARROW_RUNTIME_TESTS_TYPES_LINT_VISUAL_AND_SOURCE_PEER_PENDING','runtimeReceiptSha256':sha(E/'runtime-preservation.json'),'firstRunLogSha256':sha(E/'required-and-accounting-tests.log'),'fixtureCorrectionSha256':sha(E/'checkout-fixture-correction.json'),'testTypeCorrectionSha256':sha(E/'test-type-environment-correction.json'),'uniqueTests':346,'suites':7,'firstRunPassed':341,'deckSuccessorTests':107,'checks':results,'limits':'First run five failures due to sparse checkout fixtures retained. Six initially passing suites plus corrected deck suite107 cover346 unique tests. First test typecheck failed solely missing sparse JSON/dependency fixtures; exact HEAD fixtures and existing functions dependency link restored, no assertions changed. No independent source, complete visual, latest PR CI or release acceptance claim.'},indent=2)+'\n');print('Narrow runtime/local checks PASS',flush=True)
