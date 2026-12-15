"""Snap, boundary-check and render the manually selected cuts through heavy.sh."""
import json,shutil,subprocess,sys
from pathlib import Path
import cutsnap
out=Path(__file__).parent
if shutil.disk_usage(out).free<8*1024**3:raise SystemExit(75)
props=json.loads((out/'proposals-raw.json').read_text())
for cid,v in props.items():
    for r in v['regions']:
        A=cutsnap.ink(cutsnap.card_path(cid),r[0])
        for i in [2,4]:
            snapped=cutsnap.snap_y(A,r[i],r[1],r[3],reach=.004)
            if snapped is not None:r[i]=snapped
        if len(r)>5:
            for h in r[5]:h[0]=max(h[0],r[1]);h[1]=max(h[1],r[2]);h[2]=min(h[2],r[3]);h[3]=min(h[3],r[4])
(out/'proposals.json').write_text(json.dumps(props,indent=2,ensure_ascii=False)+'\n')
assert cutsnap.check(str(out/'proposals.json')) == 0, 'Unresolved ink-boundary fault'
subprocess.run([sys.executable,str(out/'draw.py'),'proposed','--prop','proposals.json','--width','700','--maxh','1500'],check=True)
