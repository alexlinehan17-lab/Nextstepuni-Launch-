"""Hand-measured cuts from the 2010 printed papers; pending rendered review."""
import json
from pathlib import Path
OUT=Path(__file__).parent
props={}
def r(p,x0,y0,x1,y1):return [p,x0,y0,x1,y1]
def put(cid,regions,why):props[cid]={'regions':regions,'why':why}
put('pc-2010-hl-q1-d',[r(2,.087,.275,.48,.329),r(2,.507,.207,.946,.328)],'Only item (d) and the whole prism diagram, including the spectrum label cut off by the automatic crop; omit the section instructions.')
put('pc-2010-hl-q1-f',[r(2,.087,.389,.825,.497)],'Only the optical-fibre question and its whole diagram and caption, without the section instructions or neighbouring items.')
put('pc-2010-hl-q1-l',[r(2,.087,.725,.685,.778),r(2,.689,.549,.958,.817)],'Only the conductor question and its complete magnet apparatus with caption; omit the section instructions and the following graph ask.')
put('pc-2010-hl-q1-m',[r(2,.087,.789,.645,.812)],'This graph-drawing ask needs only its own printed words. Omit the previous item’s magnet and the section instructions.')
mirror=r(3,.087,.587,.83,.622)
calc=r(3,.135,.621,.69,.640)
put('pc-2010-hl-q3-e-i',[mirror,calc,r(3,.183,.640,.69,.658)],'Only the mirror data, Calculate and roman (i); omit roman (ii) and the two decorative photographs.')
put('pc-2010-hl-q3-e-ii',[mirror,calc,r(3,.183,.656,.69,.676)],'Only the mirror data, Calculate and roman (ii); omit roman (i) and the two decorative photographs.')
put('pc-2010-hl-q3-f',[r(3,.087,.864,.82,.932)],'Only the lens description, numerical data and image ask; omit the unrelated mirror photograph and decorative glasses photograph.')
phone=r(4,.088,.626,.60,.691)
circuit=r(4,.618,.580,.90,.745)
for roman,y0,y1,x1 in [('i',.687,.736,.60),('ii',.735,.754,.60),('iii',.754,.774,.65)]:
 put('pc-2010-hl-q5-'+roman,[phone,r(4,.136,y0,x1,y1),circuit],'Keep the phone’s battery context and Calculate, then only this roman and the full labelled resistor circuit. Omit the preceding definitions and later charger questions.')
put('pc-2010-hl-q10-d',[r(8,.087,.284,.565,.336),r(8,.630,.276,.923,.342)],'Only the magnesium-ribbon question and Figure 14 with its caption; omit the generic electrochemical-series introduction.')
plate=r(8,.087,.336,.565,.387)
current=r(8,.136,.459,.565,.513)
platefig=r(8,.629,.352,.958,.576)
put('pc-2010-hl-q10-e-i',[plate,current,r(8,.183,.512,.565,.532),platefig],'Keep the plating context, current and time, Calculate, this charge ask and Figure 15; omit the definitions, electrode-equation ask and mass ask.')
put('pc-2010-hl-q10-e-ii',[plate,current,r(8,.183,.528,.565,.567),platefig],'Keep the plating context, current and time, Calculate, this mass ask, the constants and Figure 15; omit the preceding definitions and charge ask.')
put('pc-2010-ol-q1-a',[r(2,.136,.208,.65,.282),r(2,.755,.170,.905,.313)],'Only the suitcase question and its gravitational constant, followed by the whole newton balance; omit general instructions and item (b).')
put('pc-2010-ol-q4-a-3',[r(4,.184,.123,.65,.244)],'Only the pump’s printed data and pressure calculation. Omit the preceding law and experiment asks; the pump photograph adds no numerical data.')
put('pc-2010-ol-q7-a',[r(7,.136,.212,.90,.233),r(7,.184,.230,.70,.252)],'Only the sodium-chloride statement and bonding ask, split before the adjacent photograph. Omit the section instructions, neighbouring proton question and decorative rock-salt photograph.')
titration=r(9,.136,.064,.865,.087)
put('pc-2010-ol-q10-iv',[titration,r(9,.184,.371,.565,.421),r(9,.136,.231,.63,.254)],'Keep the titration context and its printed chemical equation so the acid and base are identified, then the indicator ask alone; omit the other questions and apparatus.')
put('pc-2010-ol-q10-v',[titration,r(9,.136,.128,.63,.150),r(9,.136,.255,.63,.294),r(9,.713,.086,.934,.330)],'Only the titration and apparatus context, safety ask and complete labelled glassware. Omit the preceding asks and next calculation.')
so2=r(10,.136,.390,.755,.414)
for roman,y0,y1 in [('iii',.498,.555),('iv',.562,.585),('v',.592,.616)]:
 put('pc-2010-ol-q12-b-'+roman,[so2,r(10,.184,y0,.63,y1)],'Keep the complete sulfur-dioxide context and only this roman; omit the section instructions, other asks and apparatus not needed for this question.')
assert len(props)==21,len(props)
(OUT/'proposals-raw.json').write_text(json.dumps(props,indent=2,ensure_ascii=False)+'\n')
print('prepared',len(props),'hand cuts')
