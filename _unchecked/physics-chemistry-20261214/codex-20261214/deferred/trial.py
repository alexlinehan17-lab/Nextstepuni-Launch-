"""Read-only deferred trial. Never write a release from this isolated override."""
import sys,runpy,json,os
from pathlib import Path
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
HERE=Path(__file__).parent
os.chdir(ROOT)
sys.path[:0]=[str(HERE),str(ROOT/'scripts/markbank/authoring')]
import paper,paper_census,pc_scheme
paper.INLINE_SENTENCE_MARKERS[('physics-and-chemistry',2022,'hl')]=json.loads((HERE/'inline-proposal.json').read_text())
def own_leaves(self):
    if not hasattr(self,'_leaf3'):
        parts,texts,_=paper_census.census_merged(pc_scheme.SUBJECT,self.year,self.level,files=[pc_scheme.paper_path(self.year,self.level,self.deferred)] if self.deferred else None)
        self._leaf3={tuple(k[-3:]) for k in paper_census.leaves_of(parts)}
        self._leaf_text={tuple(k[-3:]):' '.join(t) if isinstance(t,list) else (t or '') for k,t in texts.items()}
    return self._leaf3
pc_scheme.Scheme._leaves=own_leaves
assert '--write' not in sys.argv,'Trial does not write release files'
if __name__=='__main__':
    sys.argv=['pc_all.py','2022','hl','--deferred']+sys.argv[1:]
    runpy.run_path(str(ROOT/'scripts/markbank/authoring/pc_all.py'),run_name='__main__')
