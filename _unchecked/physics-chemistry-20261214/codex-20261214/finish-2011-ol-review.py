from pathlib import Path
path=Path('scripts/markbank/authoring/pc_2011_ol.py')
base=path.read_text().split('\n# Codex final source-formula review')[0]
base=base.replace("Q7(b)'s two romans, priced\ntogether \"2×3\", are one card; so are Q9(b)'s (i) and (ii), priced \"first correct…6, second correct…3\".","Q7(b)'s two romans each print their own …3 and are separate cards. Q9(b)'s (i) and (ii), priced\n\"first correct…6, second correct…3\", stay together.")
extra='''
# Codex final source-formula review — 14 December 2026.
def _region(page,boxes,marks,**opts):return ('region',page,boxes,marks,opts)
LEDGER['Q3']['split'][1]['rows']=[('any',[{'page':7,'region':b} for b in [[(45,272,78,285)],[(81,272,154,285)],[(155,272,235,285)],[(236,272,371,285),(371,272,470,285),(471,272,523,285),(45,285,95,299)],[(102,285,318,299)],[(325,285,418,299)]]],2,[6,6])]
_w=LEDGER['Q3']['split'][3]
_w['rows']=[_region(7,[(45,525,99,556)],3,route='calculation'),_region(7,[(45,558,99,589)],3,route='calculation'),_region(7,[(45,589,119,622)],3,route='calculation'),('pt',11,3,{'piece':2,'sep':' / ','route':'diagram'}),('pt',13,3,{'piece':2,'sep':' / ','route':'diagram'}),('pt',14,3,{'piece':2,'sep':' / ','route':'diagram'}),('pt',15,3,{'note':7})]
_w.pop('note',None)
# The two symbol headings each print 2×3. Keep the repeated roman run at
# Q4, with one own-ask crop per symbol; each hole removes only its neighbour.
LEDGER['Q4(i)']['split'].append(dict(stem=[],question='What do the symbols (i) X',at='Q4',rows=[('pt',3,3),('pt',4,3)],qfigure=dict(_Q4EQ,holes=[(215,261,263,281)],alt='The equation and the paper’s question asking what Xθ represents.')))
LEDGER['Q4(ii)']['split'][-1]=dict(stem=[],question='X , represent?',at='Q4',rows=[('pt',21,3),('pt',22,3)],qfigure=dict(_Q4EQ,holes=[(177,261,215,281)],alt='The equation and the paper’s question asking what X100 represents.'))
LEDGER['Q5(a)(ii)']['split'][0]['rows'][0]=_region(10,[(44,529,114,559)],3)
LEDGER['Q5(b)']['split'][3]['rows'][0]=_region(11,[(45,309,155,346)],3)
LEDGER['Q5(b)']['split'][3]['rows'][1]=('pt',11,3,{'note':'The answer and its voltage label are retained as printed in the scheme, although the question asks for a number of turns. The scheme’s bracketed alternative working is shown below.'})
_nuclide=dict(page=7,rect=(279,178,393,199),alt='The paper specifies an atom of boron with mass number 11 and atomic number 5.')
LEDGER['Q7(b)']=dict(picture=False,split=[dict(question='How many (i) protons,',roman='i',rows=[('pt',0,3,{'unit':'Q7(b)(i)'})],qfigure=_nuclide),dict(stem=['How many'],question='neutrons, are in an atom of B',roman='ii',rows=[('pt',0,3,{'unit':'Q7(b)(ii)','note':'[reversed …3]'})],qfigure=_nuclide)])
LEDGER['Q10(viii)']['rows'][0]=_region(19,[(45,670,137,709)],3)
LEDGER['Q10(viii)']['rows'][1]=_region(19,[(45,712,205,747)],3)
'''
extra += "\n# Own-context continuation review: retain the source fragment, not its preceding instruction.\n_w=LEDGER['Q8(ii)']['split'][4]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('State '), ('Q8(ii)',4,_w['stem'])\n_w['stem']=[_w['stem'][0][6:]]\n_w=LEDGER['Q9(a)']['split'][5]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Copy and complete '), ('Q9(a)',5,_w['stem'])\n_w['stem']=[_w['stem'][0][18:]]\n_w=LEDGER['Q11']['split'][4]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('Name '), ('Q11',4,_w['stem'])\n_w['stem']=[_w['stem'][0][5:]]\n_w['stem'].insert(0,_ETHYNE)\n_w=LEDGER['Q12(b)']['split'][3]\nassert len(_w['stem'])==1 and _w['stem'][0].startswith('What is observed when '), ('Q12(b)',3,_w['stem'])\n_w['stem']=[_w['stem'][0][22:]]\n"
path.write_text(base+extra)
