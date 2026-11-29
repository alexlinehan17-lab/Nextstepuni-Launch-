from pathlib import Path
import datetime,json,re,subprocess
root=Path.cwd()
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='codex/russian-batch8-20261129'
out=root/'tmp/russian-release/batch-8-split-checks-20261129'
out.mkdir(parents=True,exist_ok=True)
results=[]
commands=[('focused-tests',['node','node_modules/vitest/vitest.mjs','run','test/russianJointQuestions.test.ts','test/russianVisibleGuidance.test.tsx','test/russian2012ConfidenceReview.test.tsx','--maxWorkers=1','--pool=threads']),('test-types',['npm','run','typecheck:test']),('changed-test-lint',['node','node_modules/eslint/bin/eslint.js','test/russianJointQuestions.test.ts','test/russianVisibleGuidance.test.tsx'])]
for name,command in commands:
 power=subprocess.check_output(['pmset','-g','batt'],text=True)
 charge=re.search(r'(\d+)%',power)
 assert 'AC Power' in power or (charge and int(charge[1])>25),power
 with (out/(name+'.log')).open('w') as log:
  result=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
 results.append({'check':name,'exitCode':result.returncode})
 print(name,result.returncode,flush=True)
 if result.returncode: print((out/(name+'.log')).read_text()[-5000:],flush=True)
(out/'results.json').write_text(json.dumps({'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'results':results,'scope':'Only the approved 2011 split assertions changed; the two old confidence wording failures remain pending the shared scoring fix.'},indent=2)+'\n')
raise SystemExit(any(x['exitCode'] for x in results))
