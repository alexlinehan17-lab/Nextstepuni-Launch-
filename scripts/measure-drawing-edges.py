#!/usr/bin/env python3
"""Where each drawing begins and ends in its file, written to data/drawingEdges.ts.

The picture files leave different room round each drawing, so drawings that must line up in a box are cut to their
own edges (components/ui/Drawing.tsx). Run this after adding or replacing a picture listed here:
    python3 scripts/measure-drawing-edges.py
"""
import glob, re
from PIL import Image

dark = dict(re.findall(r'"([^"]+)": "([^"]+)"', open('data/darkArtwork.ts').read()))
subjects = re.findall(r'''["'](/assets/star-crew/subjects/[^"']+)["']''', open('data/subjectStarCrew.ts').read())
pictures = ([p[len('public'):] for p in sorted(glob.glob('public/icons/north-star/vision/*.png'))]
            + ['/assets/training/north-star-compass.png']
            + [f'/assets/star-crew/companions/{n}.png' for n in ('wayfinder', 'thinker')]
            + ['/assets/star-crew/personal/07-maker.png']
            + sorted(set(subjects)))
lines = []
for src in pictures:
    image = Image.open('public' + dark.get(src, src)).convert('RGBA')
    box = image.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()
    left, top, right, bottom = box
    w, h = image.size
    lines.append(f"  '{src}': [{w}, {h}, {left}, {top}, {right}, {bottom}],")
open('data/drawingEdges.ts', 'w').write(
    "/** Where each drawing begins and ends in its picture file: the file's width and height, then the drawing's left,\n"
    " * top, right and bottom, in px. Written by scripts/measure-drawing-edges.py; do not edit by hand. */\n"
    "export const DRAWING_EDGES: Readonly<Record<string, readonly [number, number, number, number, number, number]>> = {\n"
    + '\n'.join(lines) + '\n};\n')
print(len(lines), 'drawings;', sum(1 for l in lines if ', 0, 0, ' in l), 'fill their file')
