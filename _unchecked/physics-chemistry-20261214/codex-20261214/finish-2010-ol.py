from pathlib import Path
import sys,pprint
sys.path.insert(0,'scripts/markbank/authoring')
import pc_paper
p=pc_paper.Paper(2010,'ol')
def t(*ns):return ' '.join(p.segs[n].text for n in ns)
def row(n,m,**o):return ('pt',n,m,o) if o else ('pt',n,m)
def crit(n,m,**o):return ('crit',n,m,o) if o else ('crit',n,m)
def fig(page,rect,alt,**kw):return dict(page=page,rect=rect,alt=alt,**kw)
def g(question,rows,stem=None,**kw):return dict(question=question,rows=rows,stem=stem or [],**kw)
P='physics-and-chemistry-'
F11=fig(5,(240,420,375,597),'Figure 11: five straight parallel wavefronts approach a narrow gap in a barrier. An arrow shows the light travelling towards the gap.')
F12=fig(6,(170,129,423,250),'Figure 12: a battery, ammeter and two resistors marked 8 Ω and 12 Ω form a single series circuit.')
F13=fig(6,(160,530,465,680),'Figure 13: radiation leaves a shielded radioactive sample and passes between a positively charged plate above and a negatively charged plate below. X travels straight; Y bends towards the negative plate.',labels=[('X','the straight ray',True),('Y','the ray bending towards the negative plate',True)])
D={
'Q6(a)':dict(split=[
 g(t(194,195,196,197,198),[row(4,3),row(5,3),row(6,3,note=0)],[t(190),t(191,192,193)],by_mark=True),
 g(t(200),[crit(n,3) for n in range(7,13)]),
 g(t(201),[('any',[13],1,[6],{'sep':'/'})],[t(200)])],picture=False,topic=P+'0-4'),
'Q6(b)':dict(split=[
 g(t(205),[row(0,6)],[t(204)],qfigure=fig(5,(110,358,510,378),'The paper’s sentence about Figure 11, with monochromatic underlined.')),
 g(t(206),[('any',[1],1,[6],{'sep':','})]),
 g(t(209),[crit(2,3),crit(3,3)],[t(204)],qfigure=F11),
 g(t(210),[row(4,3)],[t(204)],qfigure=F11),
 g(t(214),[('any',[5],2,[9,3],{'sep':'/'})],[t(204),t(212,213)],qfigure=F11)],picture=False,topic=P+'5-5'),
'Q6(c)':dict(split=[
 g(t(217),[row(0,3),row(1,3),row(2,3,note=0)]),
 g(t(227),[row(3,3),row(4,3),row(5,3)],[t(219,220),t(225)],roman='i',qfigure=F12)],picture=False,topic=P+'6-11'),
'Q6(c)(ii)':dict(question=t(229),stem=[t(219,220),t(225)],rows=[('rp',1,3),row(0,3)],picture=False,qfigure=F12,topic=P+'6-11'),
'Q6(c)(iii)':dict(split=[
 g(t(230).split('(iii) ')[1],[row(0,3)],[t(219,220),t(225)],qfigure=F12),
 g(t(233),[row(1,6)],[t(219,220),t(232)],at='Q6(c)',qfigure=F12)],picture=False,topic=P+'6-11'),
'Q6(d)':dict(split=[
 g(t(238),[row(0,3),row(1,3),row(2,3)],[t(236,237)],qfigure=fig(6,(110,431,480,465),'The paper’s statement about radioactivity, with disintegration and nuclei underlined.')),
 g(t(247),[('any',[3,4],2,[6,3],{'note':'The answers are printed in the order X, Y; first correct earns 6, second 3.'})],[t(240,241)],qfigure=F13),
 g(t(249),[row(6,3,route='A'),row(7,3,route='A'),row(8,3,route='A'),row(9,6,route='B'),row(10,3,route='B')],[t(240,241)],qfigure={**F13,'labels':[(a,b,a=='Y') for a,b,_ in F13['labels']]}),
 g(t(250),[('any',[[11,12]],1,[6],{'sep':'/'})])],picture=False,topic=P+'7-6'),
'Q7(f)':dict(question=t(268),stem=[t(269)],rows=[row(1,3),row(2,3)],picture=False,topic=P+'8-5'),
'Q7(j)':dict(question=t(279),rows=[row([0,1],6,note='The scheme prints this working without individual mark cells. Q7’s equal-mark items carry 6 marks each; the two lines are scored together.')],picture=False,topic=P+'8-2')
}
# Q9 and Q12: scheme pp16 and 19; paper pp8 and 10.
acidstem=t(325).split('(i)')[0].strip()
acidq=t(325).split('(i) ')[1].split(' (ii) ')[0]
baseq=t(325).split('(ii) ')[1]
EQ9=fig(8,(138,532,332,559),'The printed equilibrium: HF + H₂O ⇌ F⁻ + H₃O⁺.')
reaction=fig(8,(110,512,395,560),'The paper’s instruction and equilibrium HF + H₂O ⇌ F⁻ + H₃O⁺.',prompt=True)
productstem=[t(337),t(338,339,340)]
D.update({
'Q9(a)':dict(split=[
 g(acidq,[row(0,3),row(1,3,note=0)],[acidstem],roman='i'),
 g(baseq,[row(2,3),row(3,3,note=1)],[acidstem],roman='ii'),
 g(t(328),[('any',[[4,5]],1,[6],{'sep':',','note':2})],[t(327)]),
 g(t(330),[row(7,6),row(8,3)],qfigure=reaction,solution=fig(16,(55,302,145,339),'The scheme’s acid answers HF / H₃O⁺ and base answers H₂O / F⁻.')),
 g(t(334),[('any',[9],1,[6],{'sep':'/'})],qfigure=EQ9)],picture=False,topic=P+'8-2'),
'Q9(b)':dict(split=[
 g(t(341).rsplit(' (12)',1)[0],[
 ('any',[[0,1],[2,3],[4,5]],3,[5,2,2],{'note':'For each of the three substances, claim its first correct name or formula: 5 for the first substance, then 2 each. A name and formula for the same substance count once in this row.'}),
 ('any',[[0,1],[2,3],[4,5]],3,[1,1,1],{'note':'Claim 1 for the remaining correct name or formula of each substance, after its other answer has been claimed above.'})],productstem),
 g(t(342).split('(i) ')[1].split(' (ii) ')[0],[row(8,6)],productstem+[t(342).split('(i)')[0].strip()],roman='i')],picture=False,topic=P+'8-2'),
'Q9(b)(ii)':dict(stem=productstem+[t(342).split('(i)')[0].strip()],picture=False,topic=P+'8-2'),
'Q9(b)(iii)':dict(stem=productstem+[t(344)],picture=False,topic=P+'8-2'),
'Q9(b)(iv)':dict(stem=productstem+[t(344)],picture=False,topic=P+'8-2'),
'Q12(b)(i)':dict(question=t(424),stem=[t(422)],rows=[('any',[1,0],2,[6,3])],
 note='The scheme reverses solid and liquid in its reprinted question. The paper labels the solid A and the liquid B; the answers here follow that order.',
 picture=False,qfigure=fig(10,(418,346.5,580,531),'Figure 16: a heated flask contains solid A and liquid B, with a thistle funnel through its stopper; gas passes through liquid C and into an upright gas jar.',labels=[('A','the solid in the flask',True),('B','the liquid in the heated flask',True),('C','the liquid in the wash bottle',False)]))
})
# Q8: six completed table cells, each carrying the printed 3 marks.
cellrows=[]
for atom,y0,y1 in [((134,341,160,363),343,363),((134,372,160,395),374,394)]:
 for head,answer in [((198,317,282,337),(232,y0,247,y1)),((296,317,370,337),(322,y0,343,y1)),((396,310,457,342),(418,y0,434,y1))]:
  cellrows.append(('cells',15,[atom,head,answer],3))
