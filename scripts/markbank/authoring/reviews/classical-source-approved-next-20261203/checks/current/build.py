import subprocess,shutil,json,datetime,re
from pathlib import Path
root=Path('/Users/alexlinehan/Documents/Nextstepuni-Classical-Release-20261202');o=Path(__file__).parent
assert shutil.disk_usage(root).free>=8*1024**3
steps=[('deck',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/classical-studies.json']),('atlas',['node','scripts/atlas-model/build-ask-topics.mjs','classical-studies']),('showcase',['node','scripts/build-subject-showcase.mjs'])]
for name,cmd in steps:
 p=o/(name+'.log')
 with p.open('w') as stream:r=subprocess.run(cmd,cwd=root,stdout=stream,stderr=subprocess.STDOUT)
 with (o/'check-exits.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':r.returncode})+'\n')
 print(name,r.returncode,flush=True)
 if r.returncode:print(p.read_text()[-6000:]);raise SystemExit(r.returncode)
 if name == 'deck':
  log=p.read_text(); assert re.search(r'dropped[^\n]*\b0\b',log,re.I), 'Compiler must explicitly report dropped0: '+log[-3000:]
 print(p.read_text()[-1200:],flush=True)
