"""Prepare separately reviewable picture-removal changes; no production writes."""
import copy,json,hashlib
from pathlib import Path
O=Path(__file__).parent;R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
base={c['id']:c for c in json.loads((R/'scripts/markbank/authored/physics-and-chemistry.json').read_text())}
p=O/'unnecessary-picture-candidates.json';candidates=json.loads(p.read_text())
withdraw='pc-2026-ol-q3-a-iii'
if withdraw in candidates:
 old=candidates.pop(withdraw)
 (O/'retained-refraction-angle.json').write_text(json.dumps({'id':withdraw,'withdrawnProposal':old,'decision':'Retain the source refraction diagram: it establishes that the printed30-degree angle is measured to the normal, not the glass face. The text alone says strikes the glass block at an angle and is less precise. Original2026OLpaper4 personally re-viewed.'},indent=2)+'\n')
 p.write_text(json.dumps(candidates,indent=2)+'\n')
textplan=json.loads((O.parent/'live-fixes/reviewed-text-plan.json').read_text())['planned']
keep={
'pc-2025-hl-q11-a-iv':['The ethene collected is passed through a solution of acidified KMnO₄.'],
'pc-2025-hl-q11-a-v':['The ethene collected is passed through a solution of acidified KMnO₄.'],
'pc-2025-hl-q6-b-vi':['Under certain conditions photons cause electrons to be released from the surface of a metal.'],
'pc-2025-hl-q6-b-viii':['a UV photon with a wavelength of 2.54 × 10⁻⁹ m.'],
'pc-2025-ol-q9-b-ii':['Both oxidation and reduction occur during the process of the electrolysis of acidified water.'],
'pc-2026-ol-q4-b-iv':['Some laboratory thermometers contain the liquid metal mercury (Hg).'],
'pc-2026-ol-q3-c-ii':['A converging lens has focal length f of 2 cm. An object u is placed 6 cm in front of the lens.'],
'pc-2026-ol-q3-c-iii':['A converging lens has focal length f of 2 cm. An object u is placed 6 cm in front of the lens.']}
for roman in ['i','ii','iii']:
 keep['pc-2025-ol-q2-b-'+roman]=['an athlete of mass 68 kg taking part in a long jump.','the athlete accelerates from a constant velocity of 6.1 m s⁻¹ to 7.3 m s⁻¹ in 2.0 seconds.']
for cid in ['pc-2026-hl-q3-b-i','pc-2026-ol-q5-b-i']:
 keep[cid]=[textplan[cid]['proposed']['stem'] if cid in textplan else base[cid]['stem']]
plan={}
for cid,evidence in candidates.items():
 before=base[cid];start=copy.deepcopy(textplan[cid]['proposed'] if cid in textplan else before)
 new=copy.deepcopy(start);pieces=keep.get(cid,[])
 for piece in pieces:assert piece in start.get('stem',''),(cid,piece)
 if pieces:new['stem']=' '.join(pieces)
 else:new.pop('stem',None)
 new.pop('sourceMaterial',None)
 for k in ['id','conceptId','rows','totalMarks','year','level']:assert new[k]==before[k],(cid,k)
 assert new['questionText']==start['questionText']
 plan[cid]={'before':before,'proposed':new,'retainedSourceFragments':pieces,'sourceEvidence':evidence,'status':'Prepared only. Lift each fragment reproducibly in the source ledger; rebuild runtime and source attachments, remove only obsolete hand choices, inspect all actual app views before accepting.'}
assert len(plan)==41
(O/'picture-removal-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
print('Prepared41 exact-context picture-removal proposals; retained refraction diagram; immutable IDs/marks/rows preserved.')
