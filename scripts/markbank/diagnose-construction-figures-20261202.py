"""Retain exact PDF replay diagnostics when the required source test fails."""
import hashlib
import json
import platform
import sys
from pathlib import Path
import fitz
from PIL import Image, ImageChops
sys.path.insert(0, str(Path(__file__).parent / 'authoring'))
import construction_2011_higher as paper
import construction_figures as figures
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
records = []
for key, spec in paper.FIGURES.items():
    path = figures.R / 'public/exam-figures/construction-studies/markbank' / f'construction-studies-2011-HL-{key}.png'
    fresh = figures.render(figures.panels_of(spec)); saved = Image.open(path).convert('RGB')
    diff = ImageChops.difference(fresh, saved) if fresh.size == saved.size else None
    equal = fresh.size == saved.size and diff.getbbox() is None
    records.append(dict(key=key, equal=equal, freshSize=fresh.size, savedSize=saved.size,
        bbox=None if diff is None else diff.getbbox(), savedSha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        panels=figures.panels_of(spec)))
    if not equal:
        fresh.save(out / f'{key}-fresh.png'); saved.save(out / f'{key}-saved.png')
        if diff is not None: diff.save(out / f'{key}-difference.png')
report = dict(python=sys.version, platform=platform.platform(), renderer=fitz.__doc__, figures=records)
(out / 'replay.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
