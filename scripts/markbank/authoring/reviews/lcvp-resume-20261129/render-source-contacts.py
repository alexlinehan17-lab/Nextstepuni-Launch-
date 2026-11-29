from pathlib import Path
import fitz,json,hashlib,sys
from PIL import Image,ImageDraw
root=Path.cwd(); year=int(sys.argv[1]); kind=sys.argv[2] if len(sys.argv)>2 else 'main'
source_kind='exampapers' if kind=='main' else 'deferredexams'; scheme_kind='markingschemes' if kind=='main' else 'deferredmarkingschemes'
out=root/f'tmp/lcvp-resume-20261129/{year}-{kind}';out.mkdir(parents=True,exist_ok=True)
choices=json.loads(sys.argv[3]) if len(sys.argv)>3 else {'paper':[1,3,9,14,16,20,21,27],'scheme':[9,10,13,15,17]}
manifest=[]
for role,pages in choices.items():
 folder=source_kind if role=='paper' else scheme_kind
 path=root/'paper-trail-corpus'/folder/str(year)/'LC462CLP000EV.pdf';doc=fitz.open(path)
 for start in range(0,len(pages),2):
  selected=pages[start:start+2];sheet=Image.new('RGB',(1600,1160),'#eee');draw=ImageDraw.Draw(sheet)
  for column,pno in enumerate(selected):
   page=doc[pno-1];pix=page.get_pixmap(matrix=fitz.Matrix(1.3,1.3),alpha=False);im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im.thumbnail((790,1115));x=column*800+5
   draw.text((x,8),f'{year} {kind} {role}: PDF page {pno}',fill='black');sheet.paste(im,(x,30))
  f=out/f'{role}-{start//2+1:02d}.jpg';sheet.save(f,quality=85);manifest.append({'file':f.name,'kind':role,'pdfPages':selected,'sourceSha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(out/'contacts.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({'directory':str(out),'sheets':len(manifest)},indent=2))
