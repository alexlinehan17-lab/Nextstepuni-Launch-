import subprocess,json,sys
from pathlib import Path
r=Path('scripts/markbank/authoring/reviews/classical-reviewed-additions-20261202')
ref=sys.argv[1]; label=sys.argv[2]
steps=[('build',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/classical-studies.json'],[0]),('atlas',['node','scripts/atlas-model/build-ask-topics.mjs','classical-studies'],[0]),('reconcile',['python3','scripts/markbank/authoring/reconcile.py','classical-studies','--baseline','write','--json',str(r/'measurement.json')],[120]),('verify',['node',str(r/'verify.mjs'),'--baseline-ref',ref,'--refresh-preservation-pin'],[0]),('atlas-presence',['env','ATLAS_MISSES_WRITE=1','npx','--no-install','vitest','run','test/atlasModelChecks.test.ts','-t','runs both checks across every subject','--maxWorkers=1'],[0]),('showcase',['node','scripts/build-subject-showcase.mjs'],[0])]
for name,cmd,allowed in steps:
 with (r/(label+'-'+name+'.log')).open('w') as f: out=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 with (r/(label+'-exits.jsonl')).open('a') as f:f.write(json.dumps({'step':name,'exitCode':out.returncode})+'\n')
 print(label,name,out.returncode,flush=True)
 if name=='build':assert 'built 625 cards, dropped 0' in (r/(label+'-'+name+'.log')).read_text()
 if out.returncode not in allowed:
  print((r/(label+'-'+name+'.log')).read_text()[-5000:]);raise SystemExit(1)
