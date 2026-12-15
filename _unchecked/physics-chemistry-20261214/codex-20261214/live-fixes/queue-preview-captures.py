"""One short FIFO heavy job per eight-card group; other lanes can run between groups."""
import json,shutil,subprocess,hashlib
from pathlib import Path
O=Path(__file__).parent;LANES=O.parents[2]
assert (O/'preview-generation/review-commit.json').exists()
chunks=json.loads((O/'preview-generation/capture-chunks.json').read_text())
wrapper=(O/'capture-isolated-preview.sh').read_bytes()
frozen=O/'preview-generation'/('capture-wrapper-'+hashlib.sha256(wrapper).hexdigest()[:16]+'.sh')
if frozen.exists():assert frozen.read_bytes()==wrapper
else:frozen.write_bytes(wrapper)
subprocess.run(['bash','-n',str(frozen)],check=True)
for i,ids in enumerate(chunks):
 assert shutil.disk_usage(O).free>=8*1024**3
 marker=O/'preview-generation'/f'capture-group-{i:02}.done.json'
 if marker.exists():continue
 print('Queued capture group',i+1,'of',len(chunks),len(ids),'cards',flush=True)
 log=O/'preview-generation'/f'capture-group-{i:02}.log'
 with log.open('a') as f:subprocess.run(['bash',str(LANES/'tools/heavy.sh'),'bash',str(frozen),str(i)],stdout=f,stderr=subprocess.STDOUT,check=True)
 for package in ['PCLIVEPREVIEW','PCLIVEPREVIEWDARK']:
  for cid in ids:
   for size in ['laptop','phone']:
    p=LANES/'tools/card-photos/shots'/package/'after/pcfix'/f'{cid}-{size}.log'
    text=p.read_text();head=json.loads(text.splitlines()[0])
    assert text.endswith('\nDONE\n') and not head['flags'],(package,cid,size,head)
 marker.write_text(json.dumps({'group':i,'cards':ids,'status':'Capture command completed; personal visual acceptance still required'},indent=2)+'\n')
 print('Captured group',i+1,flush=True)
