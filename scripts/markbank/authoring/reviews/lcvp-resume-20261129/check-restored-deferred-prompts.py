from pathlib import Path
import json,subprocess
R=Path(__file__).resolve().parent
plans=R.parent.parent
for run in json.loads((R/'restored-deferred-prompts-runs.json').read_text()):
 out=R/run['reviewDir']
 with (out/'launcher.log').open('w') as log:
  result=subprocess.run(['python3',str(R/'check-2011-generator.py'),'--plans',str(plans),'--review-dir',run['reviewDir'],'--candidate','candidate.json','--expected-cards',str(run['cards']),'--expected-marks',str(run['marks']),'--paper-bindings','expected-paper-bindings.json','--extra-inputs','generator-extra-inputs.json'],stdout=log,stderr=subprocess.STDOUT)
 report=json.loads((out/'generator-result.json').read_text()) if (out/'generator-result.json').exists() else {'failure':(out/'launcher.log').read_text()}
 print(json.dumps({'year':run['year'],**{k:report.get(k) for k in ['mainPin','success','built','dropped','failure']}}),flush=True)
 assert result.returncode==0,report
