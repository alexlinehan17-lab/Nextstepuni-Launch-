import json,hashlib,fitz
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
SOURCE=ROOT/'scripts/markbank/authoring/reviews/classical-studies-20261130/2025-ol'
specs={'paper':[3,4,9,12,14,15,17],'illustrations':[1,2],'scheme':[6,9,11,12,13,14]}
sources={s['role']:s for s in json.loads((SOURCE/'sources.json').read_text())}
records=[]
for role,pages in specs.items():
 src=sources[role];path=ROOT/src['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==src['sha256']
 doc=fitz.open(path)
 for n in pages:
  out=OUT/f'{role}-{n:02}.png';doc[n-1].get_pixmap(dpi=144).save(out)
  records.append({'role':role,'pdfPage':n,'sourcePath':src['path'],'sourceSha256':src['sha256'],'imagePath':str(out.relative_to(ROOT)),'imageSha256':hashlib.sha256(out.read_bytes()).hexdigest(),'visuallyChecked':False})
(OUT/'full-pages.json').write_text(json.dumps(records,indent=2)+'\n')
print('Rendered',len(records),'original pages; each awaits visual inspection')
