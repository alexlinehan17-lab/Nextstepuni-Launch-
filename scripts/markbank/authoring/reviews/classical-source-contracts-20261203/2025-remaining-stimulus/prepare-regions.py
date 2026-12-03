import fitz,json,hashlib,shutil
from pathlib import Path
O=Path(__file__).resolve().parent
assert shutil.disk_usage(O).free>=8*1024**3
sources={x['kind']:x for n in ['source-inputs.json','additional-repair-source-inputs.json'] for x in json.loads((O/n).read_text())}
specs=[
('hl7-question','higher-paper',9,[.09,.09,.92,.88]),
('hl7-maps','higher-images',4,[.07,.05,.95,.94]),
('hl7-guidance','higher-scheme',8,[.09,.56,.92,.78]),
('hl9c-question','higher-paper',12,[.09,.581,.92,.628]),
('hl9c-guidance','higher-scheme',9,[.14,.686,.92,.795]),
('ol3c-question','ordinary-paper',5,[.09,.543,.92,.873]),
('ol3c-guidance','ordinary-scheme',7,[.09,.38,.92,.46]),
('hl10b-common','higher-paper',13,[.09,.09,.92,.115]),
('hl10b-question','higher-paper',13,[.09,.19,.92,.879]),
('hl10b-optional-drawing','higher-paper',14,[.09,.06,.92,.88]),
('hl10b-image-h','higher-images',6,[.07,.06,.94,.58]),
('hl10b-guidance','higher-scheme',9,[.14,.827,.92,.934]),
('ol6-question','ordinary-paper',8,[.09,.09,.92,.875]),
('ol6-maps','ordinary-images',5,[.08,.06,.93,.91]),
('ol6-guidance','ordinary-scheme',8,[.09,.776,.92,.925]),
('ol6-indicative-material','ordinary-scheme',9,[.09,.06,.92,.27]),
('higher-zero','higher-scheme',3,[.30,.35,.91,.38]),
('ordinary-zero','ordinary-scheme',6,[.09,.12,.92,.165])]
regions=[]
for key,kind,page,box in specs:
 source=sources[kind];path=Path(source['path']);assert hashlib.sha256(path.read_bytes()).hexdigest()==source['sha256'];doc=fitz.open(path);p=doc[page-1];rect=fitz.Rect(box[0]*p.rect.width,box[1]*p.rect.height,box[2]*p.rect.width,box[3]*p.rect.height);out=O/(key+'.png');p.get_pixmap(matrix=fitz.Matrix(2,2),clip=rect,alpha=False).save(out)
 regions.append(dict(key=key,kind=kind,pdfPage=page,region=box,sourcePath=str(path),sourceSha256=source['sha256'],imagePath=str(out),imageSha256=hashlib.sha256(out.read_bytes()).hexdigest(),text=p.get_text(clip=rect),actuallyInspected=False))
(O/'regions.json').write_text(json.dumps(regions,indent=2,ensure_ascii=False)+'\n');print('Rendered18 original source regions; actual inspection pending')
