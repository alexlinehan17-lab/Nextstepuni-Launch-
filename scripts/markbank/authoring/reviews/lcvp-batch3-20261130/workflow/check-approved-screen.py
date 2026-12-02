"""Check the approved 2016 two/four-mark split in the actual session component."""
from pathlib import Path
import datetime,json,subprocess
root=Path.cwd();folder=root/'scripts/markbank/authoring/reviews/lcvp-batch3-20261130/2016-main'
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='codex/lcvp-batch3-20261130'
out=folder/('screen-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));out.mkdir()
results=[]
for name,command in [
    ('screen',['node','node_modules/vitest/vitest.mjs','run','test/lcvp2016ConfidenceIntegration.test.tsx','--maxWorkers=1','--pool=threads']),
    ('lint',['node','node_modules/eslint/bin/eslint.js','test/lcvp2016ConfidenceIntegration.test.tsx','--max-warnings','0'])]:
    with (out/(name+'.log.txt')).open('w') as f:code=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT).returncode
    results.append({'check':name,'exitCode':code});print(name,code,flush=True)
    if code:print((out/(name+'.log.txt')).read_text()[-5000:],flush=True)
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'directory':out.name,'results':results,'approvedSplit':[2,4],'sharedEvaluationNineMarkFaultStillOpen':True}
(out/'results.json').write_text(json.dumps(report,indent=2)+'\n')
if not any(r['exitCode'] for r in results):(folder/'latest-screen.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(any(r['exitCode'] for r in results))
