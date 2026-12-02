import subprocess,json
from pathlib import Path
r=Path('scripts/markbank/authoring/reviews/classical-2025-higher-guidance-20261202')
steps=[('author',['python3','scripts/markbank/authoring/classical_2025_higher_guidance_20261202.py'],[0]),('build',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/classical-studies.json'],[0]),('atlas',['node','scripts/atlas-model/build-ask-topics.mjs','classical-studies'],[0]),('reconcile',['python3','scripts/markbank/authoring/reconcile.py','classical-studies','--baseline','write','--json',str(r/'measurement.json')],[120]),('verify',['node',str(r/'verify.mjs'),'--refresh-preservation-pin'],[0]),('atlas-presence',['env','ATLAS_MISSES_WRITE=1','npx','--no-install','vitest','run','test/atlasModelChecks.test.ts','-t','runs both checks across every subject','--maxWorkers=1'],[0]),('tests',['npx','--no-install','vitest','run','test/classical2025HigherGuidance.test.ts','test/classical2026Extended.test.ts','test/classical2026SectionA.test.ts','test/classical2026Responses.test.ts','test/classical2026Guidance.test.ts','test/classical2026HigherPoints.test.ts','test/classicalStudiesExamTopics.test.ts','test/markBankCardPreservation.test.ts','test/curriculumRegistry.test.ts','test/markBankCoverage.test.ts','test/atlasModelChecks.test.ts','--maxWorkers=1'],[0]),('showcase',['node','scripts/build-subject-showcase.mjs'],[0]),('showcase-test',['npx','--no-install','vitest','run','test/subjectShowcase.test.ts','--maxWorkers=1'],[0]),('types',['npm','run','typecheck:test'],[0]),('lint',['npm','run','lint'],[0])]
for name,cmd,allowed in steps:
 with (r/(name+'.log')).open('w') as f: out=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 with (r/'exits.jsonl').open('a') as f: f.write(json.dumps({'step':name,'exitCode':out.returncode})+'\n')
 if name == 'build':
  assert 'built 548 cards, dropped 0' in (r/(name+'.log')).read_text(), 'Canonical build must retain every card'
 print(name,out.returncode,flush=True)
 if out.returncode not in allowed:
  print((r/(name+'.log')).read_text()[-5000:]);raise SystemExit(1)
