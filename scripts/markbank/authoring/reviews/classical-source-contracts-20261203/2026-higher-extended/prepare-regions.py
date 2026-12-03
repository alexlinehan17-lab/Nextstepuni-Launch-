import fitz,json,hashlib,shutil
from pathlib import Path
O=Path(__file__).resolve().parent
assert shutil.disk_usage(O).free>=8*1024**3
S={x['kind']:x for x in json.loads((O/'source-inputs.json').read_text())}
specs=[('q11b-quotation','paper',17,[.09,.14,.92,.225]),('q11b-question','paper',18,[.09,.066,.92,.26]),('optional-allocation','paper',24,[.09,.065,.92,.09]),('q12-question','paper',24,[.09,.118,.92,.158]),('q13-question','paper',24,[.09,.204,.92,.265]),('q14-question','paper',24,[.09,.31,.92,.35]),('q15-question','paper',24,[.09,.398,.92,.474]),('q16-question','paper',24,[.09,.53,.92,.635]),('allocation-conditions','scheme',12,[.08,.075,.92,.34]),('development','scheme',12,[.08,.343,.92,.63]),('quality','scheme',12,[.08,.63,.92,.91]),('unit-example','scheme',13,[.09,.095,.90,.52]),('combined-descriptors','scheme',14,[.06,.116,.94,.825]),('zero-annotation','scheme',3,[.30,.356,.91,.382])]
regions=[]
for key,role,num,box in specs:
 source=S[role];path=Path(source['path']);assert hashlib.sha256(path.read_bytes()).hexdigest()==source['sha256'];d=fitz.open(path);p=d[num-1];rect=fitz.Rect(box[0]*p.rect.width,box[1]*p.rect.height,box[2]*p.rect.width,box[3]*p.rect.height);out=O/(key+'.png');p.get_pixmap(matrix=fitz.Matrix(2,2),clip=rect,alpha=False).save(out)
 regions.append(dict(key=key,role=role,pdfPage=num,region=box,sourcePath=str(path),sourceSha256=source['sha256'],imagePath=str(out),imageSha256=hashlib.sha256(out.read_bytes()).hexdigest(),text=p.get_text(clip=rect),actuallyInspected=False))
(O/'regions.json').write_text(json.dumps(regions,indent=2,ensure_ascii=False)+'\n');print('Rendered14 original2026source regions; inspection pending')
