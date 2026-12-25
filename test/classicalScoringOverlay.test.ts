import {execFileSync} from 'node:child_process';
import {expect, it} from 'vitest';

it('applies scoring without changing source metadata and refuses changed source or metadata patches', () => {
  const result = execFileSync('python3', ['-c', String.raw`
import copy, json, sys
sys.path.insert(0, 'scripts/markbank/authoring')
from clt_contracts import apply_scoring_patch, fingerprint, SCORING_FIELDS
candidate = json.load(open('scripts/markbank/authoring/clt_lane/batch1-named-criteria-draft.json'))[0]
base = next(c for c in json.load(open('scripts/markbank/authored/classical-studies.json')) if c['id'] == candidate['id'])
before = copy.deepcopy(base)
contract = {'readerSha256':fingerprint(base), 'scoring':{k:v for k,v in candidate.items() if k in SCORING_FIELDS}}
result = apply_scoring_patch(base, contract)
assert base == before
assert {k:v for k,v in result.items() if k not in SCORING_FIELDS} == {k:v for k,v in base.items() if k not in SCORING_FIELDS}
assert result['rubric'] == candidate['rubric'] and 'rows' not in result and 'tariffModel' not in result
result['rubric']['criteria'][0]['maxMarks'] = 999
assert contract['scoring']['rubric']['criteria'][0]['maxMarks'] != 999
for changed in ['questionText', 'totalMarks', 'conceptId']:
    altered = copy.deepcopy(base)
    altered[changed] = 'unreviewed change'
    try:
        apply_scoring_patch(altered, contract)
        raise AssertionError('changed source accepted')
    except ValueError as error:
        assert 'reader output changed' in str(error)
for key in ['questionText', 'sourceMaterial', 'notes']:
    altered = copy.deepcopy(contract)
    altered['scoring'][key] = 'unreviewed change'
    try:
        apply_scoring_patch(base, altered)
        raise AssertionError('metadata patch accepted')
    except ValueError as error:
        assert 'scoring fields only' in str(error)
print('reviewed scoring overlay guards passed')
`], {encoding: 'utf8'});
  expect(result.trim()).toBe('reviewed scoring overlay guards passed');
});
