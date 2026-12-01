import pathlib,json,pymupdf,hashlib,collections
from PIL import Image,ImageDraw,ImageFont
root=pathlib.Path.cwd();data=json.load(open(str(pathlib.Path(__file__).resolve().parent/'russian-source-boundaries.json')));out=pathlib.Path('/tmp/serving-russian-boundaries-20261201');out.mkdir(exist_ok=True)
unique=collections.defaultdict(list)
for cid,c in data['cards'].items():
 for binding in ([c['after']] if 'after' in c else []):
  for r in binding['regions']:
   if cid not in unique[(c['pdf'],r['p'],tuple(r['r']))]:unique[(c['pdf'],r['p'],tuple(r['r']))].append(cid)
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',19);images=[];proof=[];docs={}
for ix,((pdf,pno,r),ids) in enumerate(unique.items(),1):
 if pdf not in docs:docs[pdf]=pymupdf.open(root/pdf)
 page=docs[pdf][pno-1];rect=pymupdf.Rect(r[0]*page.rect.width,r[1]*page.rect.height,r[2]*page.rect.width,r[3]*page.rect.height);pix=page.get_pixmap(matrix=pymupdf.Matrix(1.7,1.7),clip=rect)
 im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im.thumbnail((1000,1600))
 # Review sheet omits only >70px all-white runs to keep original text legible;
 # regions in the app remain the original contiguous, unaltered PDF crops.
 gray=im.convert('L');ys=[];last=-1;segments=[]
 for y in range(im.height):
  row=gray.crop((0,y,gray.width,y+1));hist=row.histogram();ink=sum(hist[:220])
  if 15<ink<gray.width*.6:ys.append(y)
 if ys and not any(pymupdf.Rect(im['bbox']).intersects(rect) for im in page.get_image_info()):
  start=prev=ys[0]
  for y in ys[1:]:
   if y-prev>24:segments.append((max(0,start-5),min(im.height,prev+6)));start=y
   prev=y
  segments.append((max(0,start-5),min(im.height,prev+6)))
  compressed=Image.new('RGB',(im.width,sum(b-a for a,b in segments)+14*(len(segments)-1)),'white');off=0
  for a,b in segments:compressed.paste(im.crop((0,a,im.width,b)),(0,off));off+=b-a+14
  im=compressed
 label=f'{ix:03} {ids[0]}'+(f' +{len(ids)-1}' if len(ids)>1 else '')+f' | PDF {pno}';canvas=Image.new('RGB',(1020,im.height+42),'white');ImageDraw.Draw(canvas).text((10,7),label,fill='black',font=font);canvas.paste(im,(10,38));images.append(canvas)
 path=out/f'region-{ix:03}.png';canvas.save(path);proof.append({'index':ix,'cardIds':ids,'pdf':pdf,'page':pno,'region':r,'image':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'reviewOnlyWhiteGapCompaction':True})
sheets=[];current=Image.new('RGB',(1020,1900),'white');offset=0;number=1;members=[]
for ix,im in enumerate(images,1):
 if offset and offset+im.height>1900:
  path=out/f'sheet-{number:03}.png';current.crop((0,0,1020,offset)).save(path);sheets.append({'file':path.name,'regions':members});number+=1;current=Image.new('RGB',(1020,1900),'white');offset=0;members=[]
 current.paste(im,(0,offset));offset+=im.height+10;members.append(ix)
if members:
 path=out/f'sheet-{number:03}.png';current.crop((0,0,1020,min(offset,1900))).save(path);sheets.append({'file':path.name,'regions':members})
(out/'manifest.json').write_text(json.dumps({'regions':proof,'sheets':sheets},indent=2)+'\n');print(len(proof),'unique regions;',len(sheets),'sheets')
