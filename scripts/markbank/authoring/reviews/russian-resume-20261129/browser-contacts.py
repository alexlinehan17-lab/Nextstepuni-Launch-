from pathlib import Path
from PIL import Image, ImageDraw
import json, math
root=Path.cwd()
source=root/"tmp/russian-release/batch-5-browser"
out=source/"contacts"
out.mkdir(exist_ok=True)
r=json.loads((source/"results.json").read_text())
assert len(r["results"])==200 and all(x["ok"] for x in r["results"]), "Browser matrix incomplete"
assert not r["errors"], r["errors"]
groups=[]
for theme in ["light","dark"]:
 rows=[x for x in r["results"] if x["width"]==390 and x["theme"]==theme]
 groups.append((f"phone-{theme}",rows,4,2,390,844,"answer"))
 rows=[x for x in r["results"] if x["width"]==1440 and x["theme"]==theme and x["changedCard"]]
 groups.append((f"desktop-changes-{theme}",rows,2,2,720,450,"answer"))
ids={"ru-2018-ol-la1","ru-2018-hl-se","ru-2017-hl-gw","ru-2016-ol-sd"}
rows=[x for x in r["results"] if x["width"]==390 and x["theme"]=="light" and x["id"] in ids]
groups.append(("source-pages",rows,4,1,390,844,"source"))
for name,rows,cols,nrows,w,h,kind in groups:
 for j in range(0,len(rows),cols*nrows):
  chunk=rows[j:j+cols*nrows]
  page=Image.new("RGB",(cols*w,math.ceil(len(chunk)/cols)*(h+24)),"#e8e8e8")
  draw=ImageDraw.Draw(page)
  for k,row in enumerate(chunk):
   file=source/f'{row["id"]}-{row["width"]}-{row["theme"]}-{kind}.jpg'
   with Image.open(file) as im:
    im=im.resize((w,h))
    x=(k%cols)*w;y=(k//cols)*(h+24)
    draw.text((x+4,y+4),row["id"],fill="black")
    page.paste(im,(x,y+24))
  page.save(out/f"{name}-{j//(cols*nrows)+1:02d}.jpg",quality=80)
print(json.dumps({"contactSheets":len(list(out.glob("*.jpg"))),"browserChecks":len(r["results"])},indent=2))
