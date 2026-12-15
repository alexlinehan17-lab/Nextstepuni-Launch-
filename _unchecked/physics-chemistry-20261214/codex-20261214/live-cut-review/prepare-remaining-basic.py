import json,copy,fitz,sys
from pathlib import Path
O=Path(__file__).parent;sys.path.insert(0,str(O));import cutsnap
cut=json.loads((O/'physics-and-chemistry.json').read_text());props={}
def regs(cid):
 e=cut['cards'][cid];assert len(e)==1 and e[0][0]==0
 return copy.deepcopy([cut['cuts'][i] for i in e[0][1]])
def region(p,x0,y0,x1,y1):return [p,round(x0/595.219970703125,4),round(y0/842,4),round(x1/595.219970703125,4),round(y1/842,4)]
for cid in ['pc-2025-hl-q6-b-i','pc-2025-hl-q6-b-iv','pc-2026-ol-q12-a-iii']:
 rs=regs(cid);doc=fitz.open(cutsnap.card_path(cid));new=[]
 for r in rs:
  pg=doc[r[0]-1];w,h=pg.rect.width,pg.rect.height;words=pg.get_text('words',clip=fitz.Rect(r[1]*w,r[2]*h,r[3]*w,r[4]*h));t=' '.join(x[4] for x in words)
  if 'Answer any two' in t:
   if cid.endswith('q12-a-iii'):
    own=[x for x in words if x[4]=='(a)' and x[0]<75];assert len(own)==1;r[2]=round((own[0][1]-3)/h,4)
   else:continue
  new.append(r)
 props[cid]={'regions':new,'why':'Remove only examination choice instructions; retain complete spectrum or gas-collection setup and this own question.'}
cid='pc-2026-ol-q3-a-iii';rs=regs(cid);doc=fitz.open(cutsnap.card_path(cid));found=0
for r in rs:
 pg=doc[r[0]-1];w,h=pg.rect.width,pg.rect.height
 for x in pg.get_text('words',clip=fitz.Rect(r[1]*w,r[2]*h,r[3]*w,r[4]*h)):
  if x[4]=='(24)' and x[0]>500:
   found+=1
   if len(r)==5:r.append([])
   r[5].append([round((x[0]-2)/w,4),round((x[1]-2)/h,4),min(r[3],round((x[2]+2)/w,4)),min(r[4],round((x[3]+2)/h,4))])
assert found==1
props[cid]={'regions':rs,'why':'Retain the refraction diagram establishing the30-degree angle to the normal and all given angle data; mask only whole-section24marks.'}
cid='pc-2025-hl-q11-b-iii';rs=regs(cid);rs.insert(-1,region(13,140.5,514,492,533));props[cid]={'regions':rs,'why':'Retain the reaction scheme and exact source fragment identifying structures of molecules A and B, showing all atoms/bonds; remove only prior Draw instruction, then own functional-group labelling ask.'}
cid='pc-2026-hl-q10-b-v';rs=regs(cid);rs.insert(-1,region(12,111,401,318,419));props[cid]={'regions':rs,'why':'Retain the purification apparatus and own cathode reaction, adding the source copper(II)sulfate electrolyte fragment needed to identify the reacting ions.'}
assert len(props)==6
(O/'remaining-basic-raw.json').write_text(json.dumps(props,indent=2,ensure_ascii=False)+'\n')
(O/'unchanged-retained-review.json').write_text(json.dumps({'pc-2026-hl-q10-b-iv':'Existing printed stack already has complete purification setup and own electrode/cathode task. Retain unchanged.','pc-2026-hl-q10-b-vi':'Existing printed stack already has full silver/gold impurity statement and own question plus purification apparatus. Retain unchanged; removal proposal withdrawn earlier.'},indent=2)+'\n')
print('Prepared6 further source proposals and2 unchanged retained-picture verdicts.')
