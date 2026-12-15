import json
from pathlib import Path
import cutsnap
out=Path(__file__).parent
import shutil,subprocess,sys
assert shutil.disk_usage(out).free>=8*1024**3
props=json.loads((out/'followup-proposals-raw.json').read_text())
for cid,v in props.items():
    for r in v['regions']:
        A=cutsnap.ink(cutsnap.card_path(cid),r[0])
        for i in [2,4]:
            snapped=cutsnap.snap_y(A,r[i],r[1],r[3],reach=.006)
            if snapped is not None:r[i]=snapped
        if len(r)>5:
            for h in r[5]:
                # This hole reaches the bottom and right edges of its parent.
                h[2]=min(h[2],r[3]);h[3]=min(h[3],r[4])
(out/'followup-proposals.json').write_text(json.dumps(props,indent=2,ensure_ascii=False)+'\n')
faults=cutsnap.check(str(out/'followup-proposals.json'))

subprocess.run([sys.executable,str(out/'draw.py'),'followup-proposed','--prop','followup-proposals.json','--width','700','--maxh','1800'],check=True)

assert faults==0, ('Followup proposal ink/bounds faults',faults)
