"""Prepare exactly one approved older sitting; generate/check it before commit.

Run on the release branch through heavy.sh after respecting the four-sitting PR
limit. This does not copy generated decks, other sittings or shared UI code.
"""
from pathlib import Path
import ast
import datetime
import hashlib
import json
import shutil
import subprocess
import sys

root = Path.cwd()
old = root / 'scripts/markbank/authoring/reviews/russian-resume-20261129/replay-inputs'
assert (old / 'manifest.json').is_file(), 'Committed replay inputs are required'
for archived in json.loads((old / 'manifest.json').read_text())['files']:
    assert hashlib.sha256((old / archived['path']).read_bytes()).hexdigest() == archived['sha256'], archived['path']
plans = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
year, short = int(sys.argv[1]), sys.argv[2]
level = {'hl': 'higher', 'ol': 'ordinary'}[short]
assert root.name == 'Nextstepuni-Russian-Release-20261119'
remaining = json.loads((root / 'scripts/markbank/authoring/reviews/russian-resume-20261129/resume.json').read_text())['remainingSittings']
assert any(row['year'] == year and row['level'] == short for row in remaining), 'This sitting is not in the remaining queue'
assert (year, short) in [(2019, 'ol'), (2018, 'ol'), (2018, 'hl'),
    (2017, 'hl'), (2016, 'ol'), (2016, 'hl'), (2015, 'ol'), (2015, 'hl'),
    (2014, 'ol'), (2014, 'hl'), (2013, 'ol'), (2013, 'hl'), (2012, 'ol'),
    (2012, 'hl'), (2011, 'ol'), (2011, 'hl'), (2010, 'ol'), (2010, 'hl')]
import re
assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'codex/russian-batch9-20261129'
assert not subprocess.check_output(['git', 'diff', '--name-only'], text=True).strip()
assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only'], text=True).strip()
# Coordinator operating update19Nov23:22: continue while awake above25%,
# matching continue-release-batch.py; never start another sitting at25%.
power = subprocess.check_output(['pmset', '-g', 'batt'], text=True)
battery = re.search(r'(\d+)%', power)
assert 'AC Power' in power or (battery and int(battery.group(1)) > 25), 'AC power or battery above25% required'
# Alex withdrew the disk-space stop rule on 29 November.
copied = []

def copy(relative):
    source, target = old / relative, root / relative
    assert source.is_file() and not source.is_symlink(), relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    copied.append(relative)

def write(relative, data):
    (root / relative).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

base = 'scripts/markbank/authoring/'
copy(base + f'ru_review_{year}_{short}.py')

# The authored save step already adds these exact fixed notices. Return them
# from build() as well so tests and regeneration inspect the same card object.
# The read-only thirteen-sitting preflight proves the normalizer matches the
# previously reviewed authored cards, without introducing new answer wording.
author_path = root / (base + f'ru_review_{year}_{short}.py')
if (year, short) == (2010, 'hl'):
    fix_dir = plans / 'codex-resume-20261129/batch9'
    delta = json.loads((fix_dir / '2010-glyph-question-correction.json').read_text())
    proposed = fix_dir / 'ru_review_2010_hl.proposed.py'
    assert hashlib.sha256(proposed.read_bytes()).hexdigest() == delta['sourceModuleSha256']
    expected = author_path.read_text().replace(".replace('\\uf0b7', '•')", ".replace('\\uf0b7', '•').replace('\\uf0d8', '➢')")
    assert proposed.read_text() == expected, 'Only the verified source font decode may change'
    shutil.copyfile(proposed, author_path)
    evidence_dir = root / 'scripts/markbank/authoring/reviews/russian-2010-hl-glyph-20261129'
    evidence_dir.mkdir(parents=True, exist_ok=True)
    for filename in ['2010-glyph-question-correction.json', 'russian-source-reader-result.json']:
        shutil.copyfile(fix_dir / filename, evidence_dir / filename)
