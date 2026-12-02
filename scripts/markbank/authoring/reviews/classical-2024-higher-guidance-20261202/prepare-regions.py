"""Render exact proposed regions; inspection is a separate manual step."""
from pathlib import Path
import hashlib,json,fitz
ROOT=Path(__file__).resolve().parents[5];OUT=Path(__file__).resolve().parent
sources={s['role']:s for s in json.loads((OUT.parent/'classical-studies-20261130/2024-hl/sources.json').read_text())}
specs=[
 ('q1-intro','paper',3,[.09,.176,.91,.195]),
 ('q1-macedonian-terms','paper',3,[.095,.252,.296,.408]),
 ('q1-roman-terms','paper',3,[.095,.459,.296,.615]),
 ('q1b-question','paper',3,[.09,.633,.91,.650]),
 ('q7-intro','paper',9,[.09,.091,.91,.109]),
 ('q7a-question-grid','paper',9,[.09,.091,.91,.299]),
 ('q9-passage','paper',11,[.09,.091,.91,.248]),
 ('q9b-question','paper',11,[.09,.327,.91,.347]),
 ('images-a-b','illustrations',1,[.12,.424,.775,.912]),
 ('image-i','illustrations',5,[.09,.135,.91,.763]),
 ('q1b-scheme','scheme',6,[.125,.257,.935,.338]),
 ('q7a-scheme','scheme',9,[.060,.409,.936,.440]),
 ('q9b-scheme','scheme',10,[.125,.632,.935,.782]),
]
rows=[]
for key,role,num,region in specs:
 s=sources[role];path=ROOT/s['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==s['sha256']
 with fitz.open(path) as doc:
  page=doc[num-1];rect=fitz.Rect(region[0]*page.rect.width,region[1]*page.rect.height,region[2]*page.rect.width,region[3]*page.rect.height)
  dest=OUT/(key+'.png');page.get_pixmap(dpi=150,clip=rect).save(dest)
 rows.append({'key':key,'role':role,'pdfPage':num,'region':region,'sourcePath':s['path'],'sourceSha256':s['sha256'],'reviewPath':str(dest.relative_to(ROOT)),'imageSha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'visuallyChecked':False})
(OUT/'regions.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Rendered 13 proposed regions; not marked inspected.')
