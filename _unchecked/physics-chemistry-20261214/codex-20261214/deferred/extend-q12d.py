from pathlib import Path
p=Path(__file__).with_name('pc_2022_hl_deferred.py')
s=p.read_text().split('# Final Q12(d)')[0]
s += '''# Final Q12(d): text/coordinate draft from physical scheme page30; visual source review completed 2026-12-15 00:01 UTC.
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
'''
p.write_text(s)
print('Q12(d) source-coordinate draft written; scheme30 visually inspected')
