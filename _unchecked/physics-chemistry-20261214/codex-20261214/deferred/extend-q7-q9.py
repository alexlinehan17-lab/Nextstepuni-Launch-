from pathlib import Path
p=Path(__file__).with_name('pc_2022_hl_deferred.py')
s=p.read_text().split('# Source-reviewed Q7–Q9')[0]
s += '''# Source-reviewed Q7–Q9 (scheme18–23, paper7–9). Draft only.
LEDGER.update({
 'Q7(a)':{'rows':[('crit',[0,1],6,{'permittedMarks':[0,5,6],'note':'First correct component earns 5, second correct component earns 1. Alternative wordings of the same component count only once.'})]},
 'Q7(b)':{'rows':[('crit',[0,1,2],3,{'note':0,'permittedMarks':[0,2,3]}),('pt',3,3)]},
 'Q7(c)':{'rows':[('crit',0,6,{'note':0,'permittedMarks':[0,5,6]})]},
 'Q7(g)':{'rows':[('crit',0,3,{'note':0,'permittedMarks':[0,2,3]}),('pt',1,3)]},
 'Q7(h)':{'rows':[('crit',[0,1],6,{'note':0,'permittedMarks':[0,3,6]})],
   'note':'The scheme gives 3 marks for each of the two printed definition components, or 6 for another correct definition as stated in its note.'},
 'Q7(j)':{'rows':[('crit',[0,1],6,{'note':0,'permittedMarks':[0,4,5,6]})],
   'note':'First correct answer earns 5 and second earns 1; each incorrect or omitted charge loses 1.'},
 'Q7(m)':{'question':t(286,287,288,289,290).removeprefix('(m) '),'stem':[],
   'rows':[('any',[{'page':19,'region':[(56,184,100,197)]},{'page':19,'region':[(56,211,100,224)]}],2,[5,1])],'picture':False},
 'Q7(m)(i)':{'skip':True,'note':'Both jointly priced formulas are scored together on Q7(m).'},
 'Q7(m)(ii)':{'skip':True,'note':'Both jointly priced formulas are scored together on Q7(m).'},
 'Q7(n)':{'stem':[t(292,293,294),t(298)],'question':t(295,297),'picture':False},
 'Q7(q)':{'rows':[('ask',6,{'note':'[Allow ‐COO‐ …3]','permittedMarks':[0,3,6]})],'picture':False,
   'solution':fig(19,(70,458,501,561),'The scheme gives four equivalent drawings of the ester functional group, with C double-bonded to O and single-bonded to O.')},
 'Q7(r)':{'rows':[('pt',0,3,{'piece':1,'route':'methyl'}),('pt',1,3,{'piece':1,'route':'methyl'}),
                  ('pt',0,3,{'piece':2,'route':'iso'}),('pt',1,3,{'piece':2,'route':'iso'})],
   'picture':False,'qfigure':fig(7,(420,623,542,724),'Figure 11: a central CH bonded to three CH₃ groups.')},
 'Q8(a)':{'split':[
  {'question':'energy level,','stem':['In terms of atomic structure, what is meant by'],'roman':'i','rows':[('pt',[0,1],6,{'unit':'Q8(a)(i)'})]},
  {'question':'atomic orbital?','stem':['In terms of atomic structure, what is meant by'],'roman':'ii','rows':[('pt',0,3,{'unit':'Q8(a)(ii)'}),('pt',1,3,{'unit':'Q8(a)(ii)'})]},
  {'question':'the ground state,','stem':['What is meant by','of an electron in an atom?'],'roman':'iii','rows':[('pt',[0,1,2],3,{'unit':'Q8(a)(iii)'})]}
 ],'picture':False},
 'Q8(a)(iv)':{'split':[
  {'question':'an excited state, of an electron in an atom?','stem':['What is meant by'],'rows':[('pt',[0,1],3,{'note':0})]},
  {'question':t(316,317,318,319),'stem':[],'rows':[('any',[
    {'page':20,'region':[(56,352,363,365)]},
    {'page':20,'cells':[(85,420,153,432),(56,434,66,446)]},
    {'page':20,'cells':[(85,447,415,459),(56,460,72,473)]}
   ],3,[6,3,3],{'note':'[Allow subscripts instead of superscripts.] [Arrows to represent numbers of electrons acceptable but sub-level symbols must be given.]'})],'at':'Q8(a)'}
 ],'picture':False},
 'Q8(a)(v)':{'skip':True,'note':'The jointly priced configuration, energy-level count and orbital count are together on Q8(a).'},
 'Q8(a)(vi)':{'split':[
  {'question':t(321),'stem':[],'rows':sum(([('cells',20,[(left,top,right,bottom)],3,{'route':str(n),**({'note':'[hot omitted …..(−1)]','permittedMarks':[0,2,3]} if j==1 else {})})
    for j,(top,bottom) in enumerate([(540,635),(635,688),(689,715)])] for n,(left,right) in enumerate([(107,215),(225,317),(329,441)])),[]),'at':'Q8(a)'},
  {'question':t(322),'stem':[t(321)],'rows':[('pt',5,3)],'at':'Q8(a)'}
 ],'picture':False},
 'Q8(b)':{'stem':[],'question':t(325),'rows':[('crit',0,3,{'note':'[minimum omitted…(−1)]','permittedMarks':[0,2,3]}),('pt',1,3),
   ('crit',2,3,{'note':'[one mole omitted…(−1)]','permittedMarks':[0,2,3]})]},
 'Q8(b)(ii)':{'rows':[('any',[[0,1,2]],2,[5,1],{'sep':'/'})]},
 'Q9(a)':{'split':[
  {'question':t(353),'stem':[],'rows':[('pt',0,6)]},
  {'question':t(357),'stem':[t(355,356)],'rows':[('any',[1,2,3,4],2,[5,1],{'sep':'/'})]},
  {'question':t(358),'stem':[t(355,356)],'rows':[('pt',6,3)]},
  {'question':t(359),'stem':[],'rows':[('pt',7,3),('pt',8,3)]}
 ],'picture':False},
 'Q9(b)(iii)':{'picture':False,'qfigure':fig(9,(251,479,405,657),'Figure 12: heated molten lead(II) bromide with inert electrodes X and Y connected to the supply, X positive and Y negative.')},
 'Q9(b)(iv)':{'question':t(388),'stem':[t(386,387)],'rows':[('pt',0,3),('pt',[1,2],3),reg(23,(56,159,300,183),3)],
   'note':'The alternative electron-count line in the published scheme starts with 4320, although its earlier charge calculation gives 1930 C. The source values are retained.','picture':False},
})
for _r in ['i','ii','iii']:
 _e=LEDGER.setdefault('Q8(b)('+_r+')',{})
 _e.update(stem=[t(327,328,329)],picture=False,
   qfigure=fig(8,(122,311,474,397),'The printed table lists first ionisation energies for neon, sodium, magnesium and aluminium, and atomic radii for the last three.'))
'''
p.write_text(s)
print('Q7–Q9 draft written')
