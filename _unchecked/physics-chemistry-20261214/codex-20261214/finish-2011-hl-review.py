from pathlib import Path
path=Path('scripts/markbank/authoring/pc_2011_hl.py')
base=path.read_text().split('\n# Codex final source-formula review')[0]
extra='''
# Codex final source-formula review — 14 December 2026.
# Coordinates select the scheme's own type; raster-only workings remain in
# their inspected source figures beside the printed, priced answer rows.
def _region(page,boxes,marks,**opts):return ('region',page,boxes,marks,opts)
LEDGER['Q1(e)']['rows']=[('any',[{'page':3,'region':[b]} for b in [(55,395,105,409),(106,395,228,409),(229,395,308,409),(309,395,465,409),(86,408,108,423)]],2,[5,1])]
LEDGER['Q1(h)']['rows'][0]=_region(3,[(55,675,160,709)],3)
LEDGER['Q1(k)']['rows']=[('pt',0,3,{'route':'words'}),('pt',1,3,{'piece':1,'route':'words'}),_region(4,[(55,195,66,210)],3,route='formula'),_region(4,[(55,209,183,240)],3,route='formula')]
LEDGER['Q1(k)'].pop('note',None)
LEDGER['Q3(a)']['split'][0]['rows'][2]=_region(7,[(193,110,495,145)],3,route='ratio')
_w=LEDGER['Q5(a)']['split'][1]
_w['rows']=[('pt',1,3,{'route':'words'}),('pt',2,3,{'route':'words','note':0}),_region(11,[(80,222,215,252)],6,route='formula',note='[omit to explain F, Q, d //omit to explain F, Q d, k (–1)] [square omitted (–3)]')]
_w.pop('note',None)
_w=LEDGER['Q5(b)']['split'][0]
_w['rows']=[('pt',0,3,{'piece':1,'route':'words'}),('pt',1,3,{'piece':1,'route':'words'}),_region(12,[(80,155,145,192)],6,route='formula',note='[omit to explain Q, V (–1)]')]
_w.pop('note',None)
_w=LEDGER['Q6(a)(i)']['split'][0]
_w['rows']=[('pt',0,3,{'route':'words'}),('pt',1,3,{'route':'words','note':0}),_region(13,[(55,237,137,264)],6,route='formula',note='[omit to explain v and t or F and m (–1)]')]
_w.pop('note',None)
LEDGER['Q6(b)']['split'][1]['rows'][1]=_region(14,[(55,230,220,260)],3)
LEDGER['Q6(c)']['split'][2]['rows'][1]=_region(15,[(55,302,200,335)],3)
LEDGER['Q6(c)(ii)']['split'][0]['rows']=[_region(15,[(55,566,88,598)],3),_region(15,[(55,604,112,637)],3,note='The answer is retained as printed in the scheme. Its calculation uses the combined parallel resistance, although the question asks for the current through each lamp. [correct unit must appear here in at least one of these current answers; no unit or incorrect unit in (–1)]')]
for _g in LEDGER['Q7(a)']['split']:
    _g['qfigure']=dict(page=6,rect=(319,144,412,164),alt='The paper specifies an atom of iron with mass number 56 and atomic number 26.')
LEDGER['Q7(g)']['split'][1]['qfigure']=dict(page=6,rect=(270,333,400,355),prompt=True,alt='The paper asks for the conjugate base of NH₄⁺.')
LEDGER['Q9(e)(i)']['rows'][0]=_region(22,[(85,490,470,522)],3)
LEDGER['Q12(c)(i)']['rows'][1]=_region(28,[(55,300,150,328)],3)
'''
extra += "\n# Own-context continuation review: retain the source fragment, not its preceding instruction.\n_w=LEDGER['Q2(ii)']['split'][9]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Calculate '), ('Q2(ii)',9,_w['stem'])\n_w['stem']=[_w['stem'][0][10:]]\n_w=LEDGER['Q6(b)']['split'][4]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q6(b)',4,_w['stem'])\n_w['stem']=[_w['stem'][0][5:]]\n_w=LEDGER['Q11(d)']['split'][2]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q11(d)',2,_w['stem'])\n_w['stem']=[_w['stem'][0][5:]]\n_w=LEDGER['Q11(e)']['split'][1]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('What are the products when '), ('Q11(e)',1,_w['stem'])\n_w['stem']=[_w['stem'][0][27:]]\n_w=LEDGER['Q11(e)']['split'][2]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('What are the products when '), ('Q11(e)',2,_w['stem'])\n_w['stem']=[_w['stem'][0][27:]]\n"
path.write_text(base+extra)
