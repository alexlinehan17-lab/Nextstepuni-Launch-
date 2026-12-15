"""Hand-measured cuts from the deferred paper, outside the release tree."""
import json
from pathlib import Path
P={}
def put(s,regions,why):P['pc-2022-hl-deferred-'+s]={'regions':regions,'why':why}
put('q1-m',[[2,.13,.722,.63,.746]],'Only the fuse question. The automatic cut included the section rubric and the unrelated conductor in Figure 2.')
head=[3,.13,.157,.84,.196]
calc=[3,.13,.220,.63,.241]
put('q2-3',[head,[3,.13,.197,.72,.217]],'Excavator force and mass followed by this force-diagram ask. The photograph adds no data; definitions, laboratory experiment and later calculations are separate asks.')
put('q2-iii',[head,calc,[3,.13,.245,.63,.266]],'The complete mass/force context, Calculate and only the weight/resultant-force ask. Omit the decorative photograph and all neighbouring asks.')
put('q2-iv',[head,calc,[3,.13,.270,.63,.291]],'The complete mass/force context, Calculate and only the acceleration ask. Omit the decorative photograph and all neighbouring asks.')
put('q2-v',[head,calc,[3,.13,.294,.63,.333]],'The complete mass/force context, Calculate and only the lift-time ask including 1.5 m. Omit the decorative photograph and neighbouring asks.')
put('q2-vi',[head,calc,[3,.13,.336,.63,.375,[[.569,.354,.63,.375]]]],'The complete mass/force context, Calculate and only the potential-energy ask including 1.5 m. Blank the shared 27-mark total, not the question; omit the decorative photograph.')
put('q6-c-i',[[6,.18,.534,.95,.677,[[.18,.667,.64,.677]]]],'The snooker-ball data, complete Figure 8/caption, Calculate and only the initial-velocity ask. Blank the start of the neighbouring momentum ask.')
put('q6-c-ii',[[6,.18,.534,.95,.677,[[.18,.646,.64,.677]]],[6,.18,.667,.64,.688]],'The snooker-ball data, complete Figure 8/caption, Calculate and only the rebounding-momentum ask. Blank the initial-velocity ask in the shared context piece.')
put('q6-c-3',[[6,.18,.534,.95,.677,[[.18,.624,.64,.677]]],[6,.18,.689,.84,.710]],'The snooker-ball data and complete Figure 8/caption followed only by the conservation/explanation ask. No earlier experiment, calculation asks or shared 12-mark total.')
put('q7-e',[[7,.13,.292,.67,.331]],'Only the periodic-table group question. The Atomium photograph belongs to the next item and the rubric is not this ask.')
put('q7-f',[[7,.18,.390,.65,.412]],'Only the metallic-bonding ask. The introductory landmark photograph supplies no required chemistry data; omit the section rubric and decorative image.')
put('q7-n',[[7,.13,.628,.67,.740]],'The complete PbCrO4 context, percentage-by-mass ask and atomic masses. The sunflower painting adds no chemical data; omit it and the section rubric.')
Path(__file__).with_name('proposals-raw.json').write_text(json.dumps(P,ensure_ascii=False,indent=2)+'\n')
print('Prepared',len(P),'prospective cuts')
