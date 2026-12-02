import json,re,hashlib,sys
from pathlib import Path
r=Path('scripts/markbank/authoring/reviews/classical-ordinary-guidance-20261202')
s=Path('scripts/markbank/authoring/reviews/classical-studies-20261130/2026-ol')
for filename,digest in json.loads((r/'source-input-pins.json').read_text()).items():
 assert hashlib.sha256((s/filename).read_bytes()).hexdigest()==digest,filename
for source in json.loads((s/'sources.json').read_text()):
 assert hashlib.sha256(Path(source['path']).read_bytes()).hexdigest()==source['sha256'],source['path']
pages={role:json.loads((s/f'{role}-pages.json').read_text()) for role in ['paper','scheme']}
norm=lambda v:' '.join(v.split())
specs=[
 ('q1c',3,7,4,[0,4],'0-3','world-of-heroes',['image-a']),('q1d',3,7,14,[0,6,11,14],'3-0','mythology',[]),
 ('q2a',4,7,10,[0,5,10],'0-4','world-of-heroes',['image-b']),('q2b',4,7,12,[0,6,10,12],'0-4','world-of-heroes',[]),('q2c',4,7,8,[0,2,4,8],'0-4','world-of-heroes',['images-bc']),
 ('q3a',5,8,6,[0,2,4,6],'3-0','mythology',['image-d']),('q3c',5,8,15,[0,3,7,12,15],'3-1','temples',['image-e']),
 ('q4a',6,8,10,[0,5,10],'3-2','funerary-practices',['images-fg']),('q4c',6,8,8,[0,4,8],'3-2','funerary-practices',[]),
 ('q5c',7,8,10,[0,1,5,10],'3-3','philosophy',[]),('q6b',8,9,12,[0,6,10,12],'1-2','greek-drama',[]),('q6c',8,9,8,[0,4,8],'1-2','greek-drama',[]),
 ('q7c',9,9,10,[0,5,10],'1-3','roman-spectacle',['images-jk']),('q7d',9,9,8,[0,1,4,8],'1-3','roman-spectacle',[]),
 ('q8a',10,10,10,[0,2,5,10],'1-3','roman-spectacle',['images-lm']),('q8b',10,10,8,[0,4,8],'1-3','roman-spectacle',[]),('q8c',10,10,12,[0,3,6,9,12],'1-3','roman-spectacle',[]),
 ('q9a',11,10,16,[0,2,6,10,12,16],'2-2','power-and-identity',['image-n','image-o']),('q9b',11,10,14,[0,6,11,14],'2-3','power-and-identity',[]),
 ('q10a',12,10,10,[0,5,10],'2-2','power-and-identity',['q10-passages']),('q10b',12,10,10,[0,1,5,10],'2-4','power-and-identity',[]),('q10c',13,10,10,[0,2,5,10],'2-1','power-and-identity',[]),
]
records=[]
for key,pp,sp,maximum,awards,topic,heading,readers in specs:
 q=int(re.search(r'\d+',key)[0]);part=key[-1];paper=pages['paper'][pp-1]['text']
 text=re.split(rf'(?m)^\s*\({part}\)\s+',paper,maxsplit=1)[1]
 text=re.split(r'(?m)^\s*\([a-d]\)\s+|Leaving Certificate Examination|Section B – Extended Answers',text,maxsplit=1)[0]
 text=re.sub(r'(?m)^\s*[1-4]\.\s*$', '', text).strip()
 if key=='q3a':text=text.split('Name of Roman Goddess',1)[0].strip()
 question=norm(text)
 if key=='q3c':question=question.replace(' • ','\n• ')
 if key=='q9b':
  assert question.startswith('Answer (i) or (ii). (i) ')
  question=question.replace('Answer (i) or (ii). (i) ', 'Answer (i) or (ii).\n(i) ',1).replace(' OR ','\n\nOR\n\n')
 block=re.split(rf'Question\s+{q}\.\s+30 marks',pages['scheme'][sp-1]['text'],maxsplit=1)[1]
 block=re.split(r'\n\s*Question\s+\d+\.',block,maxsplit=1)[0]
 entry=re.split(rf'\({part}\)\s+',block,maxsplit=1)[1]
 entry=re.split(r'\n\s*\([a-d]\)\s+',entry,maxsplit=1)[0]
 lines=[x.strip() for x in entry.splitlines() if x.strip()]
 if lines[-1]==str(sp-2):lines.pop()
 bands=[]
 for line in lines:
  if re.match(r'^\d+ marks?\b|^•',line):bands.append(line)
  else:
   assert bands,(key,line);bands[-1]+=' '+line
 assert re.match(rf'^{maximum} marks\b',bands[0]),(key,bands)
 descriptor=re.sub(r'^\d+ marks[:,]?\s*','',bands[0],count=1)
 stem=None
 if key in ['q1c','q2c','q4a','q7c','q8a','q9a']:
  stem=norm(re.split(r'\(30 marks\)',paper,maxsplit=1)[1].split('(a)',1)[0])
 if key=='q5c':stem='Context from parts (a) and (b):\narguments that Crito makes when trying to convince Socrates to escape from prison.\nreasons why Socrates will not let his friends take him out of prison.'
 if key=='q6c':stem='Context from part (b):\nyour favourite scene from Euripides’ Medea or Sophocles’ Philoctetes.'
 if key=='q10a':
  lead=paper.split('(30 marks)',1)[1].split('(a)',1)[0].strip()
  h1='Extract A: Plutarch, Alexander the Great';h2='Extract B: Plutarch, Julius Caesar';intro,a=lead.split(h1,1);a,b=a.split(h2,1)
  assert intro.count('\uf0fc')==1
  stem='\n\n'.join([norm(intro.replace('\uf0fc','✓')),h1+' ☐',norm(a),h2+' ☐',norm(b)])
 records.append({'key':key,'id':'clas-2026-ol-'+key,'paperPdfPage':pp,'schemePdfPage':sp,'questionText':question,'stem':stem,'totalMarks':maximum,'permittedMarks':awards,'topicId':'classical-studies-'+topic,'heading':'classical-studies-ordinary-'+heading,'sourceKeys':readers or [key+'-question'],'descriptor':descriptor,'publishedEntry':'\n'.join(bands),'bands':bands[1:]})
assert len(records)==22 and sum(x['totalMarks'] for x in records)==225
if '--check' in sys.argv:
 assert json.loads((r/'task-specs.json').read_text())==records
else:
 (r/'task-specs.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print('Prepared',len(records),'source tasks;',sum(x['totalMarks'] for x in records),'marks.')
for x in records:print(x['key'],repr(x['questionText']),repr(x['descriptor']))
