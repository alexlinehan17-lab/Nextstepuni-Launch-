import fitz,hashlib,json
from pathlib import Path
r=Path(__file__).parent
sources=json.loads(Path('scripts/markbank/authoring/reviews/classical-studies-20261130/2026-hl/sources.json').read_text())
records=[]
for role,pages in [('paper',[17,18,24]),('scheme',[11,12,13,14])]:
 src=next(s for s in sources if s['role']==role)
 assert hashlib.sha256(Path(src['path']).read_bytes()).hexdigest()==src['sha256']
 with fitz.open(src['path']) as doc:
  for n in pages:
   target=r/f'{role}-{n:02}.png';doc[n-1].get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(target)
   records.append({'role':role,'pdfPage':n,'sourcePath':src['path'],'sourceSha256':src['sha256'],'imagePath':str(target),'imageSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'visuallyChecked':False})
(r/'full-pages.json').write_text(json.dumps(records,indent=2)+'\n')
