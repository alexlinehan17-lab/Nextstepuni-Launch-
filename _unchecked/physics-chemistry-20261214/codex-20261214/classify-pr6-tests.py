"""Reject every failure except the individually reviewed sparse-checkout assets."""
import json, hashlib
from pathlib import Path
O=Path(__file__).parent
p=O/'pr6-final-tests.json';d=json.loads(p.read_text())
failed=[];passed=0
for suite in d['testResults']:
    for a in suite['assertionResults']:
        if a['status']=='passed':passed+=1
        elif a['status']=='failed':
            name=a['fullName'];msg='\n'.join(a.get('failureMessages',[]))
            filename=Path(suite['name']).name
            assert 'physics-and-chemistry' not in msg and 'pc-2013' not in msg,(name,msg)
            allowed=(filename=='markBankDeck.test.ts' and a['title'] in {
                'every figure file exists','every recorded hash matches the file actually on disk'})
            allowed|=(filename=='markBankPicturesOnCard.test.ts'
                and 'cuts are well formed and belong to real cards' in name
                and 'physics-and-chemistry:' not in name
                and '/exam-figures/markbank-sheets/' in msg and '.webp' in msg)
            assert allowed,(filename,name,msg)
            failed.append({'file':filename,'test':name})
assert len(failed)==37 and passed>=360,(passed,len(failed))
(O/'pr6-final-local-test-review.json').write_text(json.dumps({
    'passed':passed,'reviewedSparseFailures':failed,'unexpectedFailures':0,
    'reportSha256':hashlib.sha256(p.read_bytes()).hexdigest(),
    'fullLatestHeadCIRequired':True},indent=2)+'\n')
print(f'{passed} passed; 37 reviewed missing other-subject assets; no subject or structural failure.')
