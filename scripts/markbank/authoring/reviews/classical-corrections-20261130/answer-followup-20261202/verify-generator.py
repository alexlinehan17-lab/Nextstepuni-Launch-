import json,sys
from pathlib import Path
sys.path.insert(0,'scripts/markbank/authoring')
import cl_all
r=Path('scripts/markbank/authoring/reviews/classical-corrections-20261130/answer-followup-20261202')
strip=lambda c:{k:v for k,v in c.items() if k!='coversAsks'}
generated={c['id']:strip(c) for c in cl_all.build()[0]};current={c['id']:strip(c) for c in json.loads(Path('scripts/markbank/authored/classical-studies.json').read_text())};assert len(generated)==len(current)==516 and set(generated)==set(current)
differences=sorted(i for i in current if current[i]!=generated[i]);assert differences==['clas-2023-hl-q1b','clas-2023-hl-q8b','clas-2023-hl-q9b','clas-2024-ol-q1c','clas-2025-ol-q10c'],differences
report={'generated':516,'current':516,'unchangedManualExceptions':differences,'answerFollowupAndParagraphsReproduced':True,'manifestNotReplaced':True}
(r/'generator-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
