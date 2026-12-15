"""Prepare (do not apply) the deferred source/census wiring after the June releases."""
import difflib
from pathlib import Path
ROOT=Path('/Users/alexlinehan/nsu-design-work/physics-chemistry')
HERE=Path(__file__).parent
changes={}
def edit(rel,old,new):
    original,current=changes.get(rel,(ROOT.joinpath(rel).read_text(),ROOT.joinpath(rel).read_text()))
    assert current.count(old)==1,(rel,old)
    changes[rel]=(original,current.replace(old,new))
edit('scripts/markbank/authoring/paper.py',
"""            cuts = INLINE_SENTENCE_MARKERS.get((self.subject, self.year, self.level), [])
            if deferred_physics:
""",
"""            cuts = INLINE_SENTENCE_MARKERS.get((self.subject, self.year, self.level), [])
            if (self.subject, self.year, self.level) == ('physics-and-chemistry', 2022, 'hl') and (
                    os.path.basename(path) == '2022-hl-deferred-paper.pdf'
                    or os.path.realpath(path).endswith('/deferredexams/2022/LC023ALP000EV.pdf')):
                # The deferred paper's own Q2/Q3 roman runs, inspected on page 3.
                # June 2022 has different questions and keeps its existing boundaries.
                cuts = ['(i) weight,', '(ii) potential energy.',
                        '(i) refractive index,', '(ii) total internal reflection.']
            if deferred_physics:
""")
edit('scripts/markbank/authoring/pc_scheme.py',
"""            parts, texts, _ = CEN.census_merged(SUBJECT, self.year, self.level)
""",
"""            files = [paper_path(self.year, self.level, True)] if self.deferred else None
            parts, texts, _ = CEN.census_merged(SUBJECT, self.year, self.level, files=files)
""")
edit('scripts/markbank/authoring/paper_census.py',
"""    if subject == 'chemistry':
        papers.extend(census_chemistry_deferred())
""",
"""    if subject == 'chemistry':
        papers.extend(census_chemistry_deferred())
    if subject == 'physics-and-chemistry':
        papers.extend(census_pc_deferred())
""")
edit('scripts/markbank/authoring/paper_census.py',
"""def census_chemistry_deferred():
""",
"""def census_pc_deferred():
    \"\"\"The reviewed 2022 Higher deferred booklet, independently of June.\"\"\"
    subject, year, level = 'physics-and-chemistry', 2022, 'hl'
    path = os.path.join(PP.papers_dir(subject), f'{year}-{level}-deferred-paper.pdf')
    parts, texts, _ = census_merged(subject, year, level, files=[path])
    leaves = leaves_of(parts)
    flags = [f for f in continuity_flags(parts, texts, subject)
             if not short_ask_ok(subject, year, level, f, sitting='deferred')]
    return [{'year': year, 'level': level, 'paper': 'Deferred',
             'leafCount': len(leaves),
             'leaves': [{'key': list(k), 'label': key_label(k, subject),
                         'text': texts.get(k, '')[:160]} for k in leaves],
             'marksSum': None, 'marksQuestions': 0, 'flags': flags}]


def census_chemistry_deferred():
""")
edit('scripts/markbank/deferredIds.mjs',
"  physics: /^phys-\\d{4}-(?:hl|ol)-deferred-/,\n",
"  physics: /^phys-\\d{4}-(?:hl|ol)-deferred-/,\n  'physics-and-chemistry': /^pc-\\d{4}-(?:hl|ol)-deferred-/,\n")
edit('scripts/markbank/authoring/reconcile.py',
"                       'physical-education', 'lcvp'):\n",
"                       'physical-education', 'lcvp', 'physics-and-chemistry'):\n")
edit('scripts/markbank/authoring/reconcile.py',
"                                      'physics': r'^phys-\\d{4}-(?:hl|ol)-deferred-',\n",
"                                      'physics': r'^phys-\\d{4}-(?:hl|ol)-deferred-',\n                                      'physics-and-chemistry': r'^pc-\\d{4}-(?:hl|ol)-deferred-',\n")
patch=[]
for rel,(old,new) in changes.items():
    if rel.endswith('.py'):compile(new,rel,'exec')
    patch.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+rel,tofile='b/'+rel))
(HERE/'deferred-wiring.patch').write_text(''.join(patch))
print('Prepared',len(changes),'file changes; production files untouched. Rebase/regenerate and test before applying.')
