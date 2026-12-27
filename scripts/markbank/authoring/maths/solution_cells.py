"""Reproduce the reviewed Mathematics solution images from the SEC scheme pages.

Run from the root with the local Paper Trail corpus. The catalogue holds the
accessible descriptions. The cells file identifies only the images to replace.
"""
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import fitz
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[4]
SOURCES = ROOT / 'scripts/markbank/authored'
DPI = 200


def crop(page, box):
    # Physical PDF points. Use the same sample grid across neighbouring cells.
    x0, y0, x1, y1 = [round(x * DPI / 72) for x in box]
    tile = page.crop((x0, y0, x1, y1))
    # Whitespace beyond the printed ink does not belong to an adjacent column.
    ink = ImageChops.invert(tile.convert('L')).point(lambda v: 255 if v > 30 else 0).getbbox()
    if ink is None:
        raise ValueError(f'No solution on {box}')
    return tile.crop(ink)


def render(doc, cells):
    parts = []
    for p, *box in cells:
        pix = doc[p - 1].get_pixmap(dpi=DPI, colorspace=fitz.csRGB, alpha=False)
        image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
        parts.append(crop(image, box))
    # Consecutive rows and page continuations remain in order, at the same scale.
    margin = 14
    # A one-digit answer should not be magnified to the width of the card.
    natural_width = max(part.width for part in parts) + margin * 2
    width = max(288, natural_width)
    left = margin + (width - natural_width) // 2
    height = sum(part.height for part in parts) + margin * (len(parts) + 1)
    result = Image.new('RGB', (width, height), 'white')
    top = margin
    for part in parts:
        result.paste(part, (left, top))
        top += part.height + margin
    return result


def generate():
    blocks = json.loads((SOURCES / 'maths-solution-cells.json').read_text())
    catalogue = {item['file']: item for item in json.loads(
        (SOURCES / 'maths-solution-figures-catalogue.json').read_text())}
    changed = []
    for source in blocks:
        pdf = ROOT / 'paper-trail-corpus' / source['path']
        if hashlib.sha256(pdf.read_bytes()).hexdigest() != source['sha256']:
            raise ValueError(f'Review the source coordinates again for {pdf.name}')
        with fitz.open(pdf) as doc:
            for task in source['tasks']:
                item = catalogue[task['file']]
                _, year, level, *_ = task['id'].split('-')
                folder = ROOT / 'exam-papers/maths/figures' / f'{year}-{level}'
                folder.mkdir(parents=True, exist_ok=True)
                result = render(doc, task['cells'])
                result.save(folder / item['file'], dpi=(DPI, DPI))
                changed.append(item)
    return changed


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        changed_catalogue = Path(work) / 'solutions.json'
        changed_catalogue.write_text(json.dumps(generate(), ensure_ascii=False))
        subprocess.run(['node', 'scripts/markbank/bind-figures.mjs', str(changed_catalogue),
                        '--replace'], cwd=ROOT, check=True)
