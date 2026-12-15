import subprocess,os
from pathlib import Path
root=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
out=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/codex-20261214')
def g(*args,env=None):return subprocess.check_output(['git',*args],cwd=root,env=env,text=True).strip()
branch='refs/heads/wip/codex-pc-ledgers-20261214';prev=g('rev-parse',branch)
env=dict(os.environ,GIT_INDEX_FILE=str(out/'snapshot-current.index'))
g('read-tree','HEAD',env=env)
files=['scripts/markbank/authoring/'+f for f in ['pc_all.py','pc_scheme.py']]+[f'scripts/markbank/authoring/pc_{y}_{l}.py' for y in range(2010,2014) for l in ['hl','ol']]
files += [str(p.relative_to(root)) for p in (root/'public/exam-figures/physics-and-chemistry/markbank').glob('physics-and-chemistry-201[0-3]-*.png')]
g('add','--',*files,env=env);tree=g('write-tree',env=env)
commit=g('commit-tree',tree,'-p',prev,'-m','UNCHECKED WIP SNAPSHOT: all 2010–2013 source reviews and crop-context repairs; never merge as-is')
g('update-ref',branch,commit,prev)
(out/'snapshot.txt').write_text(f'{commit}\n{len(files)} named files. Never merge as-is. All 2010–2013 text/formula reviews complete. Printed cuts are prepared outside the release tree; actual generated-cut comparison and app captures still owed.\n')
print(commit,len(files))
g('push','origin',branch)
