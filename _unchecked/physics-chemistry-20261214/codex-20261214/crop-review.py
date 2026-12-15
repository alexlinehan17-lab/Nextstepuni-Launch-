import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
OUT=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214')
sys.path.insert(0,str(ROOT/'scripts/markbank/authoring'))
from pc_all import Sitting
year,level=int(sys.argv[1]),sys.argv[2];s=Sitting(year,level)
(OUT/f'{year}-{level}-review-cards.json').write_text(json.dumps(s.cards,ensure_ascii=False,indent=2))
(OUT/f'{year}-{level}-review-figures.json').write_text(json.dumps(s.figures,ensure_ascii=False,indent=2))
seen={}
for key,value in s.figures.items():
 p=ROOT/'public'/value['src'].lstrip('/'); h=hashlib.sha256(p.read_bytes()).hexdigest()
 if h in seen: seen[h][2].append(key)
 else: seen[h]=[key,value,[key]]
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',13)
entries=list(seen.values())
for i in range(0,len(entries),6):
 sheet=Image.new('RGB',(1200,1200),'#ddd'); d=ImageDraw.Draw(sheet)
 for j,(key,value,keys) in enumerate(entries[i:i+6]):
  x=(j%2)*600;y=(j//2)*400
  d.text((x+8,y+5),key.replace('physics-and-chemistry-',''),font=font,fill='black')
  d.text((x+8,y+23),f"p{value['sourcePage']} {value['sourceRect']} copies={len(keys)}",font=font,fill='black')
  im=Image.open(ROOT/'public'/value['src'].lstrip('/')).convert('RGB');im.thumbnail((580,350))
  sheet.paste(im,(x+10,y+45))
 sheet.save(OUT/f'{year}-{level}-crop-review-{i//6+1}.jpg',quality=95)
print(year,level,len(s.cards),'cards',len(s.figures),'figures',len(entries),'unique',s.problems)
