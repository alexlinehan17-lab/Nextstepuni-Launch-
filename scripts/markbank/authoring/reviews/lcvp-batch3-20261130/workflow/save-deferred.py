"""Commit one checked source sitting. Push and remote verification stay explicit."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys
root=Path.cwd();year=int(sys.argv[1]);assert year in [2022,2023]
git=lambda *a:subprocess.check_output(['git',*a],text=True).strip()
assert git('branch','--show-current')=='codex/lcvp-batch3-20261130'
folder=root/f'scripts/markbank/authoring/reviews/lcvp-batch3-20261130/{year}-deferred'
check=json.loads((folder/'latest-check.json').read_text());head=git('rev-parse','HEAD')
assert check['base']==head and check['year']==year
assert check['coveredAsks']==check['sourceAsks']=={2022:48,2023:52}[year] and check['sourceAskOpen']==0
assert check['allExistingIdsConceptsMarksPreserved'] and check['otherSubjectFilesByteIdentical']
assert check['all18DeferredAtlasQuestionsHaveExactlyTheirFiledCards']
before=json.loads(git('show',head+':scripts/markbank/authored/lcvp.json'))
after=json.loads((root/'scripts/markbank/authored/lcvp.json').read_text());by={c['id']:c for c in after}
assert all(by[c['id']]==c for c in before) and len(after)-len(before)==check['newCards']
before_filing=json.loads(git('show',head+':scripts/atlas-model/filings/lcvp.json'))['asks']
after_filing=json.loads((root/'scripts/atlas-model/filings/lcvp.json').read_text())['asks']
assert all(after_filing[cid]==v for cid,v in before_filing.items())
media=json.loads((folder/'media-status.json').read_text())
(folder/'README.md').write_text(f'''Link Modules {year} deferred: {check['coveredAsks']}/{check['sourceAsks']} independently counted asks have source-bound cards and settled filings. All {check['existingRuntimeCardsByteIdentical']} earlier runtime cards are byte-identical. Original paper/scheme hashes and complete recorded readings were rechecked. All 18 deferred Atlas questions have exactly their source asks, under the filed headings; the June booklet is separate. Source, generation, preservation, card lint, reconciliation and required application checks pass. Every other subject is preserved.

This branch covers {check['sourceAskAudit']}/905 source asks, with {check['remainingWholeSubjectSourceAsks']} open. It starts from main independently of #455; these figures must not be added to that PR's overlapping coverage. This is not merged or live coverage. Shared scoring and visible navigation still require their separate repairs/verification.

Media: {media['status']} No recording was downloaded, no playback success claimed, and no unpublished-recording claim made. This sitting is not media-complete. Original wrapper failures, if any, remain beside the final checks.
''')
helpers=folder.parent/'workflow';helpers.mkdir(exist_ok=True)
source=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104/codex-resume-20261129/lcvp-batch3')
for p in source.glob('*.py'):shutil.copyfile(p,helpers/p.name)
paths=['components/MarkBank/cards/lcvp/common.ts','components/MarkBank/cards/sizes.json','components/landing/subjectShowcase.json',
    'data/atlasModel/lcvp.json','scripts/atlas-model/filings/lcvp.json','scripts/markbank/authored/lcvp.json','scripts/markbank/coverage-baseline.json',
    'data/paperTrail/paperTopicTags.json','data/paperTrail/paperTopicTags-runtime.json','data/paperTrail/topicTags.ts','data/paperTrail/topicLabels.json',
    'scripts/paper-trail/topic-tags/tags/link-modules-deferred.json',
    'test/fixtures/atlasModelKnownMisses.json','test/fixtures/lcvpDeferredReviewed.ts','test/fixtures/hostedAudioMissing.ts',
    'test/markBankCardPreservation.test.ts','test/markBankLcvpDeferredReviewed.test.ts',f'test/markBankLcvp{year}.test.ts',
    f'examiner-reports/lcvp/schemes/{year}-cl-deferred.md',f'scripts/markbank/authoring/lcvp/{year}-cl-deferred-review.json',
    'scripts/markbank/authoring/reviews/lcvp-batch3-20261130']
changed=set(git('diff','--name-only').splitlines())
unexpected={name for name in changed if not any(name==allowed or name.startswith(allowed+'/') for allowed in paths)}
assert not unexpected,unexpected
subprocess.run(['git','add',*paths],check=True)
# Preserve the exact imported transcripts; their recorded hashes include their whitespace.
for name,info in json.loads((folder/'prepared.json').read_text())['sourceInputs'].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==info['sha256']
subprocess.run(['git','diff','--cached','--check','--','.',':(exclude)**/*.log.txt',':(exclude)examiner-reports/lcvp/schemes/*-cl-deferred.md'],check=True)
subprocess.run(['git','commit','-m',f'Card all {check["sourceAsks"]} source-reviewed Link Modules {year} deferred asks'],check=True)
print(git('rev-parse','HEAD'))
