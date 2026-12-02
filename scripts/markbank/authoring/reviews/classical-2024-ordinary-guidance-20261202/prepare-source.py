"""Reproduce original pages for the 2024 Ordinary source reviews."""
from pathlib import Path
import hashlib,json,fitz
ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
sources=json.loads((OUT.parent/'classical-studies-20261130/2024-ol/sources.json').read_text())
needed={'paper':[3,4,6,7,8,11,12,13,16,17,18,21],'illustrations':[1,2,3,4],'scheme':[3,6,7,8,9,10,11,12]}
records=[]
for src in sources:
 path=ROOT/src['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==src['sha256']
 with fitz.open(path) as doc:
  for n in needed[src['role']]:
   dest=OUT/f"{src['role']}-{n:02}.png";doc[n-1].get_pixmap(dpi=120).save(dest)
   records.append({'role':src['role'],'pdfPage':n,'sourcePath':src['path'],'sourceSha256':src['sha256'],'reviewPath':str(dest.relative_to(ROOT)),'imageSha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'visuallyChecked':False})
(OUT/'full-pages.json').write_text(json.dumps(records,indent=2)+'\n')
print('Rendered 24 original pages; none marked inspected by the renderer.')
