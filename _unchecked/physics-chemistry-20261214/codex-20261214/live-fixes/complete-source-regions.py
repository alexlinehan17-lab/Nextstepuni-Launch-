"""Prepare five source-bound live context repairs; never write a release file."""
import json,sys,hashlib,copy
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');O=Path(__file__).parent
sys.path.insert(0,str(R/'scripts/markbank/authoring'));import pc_paper
p=pc_paper.Paper(2026,'hl')
def t(*ns):return ' '.join(p.segs[n].text for n in ns)
assert p.segs[574].page==11 and p.segs[710].page==13
assert t(576)=='C₂H₅COOH + NaOH → C₂H₅COONa + H₂O'
assert t(582,583,584)=='16.9 cm³ 16.7 cm³ 16.6 cm³'
assert t(658,659,661,662)=='B C₂H₅OH C HCOOH'
dilution=t(543,544);assert dilution.startswith('Describe how ');dilution=dilution.removeprefix('Describe how ')
context=t(*range(574,585))
ester=t(710)+' '+t(654,655,658,659,661,662,663,664)
path=R/'paper-trail-corpus/exampapers/2026/LC023ALP000EV.pdf';sha=hashlib.sha256(path.read_bytes()).hexdigest()
a={c['id']:c for c in json.loads((R/'scripts/markbank/authored/physics-and-chemistry.json').read_text())}
pth=O/'reviewed-text-plan.json';d=json.loads(pth.read_text());needed=['pc-2026-hl-q9-c-ii','pc-2026-hl-q9-c-iii','pc-2026-hl-q9-c-iv','pc-2026-hl-q9-c-v','pc-2026-hl-q11-d-v'];assert len(needed)==5
receipt={}
for cid in needed:
 old=a[cid];new=copy.deepcopy(old)
 if '-q9-c-' in cid:
  prefix=old.get('stem','').split(t(574,575))[0].strip()
  new['stem']=' '.join(x for x in [prefix,dilution if cid.endswith('-v') else '',context] if x)
  segs=[*range(574,585)]+([543,544] if cid.endswith('-v') else [])
  regions=[[11,85,476,541,613]]+([[11,113,142,406,173]] if cid.endswith('-v') else [])
 else:
  new['stem']=ester
  segs=[710,654,655,658,659,661,662,663,664];regions=[[13,85,612,512,628],[13,446,60,539,126]]
 assert {k for k in set(new)|set(old) if new.get(k)!=old.get(k)}=={'stem'}
 assert all(new[k]==old[k] for k in ['id','conceptId','totalMarks','rows','questionText'])
 source={'document':str(path),'sha256':sha,'segments':segs,'regions':regions,'liftedContext':context if '-q9-c-' in cid else ester,'status':'Original page and exact glyph text reviewed; final ledger/application and captures owed'}
 d['planned'][cid]={'before':old,'proposed':new,'sourceReview':source};receipt[cid]=source
 d['sourceRegionsStillNeeded']=[]
# The sibling naming task needs the same ester context, without the unrelated F conversion lead-in.
cid='pc-2026-hl-q11-d-iv';before=a[cid];proposed=copy.deepcopy(before);proposed['stem']=ester
assert {k for k in set(before)|set(proposed) if before.get(k)!=proposed.get(k)}=={'stem'}
d['planned'][cid]={'before':before,'proposed':proposed}
d['planned']['pc-2026-hl-q11-d-iv']['sourceReview']={'source':receipt['pc-2026-hl-q11-d-v'],'decision':'Own ester context only; remove dangling reference to the earlier F reaction scheme.'}
pth.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
(O/'five-context-source-regions.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print('Prepared five precise source contexts; plan now',len(d['planned']),'changes, no release file written.')
