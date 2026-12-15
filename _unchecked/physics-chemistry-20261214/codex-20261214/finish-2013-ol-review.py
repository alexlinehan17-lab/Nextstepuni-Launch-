from pathlib import Path
path=Path('scripts/markbank/authoring/pc_2013_ol.py')
base=path.read_text().split('\n# Codex final source-formula review')[0]
extra='''
# Codex final source-formula review — 14 December 2026.
# Blank-ToUnicode glyphs inspected in the scheme's printed formulas on pp8,10,14,20.
_REGION_GLYPHS={'Cambria#20Math':{2868:'0',2869:'1',2870:'2',2872:'4',2874:'6',2875:'7',2876:'8',2877:'9',484:'.',3048:'u',3049:'v',3033:'f',3397:'+',3400:'×',3404:'=',3014:'M',3118:'2',2780:'3',2779:'2',2785:'8',2784:'7'}}
def _region(page,boxes,marks,**opts):
    return ('region',page,boxes,marks,{'glyphs':_REGION_GLYPHS,**opts})
# These five printed properties are independently selectable; the print omits
# a comma between the third and fourth, so coordinates identify their words.
LEDGER['Q3']['split'][2]['rows']=[('any',[{'page':8,'region':[b]} for b in [(45,348,81,364),(82,348,115,364),(116,348,202,364),(203,348,282,364),(45,360,205,377)]],2,[6,6])]
LEDGER['Q3']['split'][4]['rows']=[_region(8,[(44,516,157,544)],6,route='calculation'),_region(8,[(44,551,105,570)],3,route='calculation',note='[no unit or incorrect unit (–1)][mathematical error with fractions (–1)][incorrect substitution (–1)]'),_region(8,[(44,601,211,620)],9,route='diagram',note='[no unit or incorrect unit (–1)]')]
# Keep the scheme's surprising low-temperature statement as printed, flagged.
LEDGER['Q4(ii)']['split'][1]['note']='The reasons are reproduced as printed in the scheme.'
# Slash and comma separators both divide the printed disadvantages.
LEDGER['Q4(ii)']['split'][2]['rows']=[('any',[{'page':9,'region':b} for b in [[(45,605,191,622)],[(198,605,331,622)],[(337,605,501,622),(45,618,108,635)],[(109,618,468,635)],[(469,618,487,635),(45,631,198,648)],[(199,631,324,648)]]],2,[6,3])]
LEDGER['Q5(a)(ii)']['split'][0]['rows']=[_region(10,[(44,272,115,306)],3),_region(10,[(44,306,90,330)],3,note='[no unit or incorrect unit (–1)] [6/9 /0.67A…3]')]
# Missing fraction glyphs in the oxygen-percentage calculation.
LEDGER['Q7(g)']={'rows':[('pt',0,3),_region(14,[(44,455,131,479)],3,note='[32 ...3]')]}
LEDGER['Q8(b)']['split'][4]['stem']=[LEDGER['Q8(b)']['split'][3]['question']]
LEDGER['Q10(vii)']['rows']=[_region(20,[(44,70,158,96)],3),_region(20,[(44,96,125,116)],3),('pt',4,3,{'piece':2,'sep':'=)','note':'[correct formula, incorrect substitution …6 max] [0.14 or incorrect rounding (–1)]'})]
'''
extra += "\n# Preserve the given arrangement or material without a second instruction.\nLEDGER['Q5(a)(ii)']['split'][2]['stem']=[LEDGER['Q5(a)(ii)']['split'][1]['question'].split('in which ',1)[1]]\nLEDGER['Q8(b)']['split'][4]['stem']=[LEDGER['Q8(b)']['split'][3]['question'].removeprefix('Name ')]\n"
path.write_text(base+extra)
