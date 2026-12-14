"""Hand-measured regions from every source page, pending snapped-edge/render review."""
import json
from pathlib import Path
OUT=Path(__file__).parent
props={}
def put(cid,regions,why):
    props[cid]={'regions':regions,'why':why}
def r(p,x0,y0,x1,y1,*holes):
    return [p,x0,y0,x1,y1]+([list(holes)] if holes else [])
put('pc-2013-hl-q1-d',[r(2,.10,.305,.41,.345),r(2,.588,.203,.877,.378)],'Only item (d) and its complete labelled wave diagrams; omit the section instructions and neighbouring items.')
put('pc-2013-hl-q1-j',[r(2,.10,.587,.625,.611),r(2,.663,.480,.883,.671)],'Only the fuse question and its plug diagram, including the caption; omit the section instructions and item (k).')
put('pc-2013-hl-q1-m',[r(2,.10,.720,.48,.774),r(2,.520,.716,.815,.841)],'Only the alternating-current ask and the whole graph with caption; omit item (n) and the section instructions.')
put('pc-2013-hl-q4-c',[r(4,.10,.275,.68,.39)],'Keep the balloon data and this temperature ask only. The adjacent photograph contains no needed data.')
# The pressure clause ends mid-line. The next ask begins with “use Charles’ law”.
context=r(4,.10,.275,.68,.370,[.472,.353,.68,.370])
put('pc-2013-hl-q4-c-2',[context,r(4,.137,.395,.625,.419)],'Keep the printed balloon data and pressure clause, then only the moles ask; omit the earlier temperature instruction and later pressure ask.')
put('pc-2013-hl-q4-c-3',[context,r(4,.137,.424,.65,.499)],'Keep the initial balloon data and pressure clause, then the altitude data and pressure ask. Omit the earlier temperature and moles asks and decorative photograph.')
put('pc-2013-hl-q7-g',[r(6,.10,.445,.64,.53)],'Only the stibnite question, including both relative atomic masses; omit the general rubric and decorative photograph.')
put('pc-2013-hl-q8-b-4',[r(7,.15,.268,.71,.304),r(7,.767,.203,.95,.349)],'Only the named bonding ask and its complete ice picture; omit the other bonding asks and the salt picture.')
put('pc-2013-hl-q8-b-5',[r(7,.15,.268,.71,.324),r(7,.767,.203,.95,.349)],'Keep the preceding bond identification as context for “this type of bond”, then the formation ask; omit the other bonding asks and salt picture.')
put('pc-2012-hl-q1-c',[r(2,.087,.226,.73,.265),r(2,.746,.169,.949,.370)],'Only the crane question and the complete crane figure with its height and caption; omit the rubric and item (d).')
put('pc-2012-hl-q1-e',[r(2,.087,.309,.735,.363),r(2,.24,.373,.79,.501)],'Only the diamond-ray question and Figure 2 whole, including A/B and shape labels; omit the neighbouring crane and section instructions.')
put('pc-2012-hl-q1-l',[r(2,.087,.730,.675,.800),r(2,.765,.686,.945,.885)],'Only the induction question and complete electroscope, including Figure 3’s caption; omit item (m) and the general rubric.')
car=r(3,.088,.224,.87,.282)
calc=r(3,.088,.286,.53,.305)
for roman,y0,y1,x1 in [('i',.305,.324,.56),('ii',.324,.343,.53),('iii',.342,.362,.53),('iv',.361,.380,.53)]:
    put('pc-2012-hl-q2-'+roman,[car,calc,r(3,.135,y0,x1,y1)],'Keep the printed car data, Calculate, and this roman only. Omit earlier experiment questions, other romans and the decorative car picture.')
put('pc-2012-hl-q2-7',[car,r(3,.088,.390,.51,.411)],'Keep the car context and energy-conversion ask only; omit the preceding definitions, experiment and calculations.')
put('pc-2012-hl-q5-iii',[r(4,.088,.573,.61,.641),r(4,.616,.507,.925,.626),r(4,.093,.642,.908,.695),r(4,.10,.766,.65,.801)],'Keep the conductor context, circuit and printed measurements, then roman (iii) alone; omit the preceding definitions and other romans.')
put('pc-2012-hl-q6-c-4',[r(5,.136,.525,.61,.638),r(5,.136,.644,.54,.682)],'Only the two supply voltages, adaptor description and turns question; omit earlier questions and the decorative adaptor photograph.')
put('pc-2012-hl-q7-c',[r(6,.087,.250,.62,.293),r(6,.706,.172,.946,.366)],'Only item (c) and the whole diamond structure with its caption; omit general instructions and adjacent items.')
put('pc-2012-hl-q7-o',[r(6,.087,.740,.565,.851),r(6,.64,.657,.924,.835)],'Only the carbonyl-test context and structure ask with Figure 11; omit the adjacent methane question, diamond structure and rubric.')
electro=r(8,.087,.270,.865,.305)
electrofig=r(8,.578,.308,.958,.441)
for suffix,y0,y1,x1 in [('',.304,.324,.495),('-3',.341,.376,.495),('-4',.375,.394,.495)]:
    put('pc-2012-hl-q10-d'+suffix,[electro,r(8,.136,y0,x1,y1),electrofig],'Keep the molten-magnesium-chloride context, this ask alone and the complete labelled cell; omit other definitions and calculations.')
peroxide=r(10,.137,.393,.94,.419)
for roman,y0,y1,x1 in [('i',.424,.465,.54),('ii',.471,.512,.58),('v',.579,.604,.48),('vi',.610,.634,.56)]:
    put('pc-2012-ol-q12-b-'+roman,[peroxide,r(10,.184,y0,x1,y1)],'Only the hydrogen-peroxide context and this roman; the apparatus is not needed for this ask. Omit the other romans and the general instruction line.')
assert len(props)==28,len(props)
(OUT/'proposals-raw.json').write_text(json.dumps(props,indent=2,ensure_ascii=False)+'\n')
print('prepared',len(props),'hand cuts')
