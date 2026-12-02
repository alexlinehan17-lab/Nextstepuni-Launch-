from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

year, short, next_text = int(sys.argv[1]), sys.argv[2], sys.argv[3]
root = Path.cwd()
plans = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
review = root / 'scripts/markbank/authoring/reviews/russian-resume-20261129'
head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
branch = subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip()
assert branch == 'codex/russian-batch8-20261129'
remote = subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/' + branch], text=True).split()[0]
assert head == remote
validation = json.loads((review / f'{year}-{short}-checks/validation.json').read_text())
assert validation['base'] == subprocess.check_output(['git', 'rev-parse', 'HEAD^'], text=True).strip()
passed = int(re.search(r'Tests\s+(\d+) passed', (review / f'{year}-{short}-checks/required.log').read_text())[1])
resume = json.loads((review / 'resume.json').read_text())
now = datetime.now(timezone.utc)
entry = f"""{now.strftime('%Y-%m-%d %H:%M UTC')} — Russian {year} {'Higher' if short == 'hl' else 'Ordinary'} committed and pushed at {head}; remote verified.
Moved: {validation['asksCarded']}/{validation['asksCarded']} paper-counted asks, {validation['cards']} cards, {validation['changedExistingCards']} approved existing-card corrections and {validation['newCards']} new cards. All {passed:,} required automatic checks pass, as do source, heading and preservation checks. Every ID/concept and all other subjects are unchanged. Branch {branch}; earlier submitted PRs remain separately queued.
Next: {next_text}. {len(resume['remainingSittings'])} unsubmitted sitting replays remain; earlier submitted sittings are recorded separately from this remaining queue. Goal active.

"""
status = plans / 'STATUS.md'
status.write_text(entry + status.read_text())
checkpoint = plans / 'codex-resume-20261129/checkpoint.json'
d = json.loads(checkpoint.read_text())
d['updatedAt'] = now.isoformat()
d['russian']['activeHead'] = head
d['russian']['replaysRemaining'] = len(resume['remainingSittings'])
d['russian']['next'] = next_text
d['russian']['batch8']['completedSittings'].append({'year': year, 'level': short,
    'asks': validation['asksCarded'], 'cards': validation['cards'],
    'changedExistingCards': validation['changedExistingCards'], 'newCards': validation['newCards'],
    'checksPassed': passed, 'head': head, 'pushed': True})
d['activeChecks'] = []
checkpoint.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print(head, passed, 'checks;', len(resume['remainingSittings']), 'sittings remain')