D.update({
'Q8':dict(split=[
 g(t(297),[row(0,3,note=0),row(1,3),row(2,3,note=1),row(3,3)],[t(296)],qfigure=fig(8,(82,53,505,73),'The paper’s sentence about boron, with compound and element underlined.')),
 g(t(299).split('(i) ')[1].split(' (ii) ')[0],[row(4,5),row(5,1)],[t(299).split('(i)')[0].strip()],roman='i')],picture=False,topic=P+'8-0'),
'Q8(ii)':dict(split=[
 g(t(299).split('(ii) ')[1],[row(0,3),row(1,3)],[t(299).split('(i)')[0].strip()]),
 g(t(301),cellrows,qfigure=fig(8,(107,145,489,247),'The paper’s blank boron table: columns Atom, Atomic number, Mass number, Number of neutrons; rows boron-10 and boron-11.'),solution=fig(15,(95,307,475,406),'The scheme’s completed table: boron-10 has atomic number 5, mass number 10 and 5 neutrons; boron-11 has atomic number 5, mass number 11 and 6 neutrons.'),at='Q8'),
 g(t(312,313,314),[row(3,6)],qfigure=fig(8,(82,265,377,289),'The paper asks what name is given to boron-10 and boron-11, both with atomic number 5.',prompt=True),at='Q8'),
 g(t(319),[row(n,3) for n in range(4,8)],[t(316,317,318)],qfigure=fig(8,(82,297,352,322),'The paper’s sample consists of 20% boron-10 and 80% boron-11, both with atomic number 5.'),at='Q8'),
 g(t(321),[row(9,6,piece=1,sep='/',route='A'),row(11,3,route='B'),crit(12,3,route='B')],at='Q8',topic=P+'8-0')],picture=False,topic=P+'8-0'),
'Q11':dict(split=[
 g(t(382),[row(0,3),row(1,3)],[t(381)],qfigure=fig(9,(82,404,438,425),'The paper’s sentence about ethanol made by hydration of ethene; hydration is underlined.')),
 g(t(384).split('(i) ')[1].split(' (ii) ')[0],[row(2,6)],[t(384).split('(i)')[0].strip()],roman='i')],picture=False,topic=P+'8-4'),
'Q11(ii)':dict(split=[
 g(t(384).split('(ii) ')[1],[row(0,6)],[t(384).split('(i)')[0].strip()]),
 g(t(386),[row(1,6)],at='Q11'),
 g(t(387),[row(2,3)],[t(386)],at='Q11'),
 g(t(389),[row(3,5),row(4,1)],at='Q11')],picture=False,topic=P+'8-4'),
'Q11(iii)':dict(question=t(391).split('(iii) ')[1].split(' (iv) ')[0],stem=[t(391).split('(iii)')[0].strip()],picture=False,topic=P+'8-4'),
'Q11(iv)':dict(split=[
 g(t(391).split('(iv) ')[1].rsplit(' (12)',1)[0],[row(0,3),row(1,3)],[t(391).split('(iii)')[0].strip()]),
 g(t(395),[row(2,3),row(3,6)],[t(392,393,394)],at='Q11'),
 g(t(399,400),[row(4,3),row(5,3)],[t(392,393,394),t(397)],roman='v')],picture=False,topic=P+'8-4'),
'Q11(vi)':dict(question=t(401,402).split('(vi) ')[1],stem=[t(392,393,394),t(397)],picture=False,topic=P+'8-4')
})
# Final source review: independently priced peroxide asks and full calculation context;
# the pipette's printed comma-separated choices, not its two wrapped typesetting lines.
F15=fig(9,(421,72,551,280),'Figure 15: apparatus A is a graduated tube with a tap, B has a central bulb marked 20 cm³, and C is a conical vessel.')
titration=[t(349),t(352)]
peroxide=[t(408,409)]
D.update({
'Q10':dict(question=t(350),stem=[t(349)],picture=False,qfigure=fig(9,(82,53,510,73),'The paper’s titration sentence, with standardise and solution underlined.')),
'Q10(i)':dict(stem=titration,picture=False,qfigure=F15),
'Q10(ii)':dict(stem=titration,picture=False,qfigure=F15),
'Q10(iii)':dict(stem=titration,rows=[('any',[[0,1]],2,[6,3],{'sep':','})],picture=False,qfigure=F15),
'Q10(iv)':dict(stem=[t(349),t(376,377)]),
'Q10(vi)':dict(question=t(378),stem=[t(349),t(374,375).split('(vi) ')[1],t(376,377)],rows=[('region',17,[(56,638,190,668)],3),('region',17,[(56,685,190,715)],3),row(4,3)],picture=False,solution=fig(17,(56,638,190,731),'The scheme’s three calculation lines: acid quantity, base quantity, and 28.05 ÷ 20 = 1.4(025).')),
'Q12(a)':dict(split=[
 g(t(407),[row(0,3),row(1,3)]),
 g(t(410),[('any',[2],1,[6],{'sep':','})],peroxide),
 g(t(412),[row(4,6),row(5,3)],peroxide)],picture=False,topic=P+'8-5'),
'Q12(a)(i)':dict(question=t(416),stem=peroxide+[t(414),t(420)],picture=False,topic=P+'8-5'),
'Q12(a)(ii)':dict(question=t(418),stem=peroxide+[t(414),t(420)],picture=False,topic=P+'8-5'),
'Q12(b)(ii)':dict(question=t(427),stem=[t(422)],picture=False,qfigure={**D['Q12(b)(i)']['qfigure'],'labels':[('A','the solid in the flask',False),('B','the liquid in the heated flask',False),('C','the liquid in the wash bottle',True)]}),
'Q12(c)':dict(split=[
 g(t(444),[row(n,3) for n in range(4)],[t(443)],qfigure=fig(10,(110,553,391,573),'The paper’s sentence about a car battery, with Oxidation and reduction underlined.')),
 g(t(446,447),[row(4,6),row(5,3)],[t(449)]),
 g(t(451),[row(6,3),row(7,3)],[t(450)]),
 g(t(453,454),[row(8,3),row(9,3)],[t(450)])],picture=False,topic=P+'8-3'),
})
for roman in ['iii','iv','v']:
 D.setdefault('Q12(b)('+roman+')',{})['stem']=[t(422)]
