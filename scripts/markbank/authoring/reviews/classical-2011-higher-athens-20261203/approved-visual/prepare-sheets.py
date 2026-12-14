from pathlib import Path
import json,hashlib,datetime,sys
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).parent
run=root/'run-47158094166';review=root.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior_map={};provenance=[]
font=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',12)
for level in sys.argv[1:] or ['higher']:
 assert level in ['higher'];folder=run/level;target=run/(level+'-visual-manifest.json')
 assert not target.exists(),'Never overwrite actual-view records'
 result=json.loads((folder/'results.json').read_text());assert not result['errors'] and not result['writes'];assert len(result['results'])==({'higher':16}[level])
 assert result['integration']['sourceHead']=='4717ffb877617a077a12c1b315e02462af0077c2'
 unique={};duplicates=[]
 for x in sorted(result['images'],key=lambda x:x['file']):
  assert sha(folder/x['file'])==x['sha256']
  if x['sha256'] in unique:duplicates.append({**x,'identicalTo':unique[x['sha256']]['file']})
  else:unique[x['sha256']]=x
 inherited=[];new=[]
 for h,x in unique.items():
  if h in prior_map:inherited.append({**x,**prior_map[h]})
  else:
   with Image.open(folder/x['file']) as im:w,hgt=im.size
   assert w in [390,1280]
   new.append({**x,'width':w,'height':hgt,'kind':'source' if 'settled-source' in x['file'] else 'card'})
 sheets=[];out=run/(level+'-sheets');out.mkdir(exist_ok=True)
 for width in [390,1280]:
  for kind in ['card','source']:
   items=[x for x in new if x['width']==width and x['kind']==kind];size=4 if width==390 else 2
   for start in range(0,len(items),size):
    batch=items[start:start+size];columns=4 if width==390 else 1;rows=1 if width==390 else len(batch);height=max(x['height'] for x in batch);header=42
    sheet=Image.new('RGB',(columns*width,rows*(height+header)),'#e5e5e5');draw=ImageDraw.Draw(sheet)
    for i,x in enumerate(batch):
     col=i%columns;row=i//columns;y=row*(height+header);name=x['file'];line_size=max(40,width//8)
     for line,words in enumerate([name[j:j+line_size] for j in range(0,len(name),line_size)][:2]):draw.text((col*width+5,y+3+line*16),words,font=font,fill='black')
     with Image.open(folder/name) as image:sheet.paste(image,(col*width,y+header))
    p=out/f'{width}-{kind}-{start//size+1:03}.png';sheet.save(p);sheets.append({'file':str(p),'images':[x['file'] for x in batch],'sha256':sha(p),'nativePixelsNoScaling':True,'actuallyViewed':False})
 manifest={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'run':47158094166,'qaHead':'de32e1621492f23e57984eda695ec60dfb8d2fa1','sourceHead':'4717ffb877617a077a12c1b315e02462af0077c2','level':level,'cases':len(result['results']),'rawImages':len(result['images']),'distinctImages':len(unique),'inheritedManifests':provenance,'inheritedActuallyViewed':inherited,'newDistinct':new,'exactDuplicates':duplicates,'sheets':sheets,'acceptance':'PENDING_ACTUAL_SHEET_INSPECTION'}
 target.write_text(json.dumps(manifest,indent=2)+'\n');print({'level':level,'raw':len(result['images']),'distinct':len(unique),'inherited':len(inherited),'new':len(new),'sheets':len(sheets)})
