"""Render the newly reported 2021 B1 source, through tools/heavy.sh."""
from pathlib import Path
import datetime
import hashlib
import json
import fitz

out = Path(__file__).resolve().parent / 'lcvp-2021-followup'
out.mkdir(exist_ok=True)
source = Path('/Users/alexlinehan/Documents/Nextstepuni-Launch-/paper-trail-corpus/exampapers/2021/LC462CLP000EV.pdf')
with fitz.open(source) as doc:
    page = doc[10]
    page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False).save(out / 'paper-page-11.png')
    (out / 'paper-page-11.txt').write_text(page.get_text())
    (out / 'paper-page-11-spans.json').write_text(json.dumps(page.get_text('dict'), ensure_ascii=False, indent=2) + '\n')
(out / 'source.json').write_text(json.dumps({
    'source': str(source), 'page': 11,
    'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'reportedBy': 'Card-faults agent 2, STATUS.md 29 November 20:04 UTC',
    'independentReadingClaimed': False,
}, indent=2) + '\n')
print('Rendered original 2021 LCVP page 11.')
