from pathlib import Path
p=Path(__file__).with_name('pc_2022_hl_deferred.py')
s=p.read_text().split('# Source-reviewed Q10–Q12')[0]
s += '''# Source-reviewed Q10–Q12 (scheme24–29, paper10–11); Q12(d) still awaits page30.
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
 'Q11(a)':{'question':'hydrocarbon,','stem':['Explain the terms'],'rows':[('pt',[0],6,{'unit':'Q11(a)(i)'})],
   'picture':False},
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
'''
# Q11(a) is an inline census leaf; a split is needed to read the merged roman's source rows.
s=s.replace("'Q11(a)':{'question':'hydrocarbon,','stem':['Explain the terms'],'rows':[('pt',[0],6,{'unit':'Q11(a)(i)'})],\n   'picture':False}","'Q11(a)':{'split':[{'question':'hydrocarbon,','stem':['Explain the terms'],'roman':'i','rows':[('pt',0,6,{'unit':'Q11(a)(i)'})]}],'picture':False}")
p.write_text(s)
print('Q10–Q12 draft, except Q12(d), written')
