"""Local source pages for the later live fixes; does not change cards or readers."""
import sys,shutil,json,hashlib
from pathlib import Path
import fitz
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');OUT=Path(__file__).parent/'source-pages';OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT/'scripts/markbank/authoring'));import pc_scheme
manifest=[]
for year in [2026,2025]:
 for level in ['hl','ol']:
  path=Path(pc_scheme.paper_path(year,level));doc=fitz.open(path)
  for n in range(2,len(doc)+1):
   if len(doc[n-1].get_text().strip())<30:continue
   name=f'{year}-{level}-paper{n}.png';p=OUT/name
   if not p.exists():
    if shutil.disk_usage(ROOT).free<8*1024**3:raise SystemExit(75)
    doc[n-1].get_pixmap(matrix=fitz.Matrix(1.3,1.3)).save(p)
   manifest.append({'image':name,'source':str(path),'page':n})
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2));print('Source pages ready',len(manifest))
