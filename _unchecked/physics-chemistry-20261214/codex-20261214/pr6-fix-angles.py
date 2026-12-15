import json,shutil,subprocess,sys
from pathlib import Path
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry');OUT=Path(__file__).parent
if shutil.disk_usage(ROOT).free<8*1024**3:raise SystemExit(75)
subprocess.run([sys.executable,'scripts/markbank/authoring/pc_all.py','2012','ol','--write'],cwd=ROOT,check=True)
before=json.loads((OUT/'pr6-figures-before-angle-fix.json').read_text())
after=json.loads((ROOT/'components/MarkBank/figures-physics-and-chemistry.json').read_text())
changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
assert changed=={'physics-and-chemistry-2012-ol-q3-i-scheme','physics-and-chemistry-2012-ol-q3-ii-scheme'},changed
print('Only the two angle solution figures changed',flush=True)
with (OUT/'pr6-deck-angle-fix.log').open('w') as f:subprocess.run(['node','scripts/markbank/build-deck.mjs','scripts/markbank/authored/physics-and-chemistry.json'],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
log=(OUT/'pr6-deck-angle-fix.log').read_text();assert 'built 4209 cards, dropped 0' in log,log[:1600]
print('All 4209 cards built; zero dropped',flush=True)
