from pathlib import Path
import subprocess,shutil,json,datetime,os
assert shutil.disk_usage('.').free>=8*1024**3
r=Path('scripts/markbank/authoring/reviews/classical-2010-higher-temples-20261202')
m=json.loads((r/'measurement.json').read_text());assert m['cards']==631 and not m['orphans'] and not m['unparsed']
steps=[('baseline',['python3','scripts/markbank/authoring/reconcile.py','classical-studies','--baseline','write','--json',str(r/'measurement.json')],[120]),('pins',['node',str(r/'verify.mjs'),'--refresh-preservation-pin','--final'],[0]),('atlas-presence',['env','ATLAS_MISSES_WRITE=1','npx','--no-install','vitest','run','test/atlasModelChecks.test.ts','-t','runs both checks across every subject','--maxWorkers=1'],[0]),('showcase',['node','scripts/build-subject-showcase.mjs'],[0]),('tests',['npx','--no-install','vitest','run','test/markBankCardPreservation.test.ts','test/curriculumRegistry.test.ts','test/markBankDeck.test.ts','test/markBankCoverage.test.ts','test/subjectShowcase.test.ts','test/classical2010Temples.test.tsx','test/markBankSourceMaterialReader.test.tsx','test/markBankSourceDocument.test.ts','test/markBankAssessmentStates.test.tsx','--maxWorkers=1'],[0]),('types',['npm','run','typecheck:test'],[0]),('lint',['npx','--no-install','eslint','test/classical2010Temples.test.tsx'],[0]),('final-integrity',['node',str(r/'verify.mjs'),'--final'],[0])]
for name,cmd,allowed in steps:
 with (r/(name+'.log')).open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 with (r/'exits.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':p.returncode})+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode not in allowed:print((r/(name+'.log')).read_text()[-6000:]);raise SystemExit(p.returncode)
