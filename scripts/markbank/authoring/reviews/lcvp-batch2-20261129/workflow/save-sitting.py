from pathlib import Path
import json, shutil, subprocess, sys

root = Path.cwd()
year = int(sys.argv[1])
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip() == 'codex/lcvp-batch2-20261129'
folder = root / f'scripts/markbank/authoring/reviews/lcvp-batch2-20261129/{year}'
check = json.loads((folder / 'latest-check.json').read_text())
head = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
assert check['base'] == head and check['year'] == year
assert check['coveredAsks'] == check['sourceAsks'] and check['sourceAskOpen'] == 0
assert check['allExistingIdsConceptsMarksPreserved'] and check['otherSubjectFilesByteIdentical']
before = json.loads(subprocess.check_output(['git','show',head+':scripts/markbank/authored/lcvp.json']))
after = json.loads((root / 'scripts/markbank/authored/lcvp.json').read_text())
by = {c['id']:c for c in after}
assert all(by[c['id']] == c for c in before)
assert len(after) - len(before) == check['newCards']
old_filings = json.loads(subprocess.check_output(['git','show',head+':scripts/atlas-model/filings/lcvp.json']))['asks']
filings = json.loads((root / 'scripts/atlas-model/filings/lcvp.json').read_text())['asks']
assert all(filings[cid] == value for cid,value in old_filings.items())
folder.joinpath('README.md').write_text(
    f'Link Modules {year}: {check["coveredAsks"]}/{check["sourceAsks"]} independently counted asks, '
    f'{check["newCards"]} new cards and filings. All {check["existingRuntimeCardsByteIdentical"]} earlier runtime cards '
    'are byte-identical, with every existing ID, concept and mark preserved. Original paper and scheme hashes and '
    'recorded complete readings were rechecked. Question text, answer rows and marks match the reviewed source inputs; '
    'the generator may omit an empty optional note, listed in the check result. Source, generation, card lint, both '
    'Atlas data directions, preservation and required application checks pass. Every other subject is unchanged. '
    f'The submitted deck covers {check["sourceAskAudit"]}/905 source asks; '
    f'{check["remainingWholeSubjectSourceAsks"]} remain open. This is not merged or live coverage. '
    'Shared whole-question scoring, the visible canonical same-heading link, recordings and production checks remain separate.\n')
helpers = folder.parent / 'workflow'
source = Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129/lcvp-batch2')
for name in ['prepare-sitting.py','check-sitting.py','save-sitting.py','record-pushed-sitting.py','check-batch.py','refresh-main.py']:
    shutil.copyfile(source / name, helpers / name)
paths = ['components/MarkBank/cards/lcvp/common.ts','components/MarkBank/cards/sizes.json',
    'components/landing/subjectShowcase.json','data/atlasModel/lcvp.json','scripts/atlas-model/filings/lcvp.json',
    'scripts/markbank/authored/lcvp.json','scripts/markbank/coverage-baseline.json',
    'test/fixtures/atlasModelKnownMisses.json','test/fixtures/lcvpOlderReviewed.ts',
    'test/fixtures/hostedAudioMissing.ts',
    'test/markBankCardPreservation.test.ts','test/markBankLcvpOlderReviewed.test.ts',
    f'examiner-reports/lcvp/schemes/{year}-cl.md','scripts/markbank/authoring/reviews/lcvp-batch2-20261129']
subprocess.run(['git','add',*paths],check=True)
subprocess.run(['git','commit','-m',f'Card all {check["sourceAsks"]} source-reviewed Link Modules {year} asks'],check=True)
print(subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
