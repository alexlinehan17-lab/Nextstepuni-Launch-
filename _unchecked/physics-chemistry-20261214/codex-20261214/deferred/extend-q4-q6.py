from pathlib import Path
p=Path(__file__).with_name('pc_2022_hl_deferred.py')
s=p.read_text().split('# Source-reviewed Q4–Q6')[0]
s += '''# Source-reviewed Q4–Q6 (scheme11–17, paper4–6). Draft; partial controls still prospective.
GLYPHS['Cambria'].update({3026:'Y',3335:'θ'})
LEDGER.update({
 'Q4(a)':{'split':[
  {'question':t(137,138),'stem':[],'rows':[('pt',0,6),('pt',1,6)]},
  {'question':t(139,140),'stem':[t(137,138)],'rows':[('pt',2,3),('pt',3,3)]},
  {'question':t(141,142),'stem':[t(137,138)],'rows':[('pt',4,3),('pt',5,3)]}
 ],'picture':False},
 'Q4(b)':{'stem':[t(145,146)],'question':t(147),'rows':[('pt',0,6),('pt',1,6)],
   'note':'The scheme prints “water, gas and steam” and “−273.16 °C” for the triple point. These are retained as published.','picture':False},
 'Q4(c)':{'split':[
  {'question':t(150),'stem':[],'rows':[reg(11,(56,377,148,401),6)]},
  {'question':t(153),'stem':[t(151,152)],'rows':[('pt',1,12)]},
  {'question':t(156,157),'stem':[t(151,152),t(154,155)],
   'rows':[('crit',[2,3],6,{'note':'The scheme prices the first value at 3 and its justification at 3. It also says: [allow 3 marks for neither value because different types of thermometers disagree].','permittedMarks':[0,3,6]})]}
 ],'picture':False},
 'Q4(d)':{'question':t(162,163),'stem':[t(160,161)],'rows':[('any',[0],2,[3,3],{'sep':'/'})],'picture':False,
   'qfigure':fig(4,(122,482,492,516),'Figure 5: a liquid-in-glass thermometer with a graduated scale.')},
 'Q5(a)':{'split':[
  {'question':t(168),'stem':[], 'rows':[
    ('crit',0,3,{'route':'force','note':0,'permittedMarks':[0,2,3]}),
    ('crit',1,3,{'route':'force','note':0,'permittedMarks':[0,2,3]}),('pt',2,3,{'route':'force'}),
    ('pt',4,3,{'route':'charge'}),('pt',5,3,{'route':'charge'}),('pt',6,3,{'route':'charge'})]},
  {'question':t(170),'stem':[],'rows':sum(([('crit',[7,8],3,{'piece':i,'route':str(i),'note':1,'permittedMarks':[0,2,3]}),
                                         ('pt',9,3,{'piece':i,'route':str(i)})] for i in [1,2,3]),[])},
  {'question':t(172,173),'stem':[],'rows':[('pt',10,3),('pt',[11,12],3)]+[('pt',i,3) for i in range(13,17)],
   'solution':fig(12,(70,296,241,402),'The scheme circuit has a battery, variable resistor, ammeter in series and voltmeter across the metallic conductor.')}
 ],'picture':False},
 'Q5(b)':{'split':[
  {'question':t(183),'stem':[t(176)],'rows':[('pt',i,3) for i in range(3)],
   'qfigure':fig(5,(200,167,417,363),'Figure 6: the moving-coil galvanometer with parts A, B and C labelled and poles N and S.')},
  {'question':t(184),'stem':[],'rows':[('pt',i,3) for i in range(3,6)]},
  {'question':t(185),'stem':[t(176)],'rows':[('pt',6,3),('pt',7,3)]},
  {'question':t(186).replace(' (27)',''),'stem':[],'rows':[('pt',8,3)]}
 ],'picture':False},
 'Q5(c)':{'question':t(188,189,190),'stem':[],'picture':False},
 'Q6(a)(ii)':{'stem':[t(195,196)],'rows':[
   ('crit',[0,1,2,3],9,{'route':'laser','note':0,'permittedMarks':[0,3,6,9]}),
   ('crit',[5,6,7,8],9,{'route':'spectrometer','note':1,'permittedMarks':[0,3,6,9]})],
   'note':'Each listed measurement earns 3 marks. In either route the printed formula alone earns 3; explaining its symbols earns 9.','picture':False},
 'Q6(a)(iii)':{'split':[
  {'question':t(202),'stem':[t(195,196)],'rows':[('pt',[0,1,2],3)]},
  {'question':t(206),'stem':[t(204,205)],'rows':[('pt',3,10),reg(14,(56,483,248,507),1),reg(14,(56,517,249,541),1,note='[no unit or incorrect unit …(−1) but once only]')],'at':'Q6(a)'}
 ],'picture':False},
 'Q6(b)':{'split':[
  {'question':t(210),'stem':[],'rows':[('pt',0,6)]},
  {'question':t(211,213,215),'stem':[],'rows':[('pt',1,3),('pt',2,3),('pt',3,3),('pt',[4,5],3)]},
  {'question':t(217,219),'stem':[],'rows':[('pt',6,3),('pt',7,3)],
   'solution':fig(15,(67,265,134,398),'The scheme shows opposite charges on two plates and field lines directed from positive to negative.')},
  {'question':t(220,222),'stem':[],'rows':[('pt',8,4),('pt',9,4),('pt',10,1,{'note':0})],
   'qfigure':fig(6,(388,231,558,376),'Figure 7: 4 μF and 2 μF capacitors in parallel, in series with a 3 μF capacitor and a 6 V supply.')}
 ],'picture':False},
 'Q6(c)':{'split':[
  {'question':t(225),'stem':[],'rows':sum(([('crit',i,3,{'route':str(i),'note':0,'permittedMarks':[0,2,3]}),('pt',i+3,3,{'route':str(i)})] for i in range(3)),[])},
  {'question':t(226),'stem':[],'rows':[('pt',[6,7],3),('pt',[8,9],3),('pt',10,3),('pt',11,3),('pt',12,3)]}
 ],'picture':False},
 'Q6(c)(i)':{'stem':[t(228,229,230,231,232),t(233)],'picture':False},
 'Q6(c)(ii)':{'split':[
  {'question':t(238),'stem':[t(228,229,230,231,232),t(233)],'rows':[('crit',0,3,{'note':0,'permittedMarks':[0,2,3]})]},
  {'question':t(239),'stem':[t(228,229,230,231,232)],'rows':[('pt',1,3),('pt',[2,3],3)],'at':'Q6(c)'}
 ],'picture':False},
 'Q6(d)':{'split':[
  {'question':t(244),'stem':[],'rows':[('pt',0,5),('pt',1,1)]},
  {'question':'nature,','stem':[t(245)],'roman':'i','rows':[('pt',0,1,{'unit':'Q6(d)(i)'}),('pt',1,1,{'unit':'Q6(d)(i)'})]},
  {'question':'ionising ability,','stem':[t(245)],'roman':'ii','rows':[('pt',0,3,{'unit':'Q6(d)(ii)'})]},
 ],'picture':False},
 'Q6(d)(iii)':{'split':[
  {'question':'penetrating power.','stem':[t(245)],'rows':[('pt',0,5),('pt',1,5)]},
  {'question':t(248),'stem':[t(242,243)],'rows':[('pt',2,3),('pt',3,3)],'at':'Q6(d)'},
  {'question':t(249,250),'stem':[t(242,243)],'rows':[('pt',4,3),('crit',5,3,{'note':0,'permittedMarks':[0,2,3]})],'at':'Q6(d)'}
 ],'picture':False},
})
'''
p.write_text(s)
print('Q4–Q6 ledger draft written; no card/figure release written')
