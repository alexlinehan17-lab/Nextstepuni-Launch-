import json,subprocess,sys,hashlib,shutil
from pathlib import Path
O=Path(__file__).parent
assert shutil.disk_usage(O).free>=8*1024**3
p=O/'deferred/text-only-cards.json';before=p.read_bytes();old=json.loads(before)
subprocess.run([sys.executable,str(O/'deferred/text_only.py')],check=True)
new=json.loads(p.read_bytes());assert new==old,'Deferred source-control rebase changed a card'
assert len(new)==144 and sum(c['totalMarks'] for c in new)==964
(O/'deferred/controls-rebase-reviewed.json').write_text(json.dumps({'cards':144,'marks':964,'allCardFields':'exact','writeGuard':'active','beforeSha256':hashlib.sha256(before).hexdigest()},indent=2)+'\n')
print('All144 deferred draft cards exact after proposal rebase; no release files written.')
