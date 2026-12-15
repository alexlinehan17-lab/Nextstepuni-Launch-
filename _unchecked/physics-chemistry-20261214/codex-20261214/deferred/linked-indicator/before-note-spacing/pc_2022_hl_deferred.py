"""UNRELEASED source review, 2022 deferred Higher. Loaded only by trial.py.

Scheme pages 3 and 5–10 and printed paper pages 2–3 inspected.
Remaining: Q4 onward, revised crop renders, partial-credit controls, full review.
"""
GLYPHS={'Cambria':{3031:'d',3101:'ϕ'}}
import pc_paper
_paper=pc_paper.Paper(2022,'hl',deferred=True)
def t(*indices): return ' '.join(_paper.segs[i].text for i in indices)
P='physics-and-chemistry-'
def fig(page,rect,alt,**extra):return dict(page=page,rect=rect,alt=alt,**extra)
def reg(page,box,marks,**opts):return ('region',page,[box],marks,opts)
_LOAD=('The excavator shown in Figure 3 exerts an upwards force of 3.0 × 10³ N on a load '
       'of mass 250 kg in its bucket.')
LEDGER={
 'Q1(b)':{'rows':[reg(5,(52,203,100,228),6)]},
 'Q1(c)':{'rows':[('crit',[0,1],6,{'note':0,'permittedMarks':[0,3,5,6]})],
           'note':'The scheme prints “olne” in its first answer. It allows 5 marks for “rate of doing work or rate of using energy” and 3 for “W = Pt or E = Pt”.'},
 'Q1(e)':{'rows':[('pt',0,3,{'route':'words'}),('pt',1,3,{'route':'words'}),('pt',3,3,{'route':'formula'}),('pt',4,3,{'route':'formula'})]},
 'Q1(f)':{'question':'When an object is placed 20 cm in front of a concave mirror, the real image formed has the same dimensions as the object. What is the focal length of the mirror?',
           'rows':[('pt',0,3),reg(5,(32,506,135,531),2),('pt',2,1)],'picture':False},
 'Q1(g)':{'picture':False,'qfigure':fig(2,(180,309,425,408),'Figure 1: a ray strikes a plane mirror at 53° to the surface; the incident ray, normal and reflected ray are labelled.')},
 'Q1(l)':{'question':'Figure 2 shows a conductor on an insulated stand. Copy this diagram in your answerbook and indicate how a positive charge would be distributed over the surface of the conductor.',
           'picture':False,'qfigure':fig(2,(448,537,535,670),'Figure 2: a pointed conductor rests on an insulating stand.'),
           'solution':fig(6,(323,302,505,419),'The scheme places positive signs over the conductor, with more concentrated around its pointed end.',holes=[(409,393,501,408)])},
 'Q1(n)':{'rows':[('pt',0,3),reg(6,(55,527,282,550),3)]},
 'Q1(i)':{'rows':[('crit',0,6,{'note':'[Allow reversed order: radiowaves, infrared, visible, x‐ray …3]; [first and last right …..3]','permittedMarks':[0,3,6]})],'picture':False},
 'Q2(i)':{'rows':[('pt',0,3,{'route':'words'}),('pt',1,3,{'route':'words'}),('pt',3,6,{'route':'formula'})]},
 'Q2(ii)':{'split':[
   {'question':'potential energy.','stem':['Define'],'rows':[('pt',0,3)]},
   {'question':'State Newton’s second law of motion.','rows':[('pt',1,3),('pt',2,3,{'note':0})],'at':'Q2'},
   {'question':'Describe a laboratory experiment to verify that the acceleration of an object is proportional to the force applied.',
    'rows':[('pt',i,3) for i in range(3,9)],'at':'Q2'},
   {'question':'Draw a diagram to show the forces acting on the load.','stem':[_LOAD],
    'rows':[('pt',9,3),('pt',10,3,{'note':1})],'at':'Q2',
    'solution':fig(7,(405,427,504,554),'The scheme shows a load with a downward weight arrow and an upward force arrow.')}
 ],'picture':False},
 'Q2(iii)':{'question':t(85),'stem':[_LOAD,'Calculate'],'rows':[('pt',0,6),('pt',1,2),('pt',2,1,{'note':0})],'picture':False},
 'Q2(iv)':{'stem':[_LOAD,'Calculate'],'picture':False},
 'Q2(v)':{'stem':[_LOAD,'Calculate'],'picture':False},
 'Q2(vi)':{'stem':[_LOAD,'Calculate'],'picture':False},
 'Q3(iii)':{'rows':[('pt',[0,2],3,{'route':'words'}),('pt',4,3,{'route':'words','note':0}),
                   reg(8,(152.6,229,173,252),3,route='fraction'),('pt',4,3,{'piece':4,'route':'fraction','note':0})]},
 'Q3(iv)':{'stem':[t(102,103)],'rows':[('pt',0,3),('pt',1,3),('pt',[2,3],3),('pt',4,3)],
           'picture':False,'solution':fig(8,(231,491,487,761),'The scheme shows incident and refracted rays through a rectangular glass block, with both angles labelled.',holes=[(231,491,319,528)])},
 'Q3(v)':{'stem':[t(102,103,104)],'rows':[('pt',list(range(7)),3)]+[('pt',i,3) for i in range(7,12)],
          'picture':False,'qfigure':fig(3,(94,444,502,510),'The printed table gives six pairs of incidence and refraction angles in degrees.'),
          'solution':fig(9,(109,256,514,511),'The scheme plots sine of incidence against sine of refraction with a straight line through the origin.')},
 'Q3(vi)':{'split':[
   {'question':t(128),'stem':[t(102,103,104),t(125)],'rows':[('pt',0,3),('pt',1,3),('pt',2,3,{'note':0})],
    'picture':False,'qfigure':fig(3,(94,444,502,510),'The printed table gives six pairs of incidence and refraction angles in degrees.'),
    'solution':fig(9,(109,256,514,511),'The scheme’s sine graph supplies the slope for the refractive index.')},
   {'question':t(130,131,132).removeprefix('(vii) '),'roman':'vii','stem':[],
    'rows':[('pt',3,3),('pt',4,3),('pt',5,3,{'note':1})],'picture':False,
    'qfigure':fig(3,(224,668,380,766),'Figure 4: a right-angled isosceles prism.'),
    'solution':fig(9,(315,700,479,840),'Figure 4 completed: the ray undergoes two internal reflections and leaves in the opposite direction.',holes=[(451,796,479,808)])}
 ],'picture':False},
}
# Source-reviewed Q4–Q6 (scheme11–17, paper4–6). Draft; partial controls still prospective.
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
   'solution':fig(12,(70,296,241,391),'The scheme circuit has a battery, variable resistor, ammeter in series and voltmeter across the metallic conductor.')}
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
# Source-reviewed Q7–Q9 (scheme18–23, paper7–9). Draft only.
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
# Source-reviewed Q10–Q12 (scheme24–29, paper10–11); Q12(d) still awaits page30.
LEDGER['Q7(q)']['question']=t(305)
_EQ10=fig(10,(165,94,400,117),'The printed equilibrium is hydroxide ion plus ammonium ion in equilibrium with water plus ammonia, including the charges and states.')
_WXYZ=fig(10,(398,438,554,651),'Figure 13: W bromobenzene, X benzene, Y ethanol and Z ethyne are shown as structures.')
_WX=fig(10,(398,438,554,547),'Figure 13 rows W and X: a brominated benzene ring and a benzene ring.',holes=[(398,545.5,554,547)])
_W=fig(10,(398,438,554,496),'Figure 13 row W: a benzene ring bonded to Br.',holes=[(398,494.4,554,496)])
_Y=fig(10,(398,542,554,612),'Figure 13 row Y: a two-carbon alcohol with every atom and bond drawn.',holes=[(398,542,554,543.8),(398,610.3,554,612)])
_Z=fig(10,(398,607,554,635),'Figure 13 row Z: HC≡CH.',holes=[(398,607,554,608.8)])
LEDGER.update({
 'Q10(a)':{'split':[
  {'question':t(398),'stem':[],'rows':[('pt',0,6),('pt',1,6)]},
  {'question':t(405),'stem':[t(399)],'qfigure':_EQ10,'rows':[('any',[2,3],2,[2,1])]},
  {'question':t(406),'stem':[t(399)],'qfigure':_EQ10,'rows':[('pt',[5,6],3)]}
 ],'picture':False},
 'Q10(b)':{'rows':[('crit',[0,1,2,3],6,{'permittedMarks':[0,5,6],
    'note':'The first correct property earns 5 marks and the second earns 1. Alternative wordings of the same colour-change property count once.'})]},
 'Q10(c)(ii)':{'rows':[('pt',0,6),('pt',1,6),('any',list(range(2,9)),1,[3],{'sep':'/'})]},
 'Q10(c)(iii)':{'rows':[('crit',0,6,{'permittedMarks':[0,3,6],'note':'formulae …3, balancing …3'})]},
 'Q10(c)(iv)':{'rows':[('pt',0,3,{'route':'ratio'}),('pt',1,2,{'route':'ratio'}),('pt',2,1,{'route':'ratio'}),
    ('pt',4,3,{'route':'moles'}),('pt',5,2,{'route':'moles'}),('pt',6,1,{'route':'moles'}),('pt',7,2),('pt',8,1)]},
 'Q11(a)':{'split':[{'question':'hydrocarbon,','stem':['Explain the terms'],'roman':'i','rows':[('pt',0,6,{'unit':'Q11(a)(i)'})]}],'picture':False},
 'Q11(a)(ii)':{'split':[
  {'question':'functional group.','stem':['Explain the terms'],'rows':[('pt',[0,1],3),('pt',[2,3,4],3)]},
  {'question':t(438,440),'stem':[],'rows':[('pt',[5,6],6)],'at':'Q11(a)'}
 ],'picture':False},
 'Q11(b)':{'split':[
  {'question':t(443,444),'stem':[],'qfigure':_WXYZ,'rows':[('pt',0,3)]},
  {'question':t(446),'stem':[],'qfigure':_W,'rows':[('pt',1,3)]},
  {'question':t(447),'stem':[],'qfigure':_Z,'rows':[('pt',2,3,{'note':0})]},
  {'question':t(448,449),'stem':[],'qfigure':_WX,'rows':[('pt',3,3)]}
 ],'picture':False},
 'Q11(c)':{'split':[
  {'question':t(453,454),'stem':[],'qfigure':_Z,'rows':[
    ('pt',0,3,{'piece':1,'route':'bromine'}),('pt',1,3,{'piece':1,'route':'bromine'}),('pt',2,6,{'route':'bromine'}),
    ('pt',0,3,{'piece':2,'route':'permanganate'}),('pt',1,3,{'piece':2,'route':'permanganate'}),('pt',2,6,{'route':'permanganate'})]},
  {'question':t(457,459),'stem':[],'qfigure':_Z,'rows':[('crit',3,6,{'permittedMarks':[0,3,6],'note':'formulae …3, balancing …3'})]}
 ],'picture':False},
 'Q11(d)(i)':{'stem':[t(462)],'qfigure':_Y,'picture':False,'rows':[
    ('crit',[0,1],6,{'piece':1,'route':'chromate','note':0,'permittedMarks':[0,3,6]}),
    ('crit',2,6,{'piece':1,'route':'chromate','note':1,'permittedMarks':[0,3,6]}),
    ('crit',[0,1],6,{'piece':2,'route':'permanganate','note':0,'permittedMarks':[0,3,6]}),
    ('crit',2,6,{'piece':2,'route':'permanganate','note':1,'permittedMarks':[0,3,6]})]},
 'Q11(d)(ii)':{'stem':[t(462)],'qfigure':_Y,'picture':False,'rows':[('pt',0,3),('ask',3,{'note':'[CH₃CHO/CH₃COOH……(−1)]','permittedMarks':[0,2,3]})],
    'solution':fig(27,(60,245,219,299),'The scheme shows full structural formulas for ethanal and ethanoic acid, each with all C, O and H atoms and bonds.')},
 'Q12(a)':{'split':[
  {'question':t(473,474,475),'stem':[],'rows':[('pt',0,2),('pt',1,2),('pt',2,2)]},
  {'question':t(477),'stem':[t(476)],'rows':[('pt',[3,4,5,6,7],6)]},
  {'question':t(478,479,480),'stem':[t(476)],'rows':[('pt',8,4)]},
  {'question':t(481,482),'stem':[],'rows':[('crit',[9,10],6,{'permittedMarks':[0,5,6],
    'note':'The scheme gives 5 for any correct example and 1 for its corresponding correct shape. Each shape must match the molecule named.'})]}
 ],'picture':False},
 'Q12(b)':{'question':t(493,494,495,496,497),'stem':[t(485),t(486,487,488,489,490,491,492)],'picture':False,
  'rows':[('any',[{'page':28,'cells':[box]} for box in [
    (56,498,77,510),(56,538,93,551),(56,578,90,591),(56,618,317,631),
    (56,632,295,645),(56,672,77,685),(56,712,514,725)]],7,[6,6,6,1,1,1,1])],
  'note':'The printed tariff is 3×6, 4×1: the first three correct components earn 6 each, and the next four earn 1 each (22 in total). All seven priced components remain together.'},
 'Q12(b)(i)':{'skip':True,'note':'The complete 22-mark joint answer is held on Q12(b).'},
 'Q12(b)(ii)':{'skip':True,'note':'The complete 22-mark joint answer is held on Q12(b).'},
})
# Final Q12(d): text/coordinate draft from physical scheme page30; visual source review completed 2026-12-15 00:01 UTC.
_HEAT=t(514,515,516)
_HEATDATA=t(518,519,520,521,522,523,524,525)
LEDGER['Q12(d)']={'split':[
 {'question':t(513).removeprefix('(d) '),'stem':[],'rows':[('crit',0,3,{'note':0,'permittedMarks':[0,2,3]}),('pt',1,3)]},
 {'question':t(517),'stem':[_HEAT,_HEATDATA],'rows':[
  reg(30,(132,237,437,252),3,route='equations'),reg(30,(105,251,427,266),3,route='equations'),
  reg(30,(90,265,427,280),3,route='equations'),reg(30,(84,279,419,294),3,route='equations'),
  ('crit',[7,8,9,10,11],12,{'route':'formation','permittedMarks':[0,3,6,9,12],
    'note':'The alternative method prints 3 marks for each of the three heat contributions and 3 for the final result; its combined product value earns 6. Alternative forms are scored once.'})]},
 {'question':t(526),'stem':[_HEAT,_HEATDATA],'rows':[('pt',12,2),('pt',13,2)]}
],'picture':False}
# Final partial-award audit against inspected source notes. Draft controls only.
LEDGER['Q1(g)']['rows']=[('crit',0,6,{'note':0,'permittedMarks':[0,3,6]})]
LEDGER['Q3(vi)']['split'][0]['rows'][-1]=('crit',2,3,{'note':0,'permittedMarks':[0,2,3]})
LEDGER['Q3(vi)']['split'][1]['rows']=[
 ('pt',3,3,{'route':'180-degree path'}),('pt',4,3,{'route':'180-degree path'}),
 ('pt',5,3,{'route':'180-degree path'}),
 reg(10,(88,40,393,58),3,route='90-degree partial',alone=True,
     note='The scheme allows this alternative for 3 marks in all; it is not added to the 180-degree route.')]
