import sys, types, subprocess, runpy
from pathlib import Path
mode, output, *sits = sys.argv[1:]
root = Path.cwd()
sys.path.insert(0,str(root/'scripts/markbank/authoring'))
if mode == 'before':
    src=subprocess.check_output(['git','show','305d9dd006:scripts/markbank/authoring/pc_scheme.py'],text=True)
    mod=types.ModuleType('pc_scheme')
    mod.__file__=str(root/'scripts/markbank/authoring/pc_scheme.py')
    sys.modules['pc_scheme']=mod
    exec(compile(src,mod.__file__,'exec'),mod.__dict__)
script='/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/physics-chemistry/cuts-20261212/usnap.py'
sys.argv=[script,output,*sits]
runpy.run_path(script,run_name='__main__')
