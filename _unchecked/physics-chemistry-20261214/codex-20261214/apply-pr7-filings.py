"""Apply the 75 read-ask filing decisions only on the fresh PR7 release branch."""
import json,subprocess,sys
from pathlib import Path
R=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');O=Path(__file__).parent
assert 'pc-2010-2011-' in subprocess.check_output(['git','branch','--show-current'],cwd=R,text=True)
sys.path.insert(0,str(R/'scripts/markbank/authoring'));import pc_all
rows=json.loads((O/'pr7-explicit-filing-decisions.json').read_text());assert len(rows)==75
assert all(k.startswith(('pc-2010-','pc-2011-')) and v[0] in pc_all.HEADING_VOCAB for k,v in rows.items())
existing=set(rows)&set(pc_all.FILING_READ)
if existing:
    assert existing==set(rows) and all(tuple(v)==pc_all.FILING_READ[k] for k,v in rows.items())
    print('All 75 reviewed choices already present; no rewrite.')
else:
    p=R/'scripts/markbank/authoring/pc_all.py';s=p.read_text();anchor='FILING_READ = {\n';assert s.count(anchor)==1
    block='    # 2010/2011: all 604 asks read; these headings follow the actual task.\n'
    block+=''.join('    '+repr(k)+': '+repr(tuple(v))+',\n' for k,v in rows.items())
    s=s.replace(anchor,anchor+block);compile(s,str(p),'exec');p.write_text(s)
    print('Added 75 explicit, reviewed 2010/2011 filing choices.')
