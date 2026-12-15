import hashlib,json,shutil
from pathlib import Path
import fitz
O=Path(__file__).parent;R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
assert shutil.disk_usage(O).free>=8*1024**3
figs=json.loads((O/'formula-figures-proposed.json').read_text());out=O/'formula-figure-review';out.mkdir(exist_ok=True)
receipt={}
for cid,f in figs.items():
 _,year,level,*_=cid.split('-');src=R/f'paper-trail-corpus/exampapers/{year}/LC023{"A" if level=="hl" else "G"}LP000EV.pdf'
 doc=fitz.open(src);pg=doc[f['page']-1];rect=fitz.Rect(*f['rect'])
 for bounds in f.get('holes',[]):
  h=fitz.Rect(*bounds);assert rect.contains(h) and h.width*h.height<rect.width*rect.height*.25
  pg.draw_rect(h,color=None,fill=(1,1,1),overlay=True)
 im=out/(cid+'.png');pg.get_pixmap(dpi=144,clip=rect).save(im)
 receipt[cid]={'source':str(src),'sourceSha256':hashlib.sha256(src.read_bytes()).hexdigest(),'figure':f,'image':str(im),'imageSha256':hashlib.sha256(im.read_bytes()).hexdigest(),'status':'Visual review owed'}
(out/'receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
print('Rendered two bounded source-figure proposals outside production.')