author_text = author_path.read_text()
author_lines = author_text.splitlines(True)
build_node = next(n for n in ast.parse(author_text).body if isinstance(n, ast.FunctionDef) and n.name == 'build')
last = build_node.body[-1]
assert isinstance(last, ast.Return) and last.value is not None
expression = ast.get_source_segment(author_text, last.value)
if not expression.startswith('annotate_no_answers('):
    indent = ' ' * last.col_offset
    author_lines[last.lineno-1:last.end_lineno] = [
        f'{indent}from ru_no_answer import annotate_no_answers\n',
        f'{indent}return annotate_no_answers({expression})\n']
    author_path.write_text(''.join(author_lines))
copy(base + 'ru_no_answer.py')
copy(base + 'ru_verify_review.py')
source_check = base + f'test_ru_{year}_{short}_sources.py'
if (old / source_check).exists():
    copy(source_check)
tests = list((old / 'test').glob(f'russian{year}{"Higher" if short == "hl" else "Ordinary"}Reviewed.test.*'))
assert len(tests) == 1, tests
copy(str(tests[0].relative_to(old)))

# Copy the selected sitting's existing evidence, including fixed-line notices.
authored = json.loads((old / 'scripts/markbank/authored/russian-reviewed.json').read_text())
selected = [c for c in authored if c['year'] == year and c['level'] == level]
def evidence(value):
    if isinstance(value, dict):
        for item in value.values():
            evidence(item)
    elif isinstance(value, list):
        for item in value:
            evidence(item)
    elif isinstance(value, str) and value.startswith(base + 'reviews/'):
        assert (old / value).is_file(), value
        copy(value)
for card in selected:
    evidence(card)
relative = base + 'russian-no-answer.json'
manifest = json.loads((root / relative).read_text())
original = json.loads((old / relative).read_text())
notices = {cid: entry for cid, entry in original['cards'].items()
    if cid.startswith(f'ru-{year}-{short}-')}
for entry in notices.values():
    copy(entry['evidence'])
manifest['cards'].update(notices)
write(relative, manifest)

if short == 'hl' and year in (2010, 2012):
    copy(base + 'ru_language_part_split.py')
    copy(base + f'reviews/russian-language-splits-20261119/{year}-hl.json')
if (year, short) == (2011, 'hl'):
    copy(base + 'ru_2011_summary_split.py')
    for path in (old / (base + 'reviews/russian-r7-split-20261119')).glob('2011-hl-*.json'):
        copy(str(path.relative_to(old)))
if (year, short) == (2015, 'hl'):
    copy(base + 'reviews/russian-r7-split-20261119/2015-hl-shared-listening-allocation.json')

# Change only this sitting's census branch and identity registry entries.
relative = base + 'ru_review_census.py'
original = (old / relative).read_text()
function = next(n for n in ast.parse(original).body if isinstance(n, ast.FunctionDef) and n.name == 'reviewed_keys')
condition = f"(year, level) == ({year}, '{short}')"
node = next(n for n in function.body if isinstance(n, ast.If) and ast.unparse(n.test) == condition)
block = '\n'.join(original.splitlines()[node.lineno-1:node.end_lineno]) + '\n'
target = root / relative
text = target.read_text()
function = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == 'reviewed_keys')
matches = [n for n in function.body if isinstance(n, ast.If) and ast.unparse(n.test) == condition]
assert len(matches) <= 1
if matches:
    node = matches[0]
    lines = text.splitlines(True)
    text = ''.join(lines[:node.lineno-1]) + block + ''.join(lines[node.end_lineno:])
else:
    text = text.replace('def reviewed_keys(year, level):\n', 'def reviewed_keys(year, level):\n' + block)
target.write_text(text)
relative = base + 'russian-joint-tasks.json'
registry = json.loads((root / relative).read_text())
original = json.loads((old / relative).read_text())
is_selected = lambda row: row['year'] == year and row['level'] == level
registry['tasks'] = [row for row in registry['tasks'] if not is_selected(row)] + [row for row in original['tasks'] if is_selected(row)]
write(relative, registry)
print(json.dumps({'preparedAt': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'sitting': [year, short], 'approvedNoticeEntries': len(notices),
    'filesCopied': sorted(set(copied)), 'notYetValidated': True}, indent=2))
