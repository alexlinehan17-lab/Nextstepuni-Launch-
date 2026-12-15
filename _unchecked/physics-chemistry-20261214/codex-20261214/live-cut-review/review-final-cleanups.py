import json,shutil,subprocess,sys
from pathlib import Path
import cutsnap
O=Path(__file__).parent
assert shutil.disk_usage(O).free>=8*1024**3
props=json.loads((O/'final-cleanups-raw.json').read_text())
for cid,v in props.items():
 for r in v['regions']:
  A=cutsnap.ink(cutsnap.card_path(cid),r[0])
  for i in [2,4]:
   s=cutsnap.snap_y(A,r[i],r[1],r[3],reach=.006)
   if s is not None:r[i]=s
p=O/'final-cleanups-proposals.json';p.write_text(json.dumps(props,indent=2)+'\n')
faults=cutsnap.check(str(p))
subprocess.run([sys.executable,str(O/'draw.py'),'final-cleanups-proposed','--prop',p.name,'--width','700','--maxh','1500'],check=True)
assert faults==0,('Final cleanup boundary faults',faults)
