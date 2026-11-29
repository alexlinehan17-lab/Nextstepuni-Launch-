from pathlib import Path
import json,subprocess
plans=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
r=plans/'REVIEW/2026-11-29-lcvp-source-counts'
for year,count,name in [(2010,48,'2010-corrected-generator-check'),(2012,47,'2012-generator-check'),(2013,41,'2013-generator-check')]:
 out=r/name
 with (out/'launcher.log').open('w') as log:
  code=subprocess.run(['python3',str(r/'check-2011-generator.py'),'--plans',str(plans),'--review-dir',name,'--candidate',f'candidate-{count}.json','--expected-cards',str(count),'--expected-marks','210','--paper-bindings','expected-paper-bindings.json'],stdout=log,stderr=subprocess.STDOUT).returncode
 report=json.loads((out/'generator-result.json').read_text()) if (out/'generator-result.json').exists() else {}
 log=(out/'generator.stderr.log').read_text() if (out/'generator.stderr.log').exists() else (out/'launcher.log').read_text()
 print(json.dumps({'year':year,'expectedAsks':count,'exitCode':code,'success':report.get('success'),'main':report.get('mainPin'),'generator':log[:2200]}),flush=True)
 assert code in (0,1), 'Unexpected helper exit'

subprocess.run(["python3",str(r/"ledger-repair-review/reproduce-deferred-ledger.py")],check=True)
