from pathlib import Path
import json,hashlib,fitz
P=Path(__file__).resolve().parent
for source in json.loads((P/'sources.json').read_text()):
 path=Path(source['path']);assert hashlib.sha256(path.read_bytes()).hexdigest()==source['sha256']
 with fitz.open(path) as doc:
  page=doc[source['page']-1]
  page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(P/(source['label']+'.png'))
  (P/(source['label']+'-native.txt')).write_text(page.get_text())
  (P/(source['label']+'-spans.json')).write_text(json.dumps(page.get_text('dict'),ensure_ascii=False,indent=2)+'\n')
 print(source['label'],source['page'],source['sha256'])
