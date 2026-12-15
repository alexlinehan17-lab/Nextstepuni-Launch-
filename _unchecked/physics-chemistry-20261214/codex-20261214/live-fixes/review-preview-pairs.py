"""Prepare readable pairs of actual completed app captures; never auto-accept."""
import hashlib,json
from pathlib import Path
from PIL import Image,ImageDraw
O=Path(__file__).parent;T=O.parents[2]/'tools/card-photos';out=O/'app-review';out.mkdir(exist_ok=True)
head=json.loads((O/'preview-generation/review-commit.json').read_text())['commit']
index_path=out/'pairs.json';index=json.loads(index_path.read_text()) if index_path.exists() else {}
made=[]
for package in ['PCLIVEPREVIEW','PCLIVEPREVIEWDARK']:
 for c in json.loads((T/'samples'/f'{package}.json').read_text())['cards']:
  key=package+'-'+c['card'];dst=out/(key+'.jpg')
  if key in index:continue
  imgs=[];sources=[]
  for size in ['laptop','phone']:
   root=T/'shots'/package/'after/pcfix';log=root/f'{c["card"]}-{size}.log'
   if not log.exists():break
   text=log.read_text()
   if not text.endswith('\nDONE\n'):break
   meta=json.loads(text.splitlines()[0]);assert not meta['flags'],meta
   assert head.startswith(meta['commit'].split()[0]),meta
   p=root/f'{c["card"]}-{size}-question.png';im=Image.open(p).convert('RGB')
   sources.append({'size':size,'image':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'pixels':list(im.size),'logSha256':hashlib.sha256(log.read_bytes()).hexdigest()})
   im=im.resize((im.width//2,im.height//2));imgs.append((size,im))
  if len(imgs)!=2:continue
  sh=Image.new('RGB',(sum(im.width for _,im in imgs)+10,max(im.height for _,im in imgs)+26),(190,190,190));d=ImageDraw.Draw(sh);x=0
  for size,im in imgs:
   d.text((x+4,4),f'{package} {c["card"]} {size}',fill='black');sh.paste(im,(x,26));x+=im.width+10
  sh.save(dst,quality=94)
  index[key]={'card':c['card'],'package':package,'previewCommit':head,'pair':str(dst),'pairSha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'captures':sources,'status':'Awaiting personal visual inspection'}
  made.append(dst.name)
index_path.write_text(json.dumps(index,indent=2)+'\n');print(json.dumps({'newPairs':made,'totalReadyPairs':len(index)}))
