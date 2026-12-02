import fitz,hashlib,json
from pathlib import Path
r=Path(__file__).parent
prior=Path('scripts/markbank/authoring/reviews/classical-points-20261201/pages')
sources=json.loads(Path('scripts/markbank/authoring/reviews/classical-studies-20261130/2026-ol/sources.json').read_text());records=[]
for role,pages in [('paper',range(3,14)),('scheme',range(7,11)),('illustrations',range(1,10))]:
 src=next(s for s in sources if s['role']==role)
 assert hashlib.sha256(Path(src['path']).read_bytes()).hexdigest()==src['sha256']
 with fitz.open(src['path']) as doc:
  for n in pages:
   filename=f'{role}-{n:02}.png';old=prior/filename;target=old if old.exists() else r/filename
   if not old.exists():doc[n-1].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(target)
   records.append({'role':role,'pdfPage':n,'sourcePath':src['path'],'sourceSha256':src['sha256'],'imagePath':str(target),'imageSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'priorInspectedPacket':'classical-points-20261201' if old.exists() else None,'visuallyChecked':old.exists()})
(r/'full-pages.json').write_text(json.dumps(records,indent=2)+'\n')
print('Complete source pages:',len(records),'new renders:',sum(not x['visuallyChecked'] for x in records))
