from pathlib import Path
p=Path(__file__).with_name('pc_2022_hl_deferred.py')
s=p.read_text().split('# Final partial-award audit')[0]
s += '''# Final partial-award audit against inspected source notes. Draft controls only.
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
'''
s += """# Keep necessary noun context without repeating a neighbouring ask.
LEDGER['Q4(a)']['split'][1]['stem']=['the Celsius scale']
LEDGER['Q4(a)']['split'][2]['stem']=['the Celsius scale']
LEDGER['Q5(b)']['split'][2]['stem']=['a moving-coil galvanometer']
LEDGER['Q8(a)']['split'][2]['stem']=['In terms of atomic structure, what is meant by']
LEDGER['Q8(a)(vi)']['split'][1]['stem']=['a flame test on a salt of potassium']
"""
p.write_text(s)
print('Partial-award audit notes added')
