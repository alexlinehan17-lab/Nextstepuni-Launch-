"""Prepare source-bound live cut repairs outside the release worktree."""
import copy, json
from pathlib import Path
O=Path(__file__).parent
cut=json.loads((O/'physics-and-chemistry.json').read_text()); props={}
def regs(cid):
 e=cut['cards'][cid]; assert len(e)==1 and e[0][0]==0
 return copy.deepcopy([cut['cuts'][i] for i in e[0][1]])
def box(p,x0,y0,x1,y1):
 return [p,round(x0/595.219970703125,4),round(y0/842,4),round(x1/595.219970703125,4),round(y1/842,4)]
def put(cid,regions,why): props[cid]={'regions':regions,'why':why}
cid='pc-2025-ol-q1-h';rs=regs(cid)
put(cid,[rs[1],box(2,420.5,304,540,365)],'Keep own lens question and full lens/rays, omitting exam header and the following waveform X arrow.')
cid='pc-2025-ol-q3-a-i'
put(cid,[box(4,85,72,158,88),box(4,83,91,312,109)],'Keep the exact underlined term plane mirror and its own definition ask; omit unrelated ray task, diagram and section marks.')
cid='pc-2025-ol-q3-b-ii'
put(cid,[box(4,83,203,351,250),box(4,83,274,360,321),box(4,370,234,540,355)],'Keep full pin/mirror/F/C context, own ray-drawing instruction and complete diagram once; remove preceding task and duplicate mirror slice.')
cid='pc-2025-ol-q5-b-v';rs=regs(cid);assert len(rs)==4
put(cid,rs[1:],'Keep complete circuit with both resistance values and 12 V supply, own combined-resistance ask; remove the unrelated Ohm-law word bank.')
cid='pc-2026-ol-q1-f';rs=regs(cid);assert len(rs)==5
put(cid,rs[3:],'Keep own diffraction question and complete incident wavefront/gap diagram; remove exam instructions and neighbouring tiger photo.')
cid='pc-2026-ol-q5-b-ii';rs=regs(cid);assert len(rs)==3
put(cid,rs[1:],'Keep full charged parallel-plate capacitor lead-in, own field-drawing ask and plate diagram; omit unrelated Coulomb word bank.')
cid='pc-2026-ol-q5-b-iii';rs=regs(cid);assert len(rs)==3
put(cid,[box(6,83,445,418,463)]+rs[1:],'Restore the charged parallel-plate capacitor lead-in and keep own discharge ask/diagram; omit unrelated Coulomb word bank.')
cid='pc-2026-ol-q6-c-i';rs=regs(cid);assert len(rs)==1;rs[0][4]=round(381/842,4)
put(cid,rs,'Keep complete A–H table and all eight candidate terms; remove following kinetic-theory lead-in.')
cid='pc-2026-ol-q8-b-i'
put(cid,[box(10,83,91,541,124),box(10,55,471,542,504),box(10,83,507,395,539)],'Keep own bonding context and LiCl electronegativity ask, restore original booklet-reference line; remove later crystal. Student access to the cited data remains required.')
cid='pc-2026-ol-q8-b-iii';rs=regs(cid)
put(cid,[box(10,83,577,409,595),box(10,83,598,390,644),rs[-1]],'Keep complete own crystal-arrangement lead-in, neighbour-count ask and whole crystal diagram; remove unrelated earlier headings and duplicate question slice.')
cid='pc-2026-ol-q9-a-ii';rs=regs(cid)
put(cid,[box(11,83,56,541,89),rs[-1]],'Keep hydrogen/heated copper-oxide conditions, incomplete printed reaction and own completion ask; omit apparatus used by another task.')
cid='pc-2026-ol-q9-a-iii';rs=regs(cid)
put(cid,[rs[-1]],'Keep only complete steam/magnesium reaction including MgO+X and own identification ask; omit unrelated copper-oxide context and apparatus.')
for roman in ['ii','iii']:
 cid='pc-2026-ol-q10-a-'+roman;rs=regs(cid);assert len(rs)==3
 rs[-1]=box(12,83,98,324,115) if roman=='ii' else box(12,83,118,418,151)
 put(cid,rs,'Keep full hydrochloric-acid label/pictogram and own safety ask; remove duplicate bottle slice and whole-section marks.')
assert len(props)==14
(O/'final-cleanups-raw.json').write_text(json.dumps(props,indent=2,ensure_ascii=False)+'\n')
print('Prepared14 source crop proposals; no release files written.')
