import fitz,hashlib,json
from pathlib import Path
r=Path(__file__).parent
sources=json.loads(Path('scripts/markbank/authoring/reviews/classical-studies-20261130/2026-ol/sources.json').read_text())
specs=json.loads((r/'region-specs.json').read_text());known={x[0] for x in specs}
with fitz.open(next(s['path'] for s in sources if s['role']=='paper')) as doc:
 for task in json.loads((r/'task-specs.json').read_text()):
  key=task['key']+'-question'
  if key not in task['sourceKeys'] or key in known:continue
  page=doc[task['paperPdfPage']-1];rects=page.search_for(' '.join(task['questionText'].split()))
  assert rects,(key,'Exact printed question geometry not found')
  area=rects[0]
  for rect in rects[1:]:area|=rect
  region=[.09,(area.y0-3)/page.rect.height,.93,(area.y1+3)/page.rect.height]
  specs.append([key,'paper',task['paperPdfPage'],region])
records=[]
for key,role,n,region in specs:
 src=next(s for s in sources if s['role']==role)
 assert hashlib.sha256(Path(src['path']).read_bytes()).hexdigest()==src['sha256']
 target=r/(key+'.png')
 with fitz.open(src['path']) as doc:
  page=doc[n-1];l,t,rr,b=region;clip=fitz.Rect(l*page.rect.width,t*page.rect.height,rr*page.rect.width,b*page.rect.height)
  text=page.get_text(clip=clip);page.get_pixmap(matrix=fitz.Matrix(2,2),clip=clip).save(target)
 records.append({'key':key,'role':role,'sourcePath':src['path'],'sourceSha256':src['sha256'],'pdfPage':n,'region':region,'cropText':text,'reviewPath':str(target),'imageSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'visuallyChecked':False,'attribution':'SEC Leaving Certificate Classical Studies 2026 Ordinary Level'+(' Paper X' if role=='illustrations' else '')+' — © State Examinations Commission.'})
 print(key,repr(text[:90]),repr(text[-90:]))
(r/'regions.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
