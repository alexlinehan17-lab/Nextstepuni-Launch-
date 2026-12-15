import json,hashlib,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import load_trial
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');OUT=Path(__file__).parent
if shutil.disk_usage(ROOT).free<8*1024**3:raise SystemExit(75)
existing={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'public/exam-figures/physics-and-chemistry/markbank').glob('physics-and-chemistry-2022-hl-deferred-*.png')}
s=load_trial.load().Sitting(2022,'hl',deferred=True)
leaves,missing,bad=s.check_census();assert not s.problems and not missing and not bad,(s.problems,missing,bad)
(OUT/'review-cards-current.json').write_text(json.dumps(s.cards,ensure_ascii=False,indent=2))
(OUT/'review-figures-current.json').write_text(json.dumps(s.figures,ensure_ascii=False,indent=2))
seen={};unchanged=[]
for key,value in s.figures.items():
 p=ROOT/'public'/value['src'].lstrip('/');h=hashlib.sha256(p.read_bytes()).hexdigest()
 if existing.get(p.name)==h:unchanged.append(key);continue
 if h in seen:seen[h][2].append(key)
 else:seen[h]=[key,value,[key]]
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',13)
entries=list(seen.values())
for i in range(0,len(entries),6):
 sheet=Image.new('RGB',(1200,1200),'#ddd');d=ImageDraw.Draw(sheet)
 for j,(key,value,keys) in enumerate(entries[i:i+6]):
  x=(j%2)*600;y=(j//2)*400
  d.text((x+8,y+5),key.replace('physics-and-chemistry-',''),font=font,fill='black')
  d.text((x+8,y+23),f"p{value['sourcePage']} {value['sourceRect']} copies={len(keys)}",font=font,fill='black')
  im=Image.open(ROOT/'public'/value['src'].lstrip('/')).convert('RGB');im.thumbnail((580,350));sheet.paste(im,(x+10,y+45))
 sheet.save(OUT/f'new-crop-review-{i//6+1}.jpg',quality=95)
(OUT/'crop-delta.json').write_text(json.dumps({'unchanged':unchanged,'newOrChanged':entries},ensure_ascii=False,indent=2))
print(len(s.cards),'cards',len(leaves),'covered parts',len(s.figures),'figures',len(unchanged),'unchanged',len(entries),'new/changed unique images')
