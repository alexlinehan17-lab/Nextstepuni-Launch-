import hashlib,json,subprocess
from pathlib import Path
r=Path(__file__).parent
report=json.loads((r/'integrity.json').read_text())
for path,digest in report['hashes'].items():
 data=Path(path).read_bytes()
 assert hashlib.sha256(data).hexdigest()==digest,path
 assert data==subprocess.check_output(['git','show',report['base']+':'+path]),path
p='components/landing/subjectShowcase.json'
expected=json.loads(subprocess.check_output(['git','show',report['main']+':'+p],text=True))
next(c for c in expected if c['id']=='classical-studies')['markBankCards']=523
assert json.loads(Path(p).read_text())==expected
print('All 523 Classical records and joins exact; only generated Classical showcase count changes.')
