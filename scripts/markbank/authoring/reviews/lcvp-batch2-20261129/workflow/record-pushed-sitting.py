from pathlib import Path
import datetime, json, subprocess, sys

root = Path('/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119')
plans = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
year = int(sys.argv[1])
branch = 'codex/lcvp-batch2-20261129'
git = lambda *args: subprocess.check_output(['git', *args], cwd=root, text=True).strip()
assert git('branch', '--show-current') == branch
head = git('rev-parse', 'HEAD')
assert git('ls-remote', 'origin', 'refs/heads/' + branch).split()[0] == head
assert not git('diff', '--name-only') and not git('diff', '--cached', '--name-only')
review = root / f'scripts/markbank/authoring/reviews/lcvp-batch2-20261129/{year}/latest-check.json'
check = json.loads(review.read_text())
assert check['year'] == year and check['sourceAskOpen'] == 0
now = datetime.datetime.now(datetime.timezone.utc)
path = plans / 'codex-resume-20261129/checkpoint.json'
state = json.loads(path.read_text())
batch = state['lcvp'].setdefault('batch2', {'branch':branch, 'base':'08ebc24130e4022c966279c7fcb692a802ec4e1a', 'sittings':[]})
assert not any(s['year'] == year for s in batch['sittings'])
batch['sittings'].append({'year':year, 'asks':check['sourceAsks'], 'head':head, 'remoteVerified':True})
batch.update(head=head, newCards=sum(s['asks'] for s in batch['sittings']),
    submittedCoveredAsks=check['sourceAskAudit'], sourceAsks=905, remainingSourceAsks=check['remainingWholeSubjectSourceAsks'])
state['lcvp']['activeHead'] = head
state['lcvp']['next'] = f'{year+1} main sitting' if year < 2013 else 'Open four-sitting PR and run full batch checks, then deferred 2022 and 2023'
state.update(updatedAt=now.isoformat(),
    activeChecks=[item for item in state.get('activeChecks',[]) if item.get('subject') != 'lcvp'],
    previousGoalTurnClassification='progress')
path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n')
next_step = f'Apply {year+1} ({ {2011:45,2012:47,2013:41}[year+1]} asks)' if year < 2013 else 'Open the four-sitting PR and complete batch checks'
entry = (f'{now:%Y-%m-%d %H:%M} UTC — Codex: Link Modules {year} committed and pushed at {head}; remote verified.\n'
    f'Moved: {check["sourceAsks"]}/{check["sourceAsks"]} paper-counted asks, {check["newCards"]} new cards and filings; all {check["existingRuntimeCardsByteIdentical"]} earlier runtime cards are byte-identical. Source, generation, preservation, Atlas data links, card lint and required checks pass. The submitted source-ask coverage is {check["sourceAskAudit"]}/905; {check["remainingWholeSubjectSourceAsks"]} asks remain. Not merged or live coverage.\n'
    f'Next: {next_step}; one sitting per commit, PR after 2013. LATE MERGES LANDED is posted; refresh the remaining branches once and regenerate. Shared scoring, visible same-heading links and recordings remain separate. Goal active.\n\n')
path = plans / 'STATUS.md'; path.write_text(entry + path.read_text())
path = plans / 'SCOREBOARD.md'; text = path.read_text(); marker = 'Link Modules batch two: '
line = (f'{marker}{len(batch["sittings"])} of the four older sittings are pushed on {branch}, adding {batch["newCards"]} cards with their headings. '
    f'The submitted deck covers {check["sourceAskAudit"]}/905 source asks, with {check["remainingWholeSubjectSourceAsks"]} still open. '
    'Every earlier runtime card remains unchanged; per-sitting source, preservation and Atlas data checks pass. This branch is not merged or live.\n\n')
if marker in text:
    start = text.index(marker); end = text.index('\n\n', start)+2; text = text[:start]+line+text[end:]
else:
    at = text.index("Alex's approved live-mark corrections"); text = text[:at]+line+text[at:]
path.write_text(text)
print(json.dumps({'year':year,'head':head,'newCardsInBatch':batch['newCards'],'submittedSourceAsks':check['sourceAskAudit'],'next':next_step}))
