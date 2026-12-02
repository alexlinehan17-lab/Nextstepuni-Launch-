"""Render proposed own-task regions. Every new pixel still requires visual inspection."""
from pathlib import Path
import hashlib
import json
import fitz

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
sources = {s['role']: s for s in json.loads((OUT.parent / 'classical-studies-20261130/2024-ol/sources.json').read_text())}
specs = [
    ('q1-intro', 'paper', 3, [.09, .191, .91, .208]),
    # A printed prompt replaces the typed stem: include the complete introduction.
    ('q1a-question-grid', 'paper', 3, [.09, .191, .91, .350]),
    ('q1b-question', 'paper', 3, [.09, .361, .91, .396]),
    ('q2-intro', 'paper', 4, [.09, .091, .91, .108]),
    ('q2a-question', 'paper', 4, [.09, .122, .91, .158]),
    ('q2a-reader', 'paper', 4, [.09, .091, .91, .875]),
    ('q3-intro', 'paper', 6, [.09, .091, .91, .108]),
    ('q3a-question', 'paper', 6, [.09, .127, .91, .143]),
    ('q4-intro', 'paper', 7, [.09, .091, .91, .126]),
    ('q4a-question', 'paper', 7, [.09, .144, .91, .162]),
    ('q5-intro', 'paper', 8, [.09, .091, .91, .109]),
    ('q5a-question', 'paper', 8, [.09, .122, .91, .157]),
    ('q5b-question', 'paper', 8, [.09, .357, .91, .374]),
    ('q7c-instruction', 'paper', 11, [.09, .371, .91, .390]),
    ('q7c-i-question', 'paper', 11, [.135, .400, .85, .456]),
    ('q7c-ii-question', 'paper', 11, [.135, .470, .85, .523]),
    ('q7c-iii-question', 'paper', 11, [.135, .540, .85, .591]),
    ('q7c-iv-question', 'paper', 11, [.135, .608, .85, .660]),
    ('q7c-v-question', 'paper', 11, [.135, .678, .85, .727]),
    ('q8-passage', 'paper', 12, [.09, .091, .91, .181]),
    ('q8a-question', 'paper', 12, [.09, .194, .91, .210]),
    ('q9-passage', 'paper', 13, [.09, .091, .91, .182]),
    ('q9a-question', 'paper', 13, [.09, .192, .91, .206]),
    ('q9b-question', 'paper', 13, [.09, .340, .91, .362]),
    ('q9c-question', 'paper', 13, [.09, .678, .91, .695]),
    ('q9d-question-grid', 'paper', 13, [.09, .773, .91, .883]),
    ('q11a-choice', 'paper', 16, [.09, .189, .91, .206]),
    ('q11a-i-question', 'paper', 16, [.135, .648, .91, .665]),
    ('q11a-ii-question', 'paper', 17, [.135, .654, .91, .671]),
    ('q11a-y-reader', 'paper', 16, [.09, .189, .91, .815]),
    ('q11a-z-reader', 'paper', 17, [.09, .066, .91, .825]),
    ('q11b-question', 'paper', 18, [.09, .066, .91, .326]),
    ('q12-question', 'paper', 21, [.09, .129, .91, .160]),
    ('q13-question-contract-only', 'paper', 21, [.09, .231, .91, .308]),
    ('q14-question', 'paper', 21, [.09, .372, .91, .409]),
    ('q15-question', 'paper', 21, [.09, .493, .91, .529]),
    ('q16-question', 'paper', 21, [.09, .598, .91, .634]),
    ('images-a-b', 'illustrations', 1, [.125, .411, .909, .900]),
    ('image-c', 'illustrations', 2, [.125, .107, .86, .432]),
    ('image-d', 'illustrations', 2, [.12, .514, .869, .901]),
    ('images-e-f', 'illustrations', 3, [.04, .108, .96, .830]),
    ('image-g', 'illustrations', 4, [.13, .109, .845, .885]),
    ('image-y', 'paper', 16, [.12, .233, .88, .634]),
    ('image-z', 'paper', 17, [.115, .115, .885, .555]),
    ('q1a-scheme', 'scheme', 6, [.148, .158, .91, .176]),
    ('q1b-scheme', 'scheme', 6, [.148, .177, .91, .214]),
    ('q2a-scheme', 'scheme', 6, [.12, .290, .91, .309]),
    ('q3a-scheme', 'scheme', 6, [.135, .460, .91, .478]),
    ('q4a-scheme', 'scheme', 7, [.135, .139, .91, .157]),
    ('q5a-scheme', 'scheme', 7, [.135, .432, .91, .481]),
    ('q5b-scheme', 'scheme', 7, [.135, .491, .91, .509]),
    ('q7c-scheme', 'scheme', 8, [.12, .556, .91, .576]),
    ('q8a-scheme', 'scheme', 8, [.135, .631, .91, .648]),
    ('q9a-scheme', 'scheme', 9, [.135, .139, .91, .199]),
    ('q9b-scheme', 'scheme', 9, [.135, .205, .91, .265]),
    ('q9c-scheme', 'scheme', 9, [.135, .272, .91, .288]),
    ('q9d-scheme', 'scheme', 9, [.135, .295, .91, .312]),
    ('q11a-scheme', 'scheme', 10, [.148, .171, .91, .241]),
    ('q11b-development', 'scheme', 10, [.09, .423, .91, .618]),
    ('q11b-quality', 'scheme', 10, [.09, .634, .91, .842]),
    ('essay-development', 'scheme', 11, [.09, .423, .91, .630]),
    ('essay-quality', 'scheme', 11, [.09, .641, .91, .830]),
    ('essay-overall', 'scheme', 12, [.045, .111, .96, .518]),
    ('q13-condition-contract-only', 'scheme', 11, [.09, .253, .91, .390]),
]
records = []
for key, role, number, region in specs:
    src = sources[role]
    path = ROOT / src['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == src['sha256']
    with fitz.open(path) as doc:
        page = doc[number - 1]
        rect = fitz.Rect(region[0] * page.rect.width, region[1] * page.rect.height,
                         region[2] * page.rect.width, region[3] * page.rect.height)
        destination = OUT / (key + '.png')
        page.get_pixmap(dpi=150, clip=rect).save(destination)
    records.append({'key': key, 'role': role, 'pdfPage': number, 'region': region,
                    'sourcePath': src['path'], 'sourceSha256': src['sha256'],
                    'reviewPath': str(destination.relative_to(ROOT)),
                    'imageSha256': hashlib.sha256(destination.read_bytes()).hexdigest(),
                    'visuallyChecked': False})
(OUT / 'regions.json').write_text(json.dumps(records, indent=2) + '\n')
print(f'Rendered {len(records)} proposed regions; none marked visually inspected.')