LEDGER['Q6(c)(i)']['rows']=[('crit',0,3,{'note':0,'permittedMarks':[0,2,3]})]
LEDGER['Q8(a)(iv)']['split'][0]['note']=('The scheme also allows a diagram showing both the ground and excited states for 6 marks overall. '
 'This card holds the separately printed 3-mark excited-state part; the ground-state part has its own 3-mark card.')
LEDGER['Q12(a)']['split'][0]['note']='The scheme prints δ²⁻ for the partially charged oxygen atom; that notation is retained as published.'
# Keep necessary noun context without repeating a neighbouring ask.
LEDGER['Q4(a)']['split'][1]['stem']=['the Celsius scale']
LEDGER['Q4(a)']['split'][2]['stem']=['the Celsius scale']
LEDGER['Q5(b)']['split'][2]['stem']=['a moving-coil galvanometer']
LEDGER['Q8(a)']['split'][2]['stem']=['In terms of atomic structure, what is meant by']
LEDGER['Q8(a)(vi)']['split'][1]['stem']=['a flame test on a salt of potassium']

# 15 December 2026: all144 deferred asks read for curriculum/Atlas filing.
LEDGER.setdefault('Q1(d)', {})['topic'] = 'physics-and-chemistry-1-3'
LEDGER.setdefault('Q1(l)', {})['topic'] = 'physics-and-chemistry-6-2'
LEDGER.setdefault('Q2(iii)', {})['topic'] = 'physics-and-chemistry-0-2'
LEDGER.setdefault('Q2(v)', {})['topic'] = 'physics-and-chemistry-0-0'
LEDGER.setdefault('Q5(c)', {})['topic'] = 'physics-and-chemistry-6-11'
LEDGER.setdefault('Q7(f)', {})['topic'] = 'physics-and-chemistry-8-1'
LEDGER.setdefault('Q7(g)', {})['topic'] = 'physics-and-chemistry-8-1'
LEDGER.setdefault('Q7(p)', {})['topic'] = 'physics-and-chemistry-8-4'
LEDGER.setdefault('Q9(a)(ii)', {})['topic'] = 'physics-and-chemistry-8-3'
LEDGER.setdefault('Q9(a)(iii)', {})['topic'] = 'physics-and-chemistry-8-3'
LEDGER.setdefault('Q11(d)(i)', {})['topic'] = 'physics-and-chemistry-8-4'
LEDGER.setdefault('Q11(d)(ii)', {})['topic'] = 'physics-and-chemistry-8-4'
LEDGER['Q5(a)']['split'][1]['topic'] = 'physics-and-chemistry-6-11'
LEDGER['Q5(a)']['split'][2]['topic'] = 'physics-and-chemistry-6-11'
LEDGER['Q5(b)']['split'][2]['topic'] = 'physics-and-chemistry-6-15'
LEDGER['Q6(a)(iii)']['split'][1]['topic'] = 'physics-and-chemistry-5-9'
LEDGER['Q6(b)']['split'][2]['topic'] = 'physics-and-chemistry-6-5'
LEDGER['Q12(a)']['split'][2]['topic'] = 'physics-and-chemistry-8-1'
LEDGER['Q12(a)']['split'][3]['topic'] = 'physics-and-chemistry-8-1'

# Alex approved the linked6-mark indicator exception on15December2026.
LINKED_INDICATOR_PAIR = "Q10(b)(i)–(ii)"
