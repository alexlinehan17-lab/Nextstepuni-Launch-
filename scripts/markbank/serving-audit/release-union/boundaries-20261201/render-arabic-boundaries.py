import pathlib,json,pymupdf,hashlib,collections
from PIL import Image,ImageDraw,ImageFont
root=pathlib.Path.cwd();folder=root/'scripts/markbank/serving-audit/release-union/boundaries-20261201';data=json.load(open(folder/'arabic-source-boundaries.json'));out=pathlib.Path('/tmp/serving-arabic-boundaries-20261201');out.mkdir(exist_ok=True)
unique=collections.defaultdict(list)
for cid,c in data['cards'].items():
 for r in c['regions']:unique[(c['pdf'],r['p'],tuple(r['r']))].append(cid)
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',19)
images=[];proof=[];docs={}
for ix,((pdf,pno,r),ids) in enumerate(unique.items(),1):
 if pdf not in docs:docs[pdf]=pymupdf.open(root/pdf)
 page=docs[pdf][pno-1];rect=pymupdf.Rect(r[0]*page.rect.width,r[1]*page.rect.height,r[2]*page.rect.width,r[3]*page.rect.height);pix=page.get_pixmap(matrix=pymupdf.Matrix(1.7,1.7),clip=rect)
 image=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);image.thumbnail((1000,1600));label=f'{ix:03} {ids[0]}'+(f' +{len(ids)-1} shared' if len(ids)>1 else '')+f' | PDF {pno}';canvas=Image.new('RGB',(1020,image.height+42),'white');ImageDraw.Draw(canvas).text((10,7),label,fill='black',font=font);canvas.paste(image,(10,38));images.append(canvas)
 path=out/f'region-{ix:03}.png';canvas.save(path);proof.append({'index':ix,'cardIds':ids,'pdf':pdf,'page':pno,'region':r,'image':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
sheets=[];current=Image.new('RGB',(1020,1900),'white');offset=0;number=1;members=[]
for ix,im in enumerate(images,1):
 if offset and offset+im.height>1900:
  path=out/f'sheet-{number:02}.png';current.crop((0,0,1020,offset)).save(path);sheets.append({'file':path.name,'regions':members});number+=1;current=Image.new('RGB',(1020,1900),'white');offset=0;members=[]
 current.paste(im,(0,offset));offset+=im.height+10;members.append(ix)
if members:
 path=out/f'sheet-{number:02}.png';current.crop((0,0,1020,min(offset,1900))).save(path);sheets.append({'file':path.name,'regions':members})
(out/'manifest.json').write_text(json.dumps({'regions':proof,'sheets':sheets},indent=2)+'\n');print(len(proof),'unique regions;',len(sheets),'sheets')
