"""UNRELEASED source review, 2022 deferred Higher. Loaded only by trial.py.

Scheme pages 3 and 5–10 and printed paper pages 2–3 inspected.
Remaining: Q3 onward, all crop renders, partial-credit controls, full review.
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
           'solution':fig(6,(323,302,505,419),'The scheme places positive signs over the conductor, with more concentrated around its pointed end.')},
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
           'picture':False,'solution':fig(8,(231,491,487,761),'The scheme shows incident and refracted rays through a rectangular glass block, with both angles labelled.')},
 'Q3(v)':{'stem':[t(102,103,104)],'rows':[('pt',list(range(7)),3)]+[('pt',i,3) for i in range(7,12)],
          'picture':False,'qfigure':fig(3,(94,444,502,510),'The printed table gives six pairs of incidence and refraction angles in degrees.'),
          'solution':fig(9,(109,256,514,511),'The scheme plots sine of incidence against sine of refraction with a straight line through the origin.')},
 'Q3(vi)':{'split':[
   {'question':t(128),'stem':[t(102,103,104),t(125)],'rows':[('pt',0,3),('pt',1,3),('pt',2,3,{'note':0})],
    'picture':False,'qfigure':fig(3,(94,444,502,510),'The printed table gives six pairs of incidence and refraction angles in degrees.'),
    'solution':fig(9,(109,256,514,511),'The scheme’s sine graph supplies the slope for the refractive index.')},
   {'question':t(130,131,132).removeprefix('(vii) '),'roman':'vii','stem':[],
    'rows':[('pt',3,3),('pt',4,3),('pt',5,3,{'note':1})],'picture':False,
    'qfigure':fig(3,(224,672,380,766),'Figure 4: a right-angled isosceles prism.'),
    'solution':fig(9,(315,700,479,840),'Figure 4 completed: the ray undergoes two internal reflections and leaves in the opposite direction.')}
 ],'picture':False},
}
