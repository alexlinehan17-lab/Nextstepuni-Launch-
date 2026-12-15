from pathlib import Path
path=Path('scripts/markbank/authoring/pc_2012_ol.py')
base=path.read_text().split('\n# Codex final source-formula review')[0]
extra='''
# Codex final source-formula review — 14 December 2026.
def _region(page,boxes,marks,**opts):return ('region',page,boxes,marks,opts)
LEDGER['Q2(ii)']['split'][2]['rows'][-1]=_region(6,[(44,399,502,433),(44,432,201,448)],3,note='[trolley on a slope with timer max …15]')
_g=LEDGER['Q3']['split'][3]
_g['rows']=[_region(7,[(43,500,96,534)],6),('any',[{'page':7,'region':[b],'glyphs':GLYPHS} for b in [(43,536,104,569),(43,584,109,617)]],1,[3]),('pt',17,3,{'note':5})]
# Each separately priced angle shows only its own answer label on the shared geometry.
LEDGER['Q3']['split'][1]['solution']['holes']=[(411,465.8,416.8,472.6)]
LEDGER['Q3']['split'][1]['solution']['alt']='The marking scheme marks the angle of incidence i between the incoming ray and the normal above the glass block.'
LEDGER['Q3']['split'][2]['solution']['holes']=[(399,425,405,437)]
LEDGER['Q3']['split'][2]['solution']['alt']='The marking scheme marks the angle of refraction r between the refracted ray and the normal inside the glass block.'
# Two published Brownian-motion setups, with the apparatus and method for each.
_g=LEDGER['Q4(b)']['split'][2]
_g['rows']=[('any',[{'page':9,'region':[b]} for b in [(128,561,184,576),(185,561,237,576),(238,561,262,576)]],2,[3,3],{'route':'smoke'}),('pt',[10,11],3,{'piece':1,'route':'smoke'}),('crit',13,3,{'route':'smoke'}),('any',[{'page':9,'region':[b]} for b in [(271,561,327,576),(328,561,389,576),(390,561,417,576)]],2,[3,3],{'route':'pollen'}),('pt',[10,11],3,{'piece':2,'route':'pollen'}),('crit',13,3,{'route':'pollen'})]
LEDGER['Q6(c)']['split'][2]['rows'][0]=_region(12,[(42,324,168,356)],3,unit='Q6(c)(i)')
LEDGER['Q9(a)']['split'][2]['rows']=[_region(16,[(71,226,155,248)],6),_region(16,[(71,247,153,271)],6,note='[reversed …6]')]
LEDGER['Q9(b)']['split'][1]['rows']=[_region(16,[(71,527,188,543)],3,route='whole coefficients',note='The scheme prices correct reactants and products …3.'),_region(16,[(190,527,315,543)],3,route='fractional coefficients',note='The scheme prices correct reactants and products …3.'),('crit',6,3)]
LEDGER['Q10(vii)']['rows'][0]=_region(17,[(72,619,187,648)],3)
'''
extra += "\nLEDGER['Q2(ii)']['split'][3]['stem']=[_EXPT.removeprefix('Describe ')]\n"
path.write_text(base+extra)
