import fitz, hashlib, json
from pathlib import Path
r=Path('scripts/markbank/authoring/reviews/classical-section-a-20261202')
base=Path('paper-trail-corpus/exampapers/2026')
specs=[
 ('q7-question','LC008ALP000EV',9,[.09,.14,.91,.2],False,''),
 ('q8-passages','LC008ALP000EV',10,[.09,.09,.91,.523],False,''),
 ('q8b-question','LC008ALP000EV',11,[.09,.065,.91,.088],False,''),
]
sources=json.loads(Path('scripts/markbank/authoring/reviews/classical-studies-20261130/2026-hl/sources.json').read_text())
hashes={Path(s['path']).name:s['sha256'] for s in sources if s['role']!='scheme'}
records=[]
for key,fileid,n,region,public,alt in specs:
 src=base/(fileid+'.pdf'); digest=hashlib.sha256(src.read_bytes()).hexdigest(); assert digest==hashes[src.name]
 key='classical-studies-2026-hl-'+key
 target=Path('public/exam-figures/classical-studies')/(key+'.png') if public else r/(key+'.png')
 with fitz.open(src) as pdf:
  p=pdf[n-1]; l,t,rr,b=region;clip=fitz.Rect(l*p.rect.width,t*p.rect.height,rr*p.rect.width,b*p.rect.height)
  text=p.get_text(clip=clip);p.get_pixmap(matrix=fitz.Matrix(2,2),clip=clip).save(target)
 record={'key':key,'sourcePath':str(src),'sourceSha256':digest,'pdfPage':n,'region':region,'cropText':text,'imageSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'visuallyChecked':False,'attribution':'SEC Leaving Certificate Classical Studies 2026 Higher Level'+(' Paper X' if fileid.endswith('004BV') else '')+' — © State Examinations Commission.'}
 if public:record.update(src='/'+str(target).removeprefix('public/'),alt=alt)
 else:record['reviewPath']=str(target)
 records.append(record)
 print(key,repr(text),flush=True)
(r/'regions.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
