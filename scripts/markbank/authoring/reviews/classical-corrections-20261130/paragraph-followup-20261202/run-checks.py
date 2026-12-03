from pathlib import Path
import subprocess,json,sys
r=Path('scripts/markbank/authoring/reviews/classical-corrections-20261130/paragraph-followup-20261202')
steps=[('build',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/classical-studies.json']),('atlas',['node','scripts/atlas-model/build-ask-topics.mjs','classical-studies']),('showcase',['node','scripts/build-subject-showcase.mjs']),('verify',['node',str(r/'verify.mjs'),'--update-content-hash']),('tests',['npx','--no-install','vitest','run','test/classicalStudiesSourceCorrection.test.tsx','test/classicalAuditExamples.test.tsx','test/classicalAnalyticalScoring.test.tsx','test/classicalStudiesExamTopics.test.ts','test/markBankCardPreservation.test.ts','test/curriculumRegistry.test.ts','test/markBankCoverage.test.ts','test/subjectShowcase.test.ts','--maxWorkers=1']),('types',['npm','run','typecheck:test']),('lint',['npx','--no-install','eslint','test/classicalStudiesSourceCorrection.test.tsx'])]
resume=sys.argv[1] if len(sys.argv)>1 else None
if resume is not None:
 steps=steps[[name for name,_ in steps].index(resume):]
for name,cmd in steps:
 for arg in cmd:
  if arg.startswith('test/'):assert Path(arg).is_file(),arg
 with (r/(name+'.log')).open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 print(name,p.returncode,flush=True)
 with (r/'exits.jsonl').open('a') as f:f.write(json.dumps({'step':name,'exitCode':p.returncode})+'\n')
 if p.returncode:print((r/(name+'.log')).read_text()[-5000:]);raise SystemExit(p.returncode)
 if name=='build':assert 'built 516 cards, dropped 0' in (r/'build.log').read_text()
