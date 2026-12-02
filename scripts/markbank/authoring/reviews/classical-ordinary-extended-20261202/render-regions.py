import fitz,hashlib,json
from pathlib import Path
r=Path('scripts/markbank/authoring/reviews/classical-ordinary-extended-20261202')
sources=json.loads(Path('scripts/markbank/authoring/reviews/classical-studies-20261130/2026-ol/sources.json').read_text())
records=[]
for key,role,n,region in json.loads((r/'region-specs.json').read_text()):
 src=next(s for s in sources if s['role']==role)
 assert hashlib.sha256(Path(src['path']).read_bytes()).hexdigest()==src['sha256']
 target=r/(key+'.png')
 with fitz.open(src['path']) as doc:
  page=doc[n-1];l,t,rr,b=region;clip=fitz.Rect(l*page.rect.width,t*page.rect.height,rr*page.rect.width,b*page.rect.height)
  text=page.get_text(clip=clip);page.get_pixmap(matrix=fitz.Matrix(2,2),clip=clip).save(target)
 records.append({'key':key,'role':role,'sourcePath':src['path'],'sourceSha256':src['sha256'],'pdfPage':n,'region':region,'cropText':text,'reviewPath':str(target),'imageSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'visuallyChecked':False,'attribution':'SEC Leaving Certificate Classical Studies 2026 Ordinary Level — © State Examinations Commission.'})
 print(key,repr(text[:80]),repr(text[-80:]))
(r/'regions.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
