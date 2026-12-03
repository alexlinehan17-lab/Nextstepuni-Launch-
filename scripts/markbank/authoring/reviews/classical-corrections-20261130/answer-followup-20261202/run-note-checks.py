from pathlib import Path
import subprocess,shutil,json
r=Path(__file__).parent
if shutil.disk_usage('.').free<8_000_000_000:raise SystemExit('Deferred: less than 8 GB free')
commands=[('note-build',['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/classical-studies.json']),('note-verify',['node',str(r/'verify.mjs')]),('note-generator',['python3',str(r/'verify-generator.py')]),('note-quotes',['python3',str(r/'verify-quotes.py')])]
for name,cmd in commands:
 with (r/(name+'.log')).open('w') as f:process=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 print(name,process.returncode,flush=True)
 with (r/'note-exits.jsonl').open('a') as f:f.write(json.dumps({'step':name,'exitCode':process.returncode})+'\n')
 if process.returncode:print((r/(name+'.log')).read_text()[-4000:]);raise SystemExit(process.returncode)
for level in ['higher','ordinary']:
 p=Path(f'components/MarkBank/cards/classical-studies/{level}.ts');assert p.read_bytes()==subprocess.check_output(['git','show','534a24e3cd67ea1e873d36ab79cd478f42ee8ff0:'+str(p)])
print('All generated runtime bytes remain exact to independently reviewed534a.',flush=True)
