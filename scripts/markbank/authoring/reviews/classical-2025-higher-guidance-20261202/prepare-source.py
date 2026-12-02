"""Render exact own-task source regions; inspection is a separate manual step."""
import hashlib,json
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[5]
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'classical-studies-20261130/2025-hl'
sources={x['role']:x for x in json.loads((SRC/'sources.json').read_text())}
specs=[
 ('image-b','illustrations',2,[.095,.115,.82,.455],True,'Image B: the printed structure of Books 10–12 of Homer’s Odyssey.'),
 ('images-c-d','illustrations',3,[.12,.103,.79,.898],True,'Images C and D: both original Roman entertainment images, with their printed labels.'),
 ('image-g','illustrations',5,[.12,.115,.81,.706],True,'Image G: the original Greek vase painting of a young woman leaving gifts at a gravestone.'),
 ('q2c-question','paper',4,[.09,.403,.91,.442],False,''),
 ('q3b-question','paper',5,[.09,.326,.91,.345],False,''),
 ('q3-passage','paper',5,[.09,.091,.91,.254],False,''),
 ('q5a-question','paper',7,[.09,.123,.91,.141],False,''),
 ('q5b-question','paper',7,[.09,.469,.91,.488],False,''),
 ('q8-passages','paper',10,[.09,.091,.92,.629],False,''),
 ('q8b-question','paper',11,[.09,.314,.92,.352],False,''),
 ('q9b-question','paper',12,[.09,.223,.91,.261],False,''),
 ('q2c-scheme','scheme',6,[.145,.546,.90,.663],False,''),
 ('q3b-scheme','scheme',6,[.145,.719,.90,.804],False,''),
 ('q5a-scheme','scheme',7,[.14,.418,.88,.520],False,''),
 ('q5b-scheme','scheme',7,[.14,.548,.91,.649],False,''),
 ('q8b-scheme','scheme',9,[.12,.242,.92,.414],False,''),
 ('q9b-scheme','scheme',9,[.14,.530,.90,.662],False,''),
]
old={x['key']:x for x in json.loads((HERE/'regions.json').read_text())} if (HERE/'regions.json').exists() else {}
records=[]
for key,role,num,region,public,alt in specs:
 src=sources[role];path=ROOT/src['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==src['sha256']
 doc=fitz.open(path);page=doc[num-1];rect=fitz.Rect(region[0]*page.rect.width,region[1]*page.rect.height,region[2]*page.rect.width,region[3]*page.rect.height)
 dest=HERE/(key+'.png');page.get_pixmap(matrix=fitz.Matrix(2,2),clip=rect).save(dest);digest=hashlib.sha256(dest.read_bytes()).hexdigest()
 item={'key':key,'role':role,'pdfPage':num,'region':region,'sourcePath':src['path'],'sourceSha256':src['sha256'],'reviewPath':str(dest.relative_to(ROOT)),'imageSha256':digest,'visuallyChecked':old.get(key,{}).get('imageSha256')==digest and old.get(key,{}).get('visuallyChecked',False)}
 if public:
  web=ROOT/'public/exam-figures/classical-studies/2025/higher'/('guidance-'+key+'.png');web.parent.mkdir(parents=True,exist_ok=True);web.write_bytes(dest.read_bytes());item.update(src='/'+str(web.relative_to(ROOT/'public')),alt=alt,attribution='SEC Leaving Certificate Classical Studies 2025 Higher Level, Paper X — © State Examinations Commission.')
 records.append(item)
(HERE/'regions.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n');print(len(records),'regions rendered; visual inspection recorded separately')
