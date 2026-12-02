import { execFileSync } from 'node:child_process';
import { describe, expect, it } from 'vitest';

describe('LCVP reviewed release boundaries', () => {
  it('preserves all 905 identities, marks and unreviewed fields', () => {
    expect(execFileSync('python3', ['scripts/markbank/authoring/lcvp_release_boundaries.py'], { encoding: 'utf8' }))
      .toContain('905 IDs and marks retained');
  });

  it('rejects unknown wording, lost context, altered marks and a dropped card', () => {
    const result = execFileSync('python3', ['-c', `
import copy, json, sys
sys.path.insert(0, 'scripts/markbank/authoring')
from lcvp_release_boundaries import review, AUTHORED, PROOF
cards=json.loads(AUTHORED.read_text()); proof=json.loads(PROOF.read_text())
changed=next(i for i,c in enumerate(cards) if c['id'] in proof['changes'])
unchanged=next(i for i,c in enumerate(cards) if c['id'] in proof['unchangedHashes'])
mutations=[]
for index,field,value in [(changed,'questionText','Unreviewed wording'),(changed,'totalMarks',999),(changed,'sourceMaterial',{}),(unchanged,'stem','Lost original context')]:
    mutated=copy.deepcopy(cards);mutated[index][field]=value;mutations.append(mutated)
mutations.append(cards[:-1])
note_card=next(i for i,c in enumerate(cards) if c['id']=='lcvp-2016-cl-c4d')
mutated=copy.deepcopy(cards);mutated[note_card]['rows'][0]['contextNote']='Award 999 marks';mutations.append(mutated)
mutated=copy.deepcopy(cards);mutated[note_card]['rows'][0]['group']['options'][0]='Invented answer';mutations.append(mutated)
for mutated in mutations:
    try:review(mutated,proof,apply=True)
    except ValueError:continue
    raise AssertionError('Unreviewed mutation was accepted')
print('seven unreviewed mutations rejected')
`], { encoding: 'utf8' });
    expect(result).toContain('seven unreviewed mutations rejected');
  });
});
