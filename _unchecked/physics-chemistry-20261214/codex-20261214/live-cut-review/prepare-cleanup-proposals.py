"""Prepare bounded cuts for already-reviewed furniture findings; OUT only."""
import copy,json,re,sys
from pathlib import Path
import fitz
O=Path(__file__).parent
sys.path.insert(0,str(O));import cutsnap
cut=json.loads((O/'physics-and-chemistry.json').read_text())
section={
'pc-2025-hl-q10-b-iv':24,'pc-2025-ol-q3-a-iii':24,'pc-2025-ol-q3-c-ii':12,
'pc-2025-ol-q4-b-iii':30,'pc-2025-ol-q9-b-iv':42,'pc-2025-ol-q9-b-v':42,
'pc-2026-hl-q3-b-iv':33,'pc-2026-hl-q3-c-iv':21,'pc-2026-hl-q4-c':18,
'pc-2026-hl-q5-b-v':24,'pc-2026-hl-q5-c-iii':21,'pc-2026-hl-q10-b-vii':39,
'pc-2026-ol-q8-a-vi':36}
headers=['pc-2025-ol-q1-j','pc-2025-ol-q7-a','pc-2025-ol-q12-a-i','pc-2025-ol-q12-b-i','pc-2026-hl-q1-m','pc-2026-hl-q6-b-ii','pc-2025-ol-q6-b-ii']
props={}
for cid in list(section)+headers:
 entries=cut['cards'][cid];assert len(entries)==1 and entries[0][0]==0
 regs=copy.deepcopy([cut['cuts'][i] for i in entries[0][1]])
 doc=fitz.open(cutsnap.card_path(cid));new=[];found=0
 for reg in regs:
  page=doc[reg[0]-1];w,h=page.rect.width,page.rect.height
  rect=fitz.Rect(reg[1]*w,reg[2]*h,reg[3]*w,reg[4]*h)
  words=page.get_text('words',clip=rect);txt=' '.join(x[4] for x in words)
  if cid in headers and ('Answer eleven' in txt or 'Answer any two' in txt):
   found+=1
   if cid=='pc-2025-ol-q12-a-i':
    own=[x for x in words if x[4]=='(a)' and x[0]<75]
    assert len(own)==1,(cid,own)
    reg[2]=round((own[0][1]-3)/h,4)
   else:continue
  if cid in section:
   matches=[x for x in words if x[4]=='('+str(section[cid])+')' and x[0]>500]
   for x in matches:
    found+=1
    hole=[max(reg[1],round((x[0]-2)/w,4)),max(reg[2],round((x[1]-2)/h,4)),min(reg[3],round((x[2]+2)/w,4)),min(reg[4],round((x[3]+2)/h,4))]
    if len(reg)==5:reg.append([])
    reg[5].append(hole)
  if cid=='pc-2025-ol-q6-b-ii' and not txt and reg[1]>.7:
   # The personally inspected source photograph of an air fryer is decorative;
   # its context, entire energy/time table and graph task remain in other pieces.
   continue
  new.append(reg)
 assert found==1,(cid,found)
 props[cid]={'regions':new,'why':('Mask only the printed whole-section mark; preserve every question, diagram, label and datum.' if cid in section else 'Remove only exam instructions; keep the own question and all required source data/diagram. The air-fryer photograph is decorative and its full energy/time table remains.')}
assert len(props)==20
(O/'cleanup-proposals-raw.json').write_text(json.dumps(props,indent=2,ensure_ascii=False)+'\n')
print('Prepared20 bounded furniture-cleanup proposals; ink and visual acceptance still required.')
