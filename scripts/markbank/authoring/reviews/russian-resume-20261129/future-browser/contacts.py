from pathlib import Path
from PIL import Image, ImageDraw, ImageStat
import json, math
root=Path.cwd()
source=root/"tmp/russian-release/future-browser"
out=source/"contacts"
out.mkdir(exist_ok=True)
r=json.loads((source/"results.json").read_text())
assert len(r["results"])==len(r["selected"])*4 and all(x["ok"] for x in r["results"]), "Browser matrix incomplete"
assert not r["errors"], r["errors"]
# Reject empty captures independently of DOM visibility, after the timing fix.
blank_checks=[]
for row in r["results"]:
 for kind in ["question","answer"]:
  file=source/f'{row["id"]}-{row["width"]}-{row["theme"]}-{kind}.jpg'
  with Image.open(file) as im:
   deviation=ImageStat.Stat(im.convert("L")).stddev[0]
  assert deviation>5, f"Blank capture: {file} ({deviation})"
  blank_checks.append({"file":file.name,"luminanceStdDev":round(deviation,2)})
(source/"capture-validation.json").write_text(json.dumps({"checkedCaptures":len(blank_checks),"minimumLuminanceStdDev":min(x["luminanceStdDev"] for x in blank_checks),"blankCaptures":0,"note":"Pixel variation rejects empty frames only; manual layout review is recorded separately."},indent=2)+"\n")
groups=[]
# One original-question view per remaining sitting, including the split and
# shared-allocation cases. The answer matrix below covers every phone sample.
question_ids={"ru-2016-hl-gw","ru-2015-ol-mm-ii","ru-2015-hl-l3-3","ru-2014-ol-la1","ru-2014-hl-ca1","ru-2013-ol-ir1-iii","ru-2013-hl-ca1","ru-2012-ol-ir1-iv-a","ru-2012-hl-la1-ii","ru-2011-ol-ir1-i","ru-2011-hl-c2-2","ru-2010-ol-la1","ru-2010-hl-la1-2-ii"}
for theme in ["light","dark"]:
 for width in [390,1440]:
  rows=[x for x in r["results"] if x["width"]==width and x["theme"]==theme and x["id"] in question_ids]
  assert len(rows)==13
  groups.append((f"questions-{width}-{theme}",rows,4 if width==390 else 2,2,390 if width==390 else 720,844 if width==390 else 450,"question"))
for theme in ["light","dark"]:
 rows=[x for x in r["results"] if x["width"]==390 and x["theme"]==theme]
 groups.append((f"phone-{theme}",rows,4,2,390,844,"answer"))
 rows=[x for x in r["results"] if x["width"]==1440 and x["theme"]==theme and x["changedCard"]]
 groups.append((f"desktop-changes-{theme}",rows,2,2,720,450,"answer"))
ids={"ru-2016-hl-gw","ru-2015-ol-mm-ii","ru-2015-hl-l3-3","ru-2014-ol-la1","ru-2014-hl-ca1","ru-2013-ol-ir1-iii","ru-2013-hl-ca1","ru-2012-ol-ir1-iv-a","ru-2012-hl-la1-ii","ru-2011-ol-ir1-i","ru-2011-hl-c2-2","ru-2010-ol-la1","ru-2010-hl-la1-2-ii"}
rows=[x for x in r["results"] if x["width"]==390 and x["theme"]=="light" and x["id"] in ids and x.get("originalPageRendered")]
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
