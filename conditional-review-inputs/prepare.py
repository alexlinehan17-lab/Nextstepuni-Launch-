import subprocess,re,json,hashlib,shutil
from pathlib import Path
source=Path('/Users/alexlinehan/Nextstepuni-MarkBank-Numeric-Assessment-20261203')
qa=Path.cwd();base='55cd9fb95fa6fb01781bf38c746915d27e8714dd'; records=[]
for f in ['components/MarkBank/SessionScreen.tsx','types/markBank.ts']:
 text=(qa/f).read_text();before=text
 diff=subprocess.check_output(['git','diff','--unified=3',base,'--',f],cwd=source,text=True)
 for hunk in re.split(r'^@@ .*? @@.*\n',diff,flags=re.M)[1:]:
  lines=hunk.splitlines(True);old=''.join(l[1:] for l in lines if l.startswith((' ','-')));new=''.join(l[1:] for l in lines if l.startswith((' ','+')))
  if old in text and text.count(old)==1: text=text.replace(old,new);records.append({'file':f,'mode':'exact source hunk','old':old,'new':new});continue
  if "import KobraScope," in old:
   anchor="import { isPublishedAllocationRow, publishedAllocationLabel } from '../../utils/markBankPublishedAllocations.mjs';"
   helper="import { changeConditionalRequirement, conditionalPermittedMarks, conditionalRequirementId, conditionalRequirementsMet } from '../../utils/markBankConditionalMarks.mjs';"
   assert text.count(anchor)==1;text=text.replace(anchor,anchor+'\n'+helper);records.append({'file':f,'mode':'exact source helper import','old':anchor,'new':anchor+'\n'+helper})
   old="import KobraScope from '../approved-ui-runtime';";new="import KobraScope, { Checkbox } from '../approved-ui-runtime';"
  elif 'type="button" onClick={claimAll}' in old:
   old='type="button" className="mb-select-all" onClick={claimAll}'
   new=old+' disabled={!conditionalRequirementsMet(assessmentCard, claims)}'
  elif 'conditionalMarks &&' in new:
   old='                  ) : isPointCard(assessmentCard) ? (\n                    <>\n'
   added=''.join(l[1:] for l in lines if l.startswith('+'))
   new=old+added
  else: raise Exception('Unmatched approved hunk '+f+'\n'+old)
  assert text.count(old)==1,(f,old,text.count(old));text=text.replace(old,new);records.append({'file':f,'mode':'approved frame retained','old':old,'new':new})
 (qa/f).write_text(text)
for f in ['utils/markBankConditionalMarks.mjs','test/conditionalAssessment.test.tsx','test/fixtures/classicalConditionalAssessment2023.json']:
 (qa/f).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/f,qa/f)
Path('conditional-review-inputs/replay.json').write_text(json.dumps({'qaBaseline':'61112f0197da9e75e0c52bb97b62501f8e733b96','sourceBase':base,'hunks':records},indent=2)+'\n')
print('Applied',len(records),'bounded hunks; no frame/CSS files copied')
