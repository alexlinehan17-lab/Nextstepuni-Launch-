import json,shutil,subprocess,sys,hashlib,copy
from pathlib import Path
import fitz,cutsnap
O=Path(__file__).parent
assert shutil.disk_usage(O).free>=8*1024**3
props=json.loads((O/'remaining-basic-raw.json').read_text())
for cid,v in props.items():
 for r in v['regions']:
  A=cutsnap.ink(cutsnap.card_path(cid),r[0])
  for i in [2,4]:
   snapped=cutsnap.snap_y(A,r[i],r[1],r[3],reach=.006)
   if snapped is not None:r[i]=snapped
  for hole in r[5] if len(r)>5 else []:
   hole[0]=max(hole[0],r[1]);hole[1]=max(hole[1],r[2]);hole[2]=min(hole[2],r[3]);hole[3]=min(hole[3],r[4])
p=O/'remaining-basic-proposals.json';p.write_text(json.dumps(props,indent=2)+'\n');faults=cutsnap.check(str(p))
subprocess.run([sys.executable,str(O/'draw.py'),'remaining-basic-proposed','--prop',p.name,'--width','700','--maxh','1800'],check=True)
src=Path('/Users/alexlinehan/Documents/Nextstepuni-Filled-Dark-Artwork-20260926/examiner-reports/reference/sec-formulae-and-tables-2014.pdf');assert hashlib.sha256(src.read_bytes()).hexdigest()=='06d778df0c572a406698dfbdfd6e075bdef83118364c2717fd015854203ae3a3'
doc=fitz.open(src);out=O.parent/'live-fixes/formulae-source-pages';out.mkdir(exist_ok=True);receipt=[]
for n in [81,82]:
 im=out/f'physical-{n}.png';assert not im.exists();pg=doc[n-1];pg.get_pixmap(matrix=fitz.Matrix(1.7,1.7),alpha=False).save(im);receipt.append({'physicalPage':n,'printedPage':n-1,'imageSha256':hashlib.sha256(im.read_bytes()).hexdigest(),'text':pg.get_text()})
(out/'render-receipt.json').write_text(json.dumps({'source':str(src),'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'pages':receipt},indent=2,ensure_ascii=False)+'\n')
print('Rendered two previously unavailable reference pages; visual acceptance still required.')
assert faults==0, ('Remaining basic crop boundary faults',faults)
