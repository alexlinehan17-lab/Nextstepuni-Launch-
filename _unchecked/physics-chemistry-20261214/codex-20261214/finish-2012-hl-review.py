from pathlib import Path
path=Path('scripts/markbank/authoring/pc_2012_hl.py')
base=path.read_text().split('\n# Codex final source-formula review')[0]
extra='''
# Codex final source-formula review — 14 December 2026.
# Formula rows are source regions, never a repeated question as a placeholder.
def _region(page,boxes,marks,**opts):return ('region',page,boxes,marks,opts)
LEDGER['Q1(f)']['rows']=[('any',[{'page':4,'region':b} for b in [[(83,506,175,521)],[(176,506,299,521)],[(300,506,415,521)],[(416,506,515,521),(83,518,140,534)],[(141,518,306,534)],[(307,518,424,534)],[(425,518,467,534),(83,530,142,547)],[(149,530,389,547)],[(390,530,432,547)]]],2,[5,1])]
LEDGER['Q2(ii)']['split'][5]['rows']=[_region(7,[(82,210,194,246)],3),_region(7,[(82,244,195,280)],3,note='[no unit or incorrect unit (–1)] [accept s = ½(v + u)t followed by v = u + at to give answers to (i) and (ii) in reverse order]')]
LEDGER['Q2(iv)']['split'][0]['rows']=[_region(7,[(83,401,289,441)],3),_region(7,[(82,438,366,478)],3,note='[no unit or incorrect unit (–1)] [negative sign (–1)]')]
LEDGER['Q3(a)']['rows'][2]=_region(8,[(82,133,515,168)],3)
LEDGER['Q3(c)']['rows'][-1]=_region(8,[(82,368,489,402),(82,401,436,417)],3,note='[approximate method …6 max]')
_w=LEDGER['Q6(a)']['split'][0]
_w['rows']=[('pt',0,3,{'route':'words'}),('pt',1,3,{'route':'words','note':0}),_region(14,[(54,235,180,270)],6,route='formula',note='[square omitted (–3)][sum instead of product of masses (–3)][omit to explain F, G, m, d (–1)] [relationship between g and G …3]')]
_w.pop('note',None)
LEDGER['Q6(a)']['split'][1]['rows'][-1]=_region(14,[(54,408,530,441),(54,440,210,459)],3)
LEDGER['Q6(a)']['split'][2]['rows']=[_region(14,[(54,502,121,540)],3,route='formula'),('pt',18,3,{'route':'formula','note':3}),_region(14,[(55,568,147,601)],3,route='substitution'),('pt',18,3,{'route':'substitution','note':3})]
LEDGER['Q6(b)']['split'][3]['rows'][1]=_region(15,[(54,359,222,391)],3,route='f',note='[incorrect multiple (–1)]')
LEDGER['Q6(c)(ii)']['split'][3]['rows']=[_region(16,[(54,667,102,704)],3),_region(16,[(54,702,160,737)],3,note='[inverted, 22 turns ….3]')]
for _g in LEDGER['Q8(d)']['split'][1:]:
    # Keep the source's description of the bonds without repeating the
    # separately priced instruction to identify them.
    _g['stem']=[LEDGER['Q8(d)']['split'][0]['question'].split('the type of ',1)[1]]
    _g['qfigure']=_FIG12
LEDGER['Q9(f)(i)']['rows'][0]=_region(23,[(106,231,500,264)],3)
LEDGER['Q9(g)']['rows'][0]=_region(23,[(83,426,151,459)],3,route='formula')
LEDGER['Q12(b)']['split'][2]['stem']=['according to Brønsted-Lowry theory.']
'''
extra += "\n# Keep every given quantity, but remove a preceding calculation instruction.\nLEDGER['Q6(a)']['split'][3]['stem']=[LEDGER['Q6(a)']['split'][2]['question'].removeprefix('Calculate ')]\n_g=LEDGER['Q6(b)']['split'][4]\n_g['stem']=[LEDGER['Q6(b)']['split'][3]['question'].split('the energy of ',1)[1]]\n_g['qfigure']=dict(_g['qfigure'],rect=(189,256,441,272),alt='The printed photon context, with the words monochromatic light underlined; the preceding calculation instruction is omitted.')\n"
path.write_text(base+extra)
