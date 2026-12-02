import fitz, hashlib, json
from pathlib import Path
r=Path('scripts/markbank/authoring/reviews/classical-responses-20261202')
base=Path('paper-trail-corpus/exampapers/2026')
specs=[
 ('q3c-question','LC008ALP000EV',5,[.09,.36,.91,.395],False,''),
 ('q5b-question','LC008ALP000EV',7,[.09,.585,.91,.61],False,''),
 ('q6b-question','LC008ALP000EV',8,[.09,.315,.91,.338],False,''),
 ('q6c-question','LC008ALP000EV',8,[.09,.39,.91,.413],False,''),
 ('q9b-question','LC008ALP000EV',12,[.09,.55,.91,.59],False,''),
 ('q9-passage','LC008ALP000EV',12,[.09,.09,.91,.19],False,''),
 ('q10-passage','LC008ALP000EV',13,[.09,.09,.91,.215],False,''),
 ('paper-x-p04-images-de','LC008ALP004BV',4,[.09,.115,.91,.86],True,'Images D and E: the complete printed scenes from modern performances of Greek Tragedy.'),
 ('paper-x-p05-image-f','LC008ALP004BV',5,[.09,.13,.91,.74],True,'Image F: the complete printed map showing locations of ancient Greek theatres near the Aegean Sea.'),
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