# Source-read syllabus topics. Keep formula, figure and scoring specifications.
for _label,_suffix in [('Q9(b)(iii)','8-1'),('Q9(b)(iv)','8-1'),('Q11(vi)','8-5')]:
 D.setdefault(_label,{})['topic']=P+_suffix
for _g in D['Q11(iv)']['split']:
 _g['topic']=P+'8-5'
path=Path('scripts/markbank/authoring/pc_2010_ol.py')
base=path.read_text().split('\n# Codex source-reviewed continuation')[0]
footer="\nfor _label,_suffix in {'Q7(d)':'8-0','Q7(l)':'8-3'}.items():\n    LEDGER.setdefault(_label,{})['topic']='physics-and-chemistry-'+_suffix\n"
footer += "\n# Own-context continuation review: retain the source fragment, not its preceding instruction.\n_w=LEDGER['Q3']['split'][5]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Describe '), ('Q3',5,_w['stem'])\n_w['stem']=[_w['stem'][0][9:]]\n_w=LEDGER['Q5']['split'][2]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Give two '), ('Q5',2,_w['stem'])\n_w['stem']=[_w['stem'][0][9:]]\n_w=LEDGER['Q6(a)']['split'][2]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Describe '), ('Q6(a)',2,_w['stem'])\n_w['stem']=[_w['stem'][0][9:]]\n_w=LEDGER['Q11(ii)']['split'][2]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q11(ii)',2,_w['stem'])\n_w['stem']=[_w['stem'][0][5:]]\n"
path.write_text(base+'\n# Codex source-reviewed continuation — 14 December 2026.\nLEDGER.update('+pprint.pformat(D,width=110,sort_dicts=False)+')\n'+footer)
