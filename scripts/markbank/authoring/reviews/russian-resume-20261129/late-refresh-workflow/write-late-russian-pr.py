"""Write a concrete PR body after a checked, committed, remotely verified refresh."""
from pathlib import Path
import json, re, subprocess, sys

root=Path.cwd(); batch=int(sys.argv[1]); assert batch in (8,9)
git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
branch=f'codex/russian-batch{batch}-20261129'
assert git('branch','--show-current')==branch
assert not git('diff','--name-only') and not git('diff','--cached','--name-only')
head=git('rev-parse','HEAD')
assert git('ls-remote','origin','refs/heads/'+branch).split()[0]==head
review=root/f'scripts/markbank/authoring/reviews/russian-late-refresh-batch{batch}-20261129'
verified=json.loads((review/'verified.json').read_text())
assert all(x['exitCode']==0 for x in verified['results'])
passed=int(re.search(r'Tests\s+(\d+) passed',(review/'subject-checks.log').read_text())[1])
main=verified['main']; number=443+batch
if batch==8:
    intro='Adds the five missing Russian cards and applies fifteen previously approved corrections across four source-reviewed sittings. Every existing ID and concept is retained. The two live mark changes are the exact allocations in Alex’s approved 19 November proposal.'
    table='| 2012 Higher | 42 | 2 | 6 |\n| 2011 Ordinary | 42 | 0 | 4 |\n| 2011 Higher | 39 | 3 | 2 |\n| 2010 Ordinary | 42 | 0 | 3 |'
    detail='The 2011 Higher summary now has one card per independently marked section, preserving the original ID on section 1. Each card retains its own passage, full source guidance, discretionary marks and incomplete-response cap. The paper prints 40, the scheme’s section heading prints 45, and its four individual maxima total 48; the source discrepancy stays explicit. All thirteen source/anchor checks and all four summary-screen cases passed before this complete refresh.'
    gaps='The regenerated model has zero card-to-Atlas gaps and zero Atlas-to-card gaps on this branch.'
    caveat='Two old source-note assertions were updated to check the approved six-mark whole-response guidance and its original restrictions. The original assertions and failures are preserved. The shared confidence-only scoring fault is still open: unchanged screen checks currently reproduce zero available marks on a card whose approved total is six. `required-r3-probe.mjs` and its failing result make the unmet requirement explicit. No shared application code or card content was changed during this refresh. This PR does not claim the prohibited hold is fixed.'
else:
    intro='Completes the source review of Russian 2010 Higher: 43 independently counted asks, five new cards and four previously approved corrections. Every existing ID and concept is retained. The existing grammar ID remains on the first of its six separately marked asks, and the new cards carry the remaining asks.'
    table='| 2010 Higher | 43 | 5 | 4 |'
    detail='The question-font repair is bound to the original paper and the approved source target. Question, answer, mark, source-page and heading checks pass for all 43 asks. Each earlier runtime card outside the approved correction list remains unchanged.'
    gaps='The regenerated model has zero card-to-Atlas gaps and three Atlas-to-card gaps: the 2011 Higher summary sections supplied by #451.'
    caveat='The existing shared confidence-only scoring fault and the student-visible canonical same-heading route remain separately tracked. Data links and green source checks do not establish repaired scoring or production navigation.'
audit='https://github.com/alexlinehan17-lab/Nextstepuni-Launch-/blob/0146dee2a62fe38e044b53ad0f58370a3e340d34/scripts/markbank/authoring/reviews/russian-resume-20261129/full-source-task-check/README.md'
body=f'''{intro}

| Sitting | Paper-counted asks | New cards | Existing cards corrected |
|---|---:|---:|---:|
{table}

{detail}

Released main `{main}` was merged into this subject branch once and generated files were rebuilt with their generators. All {verified['testFiles']} check files / {passed:,} checks, both type checks, card lint and the production build pass; dist was removed. The runtime matches the exact union of incoming main and the submitted subject changes. Every other subject's card files and generated entries are preserved. {gaps}

{caveat}

The [full source-task audit]({audit}) checks all 1,496 asks across 33 available sittings against the read-only combination of the submitted Russian branches, with zero open task forms, orphans or duplicate IDs. It verifies 99 source-file hashes and recorded page ranges. That combined result is not merged or live coverage and does not establish answers, scoring, navigation or recordings.

Refresh evidence: `scripts/markbank/authoring/reviews/russian-late-refresh-batch{batch}-20261129/`. Original sitting evidence and earlier failures remain in `russian-resume-20261129/`. The coordinator merges to main; Codex has not merged to main or deployed. Refreshed head: `{head}`.
'''
out=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129')/f'pr-russian-batch{batch}-late-body.md'
out.write_text(body)
print(json.dumps({'pullRequest':number,'head':head,'bodyFile':str(out),'checksPassed':passed}))
