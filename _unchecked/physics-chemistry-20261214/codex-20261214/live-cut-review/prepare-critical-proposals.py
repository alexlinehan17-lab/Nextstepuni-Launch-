"""Source-coordinate proposals only; final ink and visual reviews remain required."""
import json
from pathlib import Path
O=Path(__file__).parent
props={}
def r(p,x0,y0,x1,y1,*holes):
 return [p,round(x0/595.219970703125,4),round(y0/842,4),round(x1/595.219970703125,4),round(y1/842,4)]+([[[round(a/595.219970703125,4),round(b/842,4),round(c/595.219970703125,4),round(d/842,4)] for a,b,c,d in holes]] if holes else [])
def put(cid,regions,why):props[cid]={'regions':regions,'why':why}
# Complete circuit/data, but not the preceding meter/variable-resistor questions.
circuit=r(6,80,54,540,255);data=r(6,82,350,525,434);inconsistent=r(6,82,512,408,531)
for roman,y0,y1,x1 in [('iv',444,463,332),('v',464,484,332),('vi',484,505,466),('vii',532,552,211),('viii',553,573,460)]:
 put('pc-2025-hl-q5-a-'+roman,[circuit,data]+([inconsistent] if roman in ['vii','viii'] else [])+[r(6,81,y0,x1,y1)],'Keep complete own circuit and measured R/V table, with this question and its necessary inconsistency statement only; omit other separately priced tasks and section total.')
# Bottle is decorative; its right-hand column is excluded from the lead-in.
acid=r(11,54,56,426,133)
put('pc-2026-hl-q9-b',[acid,r(11,80,261,385,296),r(11,229,298,357,379),r(11,81,387,480,462)],'Keep the complete acid/base context, all indicator data and this jointly priced indicator question; omit spray bottle, previous dilution tasks and section total.')
titration=r(11,80,475,542,613)
# The necessary dilution sentence is a source fragment after “Describe how”.
# Keep it in two exact lines, removing only the prior instruction (hole).
dilution=r(11,110,140,408,175,(110,140,181,157))
for roman,y0,y1,x1 in [('i',617,636,522),('ii',638,657,418),('iii',658,678,505),('iv',679,699,505),('v',700,720,513)]:
 put('pc-2026-hl-q9-c-'+roman,[acid]+([dilution] if roman=='v' else [])+[titration,r(11,81,y0,x1,y1)],'Keep the complete titration reaction, 25.0 cm³/0.2 M data, all three labelled titres and this calculation only. Original-concentration task also retains the printed 200-to-1000 cm³ dilution. Omit decorative bottle and section total.')
# Ester identity depends on B and C in the source table, not the preceding F conversion diagram.
table=r(13,437,60,541,126);ester=r(13,81,610,514,630)
for roman,y0,y1,x1 in [('iv',631,650,287),('v',652,672,435)]:
 put('pc-2026-hl-q11-d-'+roman,[table,ester,r(13,81,y0,x1,y1)],'Keep the full A–D identity table and complete B/C-to-ester-G lead-in, then only this ester question; omit the earlier F reaction scheme and section total.')
assert len(props)==13,len(props)
(O/'critical-proposals-raw.json').write_text(json.dumps(props,indent=2,ensure_ascii=False)+'\n')
print('Prepared13 precise source-coordinate proposals, not accepted or applied.')
