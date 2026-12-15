from pathlib import Path
import sys, pprint
sys.path.insert(0,'scripts/markbank/authoring')
import pc_paper
p=pc_paper.Paper(2013,'hl')
def t(*ns):return ' '.join(p.segs[n].text for n in ns)
path=Path('scripts/markbank/authoring/pc_2013_hl.py')
base=path.read_text().split('\n# Codex final source-formula review')[0]
extra='''
# Codex final source-formula review — 14 December 2026.
# Inspected Cambria glyphs are mapped only in explicit source regions, so the
# source-unit indexes remain stable. These glyphs have blank ToUnicode values.
_REGION_GLYPHS={'Cambria#20Math':{3023:'V',3117:'1',3021:'T',3118:'2',3404:'=',2872:'4',484:'.',2870:'2',2877:'9',2876:'8',2871:'3',2869:'1',2873:'5',3031:'d',1486:'ϕ',3047:'t',2914:'d',2930:'t',3036:'i',3046:'s',3028:'a',3041:'n',3030:'c',3032:'e',3040:'m'}}
def _region(page,boxes,marks,**opts):
    return ('region',page,boxes,marks,{'glyphs':_REGION_GLYPHS,**opts})
LEDGER['Q1(k)']['rows']=[('pt',0,3,{'piece':1,'route':'words'}),('pt',1,3,{'piece':1,'route':'words','note':0}),_region(5,[(273,69,403,92)],3,route='formula'),('pt',1,3,{'piece':2,'route':'formula'})]
LEDGER['Q2(d)']['rows']=[('any',[[0,1],2,{'page':6,'region':[(52,486,385,502)]},{'page':6,'region':[(52,499,540,532),(52,532,150,547)],'glyphs':_REGION_GLYPHS}],2,[9,3])]
LEDGER['Q2(e)(iv)']['split'][0]['rows'][0]=_region(7,[(52,375,350,405)],2)
_r=LEDGER['Q3(d)']['split'][0]['rows'][0]
_r[1][4]={'unit':'Q3(d)(v)','page':8,'region':[(52,662,300,696)]}
LEDGER['Q3(f)(i)']['rows']=[('pt',0,3),('pt',1,3),('pt',2,3),_region(9,[(52,318,160,355)],3,note='[no unit or incorrect unit (–1)] [if mirror treated as concave (v = 1.62 m) max... 9]')]
LEDGER['Q3(f)(ii)']['rows']=[_region(9,[(52,413,90,448)],3),_region(9,[(52,450,280,483)],3)]
LEDGER['Q4(a)']['split'][3]['rows'][0][-1].pop('note',None)
LEDGER['Q4(c)']['split'][0]['rows']=[_region(11,[(52,206,125,236)],3),_region(11,[(52,248,125,283)],3),('pt',2,3,{'note':0})]
LEDGER['Q4(c)']['split'][0]['note']='The substitution is reproduced as printed in the scheme.'
LEDGER['Q4(c)']['split'][2]['rows']=[('pt',[6,7],3,{'route':'ideal gas'}),('pt',8,3,{'route':'ideal gas','note':3}),_region(11,[(52,570,365,605)],3,route='ratio'),('pt',11,3,{'route':'ratio'})]
LEDGER['Q4(c)']['split'][2]['solution']['alt']='The scheme’s alternative working and result, including its printed ratio substitutions.'
_pressure_context=_Q4C_ASK.split('use Charles')[0].strip()
LEDGER['Q4(c)']['split'][1]['stem']=_Q4C+[_pressure_context]
LEDGER['Q4(c)']['split'][2]['stem']=_Q4C+[_pressure_context,LEDGER['Q4(c)']['split'][2]['stem'][-1]]
_REGION_GLYPHS['Cambria#20Math'].update({1848:'V',1835:'I',3415:'/',1843:'Q'})
LEDGER['Q5(a)']['split'][1]['rows']=[('pt',3,3,{'piece':1,'route':'words'}),('pt',4,3,{'piece':1,'route':'words','note':1}),_region(12,[(190,159,208,184)],3,route='formula'),('pt',4,3,{'piece':2,'route':'formula'})]
LEDGER['Q5(b)']['split'][0]['stem']=[LEDGER['Q5(b)']['split'][1]['stem'][0]]
LEDGER['Q6(a)']['split'][2]['rows']=[('any',[2,3,4,5,{'page':14,'region':[(52,284,540,319),(52,316,215,334)]}],4,[6,3,3,3])]
LEDGER['Q6(a)']['split'][3]['rows']=[('pt',9,3,{'route':'words'}),('pt',10,3,{'route':'words','note':2}),_region(14,[(52,447,175,482)],3,route='formula'),('pt',14,3,{'route':'formula','note':3})]
LEDGER['Q6(a)']['split'][4]['rows'][0]=_region(14,[(52,544,385,576)],3)
LEDGER['Q6(b)(ii)']['split'][1]['rows'][0]=_region(15,[(52,363,183,398)],3)
LEDGER['Q6(b)(ii)']['split'][1]['qfigure']=_FIG6
LEDGER['Q6(b)(iii)']['split'][0]['rows'][0]=_region(15,[(52,459,165,496)],3)
LEDGER['Q6(b)(iii)']['split'][0]['qfigure']=_FIG6
LEDGER['Q6(c)']['split'][0]['rows']=[('pt',0,3,{'piece':1,'route':'words'}),('pt',1,3,{'piece':1,'route':'words','note':0}),_region(16,[(131,94,153,117)],3,route='formula'),('pt',1,3,{'piece':2,'route':'formula'})]
LEDGER['Q7(i)(ii)']['rows']=[_region(19,[(83,86,98,101)],3,note='[charge incorrect or no charge (–1)]')]
LEDGER['Q7(i)(ii)'].pop('qfigure',None)
LEDGER['Q7(i)(i)']['qfigure']=dict(page=6,rect=(84,484,266,508),prompt=True,alt='The paper asks to identify the conjugate acid of H₂PO₄⁻.')
_c=LEDGER['Q9(c)']['split']
_c[0]['question']+=' '+_c[1]['question']
_c[0]['rows']+=_c[1]['rows']
del _c[1]
LEDGER['Q9(d)']['stem']=_Q9
LEDGER['Q9(e)']['split'][1]['stem']=_Q9
LEDGER['Q11(d)']['rows']=[('pt',0,3),('pt',1,3),('pt',2,3,{'note':0}),_region(26,[(124,431,165,448)],3)]
'''
extra += "LEDGER['Q4(b)']['split'][0]['stem']="+repr([t(109,110).split('(b) ')[1]])+'\n'
extra += "LEDGER['Q2(e)(iv)']['split'][0]['stem']="+repr(['Take '+t(11).split('Take ')[1],'Calculate'])+'\n'
extra += "LEDGER['Q12(d)']['split'][2]['stem']="+repr([t(478)])+'\n'
extra += "\n# Own-context review: do not repeat the preceding separately priced instruction.\nLEDGER['Q5(c)']['split'][1]['stem']=[LEDGER['Q5(c)']['split'][0]['question'].split('the current in ',1)[1]]\nLEDGER['Q8(b)']['split'][4]['stem']=[LEDGER['Q8(b)']['split'][3]['question'].split('the type of ',1)[1].split(' and that is broken',1)[0]]\nLEDGER['Q10(e)']['split'][1]['stem']=[LEDGER['Q10(e)']['split'][0]['question'].split('Give two ',1)[1]]\n"
extra += '''
# Scheme p23: the acid-only award crosses the ordinary 6+3 components,
# so the alternative uses the existing published-mark chooser. Calculation
# steps retain their separate prices when joined to meet the six-row cap.
_r=LEDGER['Q9(e)']['split'][0]['rows']
_r[2][-1]['permittedMarks']=[0,2,3]
_r[3:5]=[('crit',[5,6,7],9,{'route':'volumes','permittedMarks':[0,6,9],
    'note':'[correct acid without deduction shown...6] [where error in deduction of acid (–3)] The scheme prices this answer in parts: 6 + 3.'})]
_r[-1][-1]['permittedMarks']=[0,2,3]
'''
path.write_text(base+extra)
