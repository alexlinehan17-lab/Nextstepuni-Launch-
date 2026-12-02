import fitz,hashlib,json
from pathlib import Path
r=Path('scripts/markbank/authoring/reviews/classical-ordinary-extended-20261202')
sources=json.loads(Path('scripts/markbank/authoring/reviews/classical-studies-20261130/2026-ol/sources.json').read_text())
records=[]
for role,ns in [('paper',[15,16,19]),('scheme',[11,12])]:
 src=next(s for s in sources if s['role']==role)
 assert hashlib.sha256(Path(src['path']).read_bytes()).hexdigest()==src['sha256']
 with fitz.open(src['path']) as doc:
  for n in ns:
   target=r/f'{role}-{n:02}.png';doc[n-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(target)
   records.append({'role':role,'pdfPage':n,'sourcePath':src['path'],'sourceSha256':src['sha256'],'imagePath':str(target),'imageSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'visuallyChecked':False})
(r/'full-pages.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
