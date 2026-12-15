import json,copy,shutil,subprocess,sys,hashlib
from pathlib import Path
import cutsnap
O=Path(__file__).parent
assert shutil.disk_usage(O).free>=8*1024**3
p=O/'critical-proposals.json';old=json.loads(p.read_text());new=copy.deepcopy(old);cid='pc-2026-hl-q9-b';r=new[cid]['regions'][2]
assert r[0]==11;r[1]=round(227/595.219970703125,4);r[3]=round(368/595.219970703125,4)
assert {k for k in old if old[k]!=new[k]}=={cid}
fixed=O/'critical-indicator-fixed.json';fixed.write_text(json.dumps({cid:new[cid]},indent=2)+'\n')
faults=cutsnap.check(str(fixed))
subprocess.run([sys.executable,str(O/'draw.py'),'critical-indicator-fixed','--prop',fixed.name,'--width','700','--maxh','1800'],check=True)
assert faults==0, faults
(O/'critical-indicator-old.json').write_text(json.dumps({cid:old[cid]},indent=2)+'\n')
p.write_text(json.dumps(new,indent=2)+'\n')
(O/'critical-indicator-fix-receipt.json').write_text(json.dumps({'changed':[cid],'unchangedOtherProposals':12,'reason':'PDF table vector right border is365.34pt; previous357pt cropped it. Bounds227..368pt preserve all outer borders.','review':'New single-card rendering awaiting personal review'},indent=2)+'\n')
print('Only indicator table corrected; zero ink faults;12 accepted geometries unchanged.')
