import pathlib,subprocess,shutil,json,datetime
assert shutil.disk_usage('.').free>=8*1024**3
r=pathlib.Path('scripts/markbank/authoring/reviews/classical-corrections-20261130/answer-followup-20261202')
steps=[('build',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/classical-studies.json']),('atlas',['node','scripts/atlas-model/build-ask-topics.mjs','classical-studies']),('showcase',['node','scripts/build-subject-showcase.mjs']),('verify',['node',str(r/'verify.mjs'),'--update-content-hash'])]
for name,cmd in steps:
 with (r/('released-additions-'+name+'.log')).open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 with (r/'released-additions-exits.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'step':name,'exitCode':p.returncode})+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode:print((r/('released-additions-'+name+'.log')).read_text()[-5000:]);raise SystemExit(p.returncode)
