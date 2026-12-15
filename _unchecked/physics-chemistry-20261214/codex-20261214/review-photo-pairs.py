"""Make readable device pairs only after both source capture jobs are complete."""
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw
T=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/tools/card-photos')
O=Path(__file__).parent/(sys.argv[1]+'-photo-review');O.mkdir(exist_ok=True)
for pkg in sys.argv[2:]:
    for c in json.loads((T/'samples'/f'{pkg}.json').read_text())['cards']:
        dst=O/f'{pkg}-{c["card"]}.jpg'
        if dst.exists():continue
        rows=[]
        for size in ['laptop','phone']:
            root=T/'shots'/pkg/'after'/'pc';log=root/f'{c["card"]}-{size}.log'
            if not log.exists() or 'DONE' not in log.read_text()[-200:]:break
            im=Image.open(root/f'{c["card"]}-{size}-{c["show"]}.png').convert('RGB')
            im=im.resize((im.width//2,im.height//2));rows.append((size,im))
        if len(rows)!=2:continue
        sh=Image.new('RGB',(1690,max(im.height for _,im in rows)+26),(190,190,190))
        d=ImageDraw.Draw(sh);x=0
        for size,im in rows:
            d.text((x+4,4),f'{pkg} {c["card"]} {size} {c["show"]}',fill='black')
            sh.paste(im,(x,26));x+=im.width+10
        sh.save(dst,quality=92);print(dst.name)
