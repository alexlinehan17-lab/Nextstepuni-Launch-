from pathlib import Path
import subprocess,json
r=Path('scripts/markbank/authoring/reviews/classical-reviewed-additions-20261202')
steps=[('final-source-verify',['node',str(r/'verify.mjs'),'--baseline-ref','723187026853809ae985a90e939676ff634baa01']),('japanese-integration-tests',['npx','--no-install','vitest','run','test/markBankCardPreservation.test.ts','test/curriculumRegistry.test.ts','test/classicalStudiesExamTopics.test.ts','test/markBankCoverage.test.ts','test/subjectShowcase.test.ts','test/japaneseAnswerServing.test.ts','--maxWorkers=1'])]
for name,cmd in steps:
 for arg in cmd:
  if arg.startswith('test/'):assert Path(arg).is_file(),arg
 with (r/(name+'.log')).open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 print(name,p.returncode,flush=True)
 with (r/'japanese-integration-checks-exits.jsonl').open('a') as f:f.write(json.dumps({'step':name,'exitCode':p.returncode})+'\n')
 if p.returncode:print((r/(name+'.log')).read_text()[-5000:]);raise SystemExit(p.returncode)
