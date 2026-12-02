from pathlib import Path
import subprocess,shutil,json,datetime
assert shutil.disk_usage('.').free>=8*1024**3
r=Path('scripts/markbank/authoring/reviews/classical-2010-higher-temples-20261202')
for name,cmd in [('atlas',['node','scripts/atlas-model/build-ask-topics.mjs','classical-studies']),('verify',['node',str(r/'verify.mjs')]),('reconcile',['python3','scripts/markbank/authoring/reconcile.py','classical-studies','--json',str(r/'measurement.json')])]:
 with (r/(name+'.log')).open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 with (r/'exits.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':p.returncode})+'\n')
 print(name,p.returncode,flush=True);print((r/(name+'.log')).read_text()[-2500:])
 if p.returncode and name!='reconcile':raise SystemExit(p.returncode)

subprocess.run(["python3",str(r/"finish-checks.py")],check=True)
