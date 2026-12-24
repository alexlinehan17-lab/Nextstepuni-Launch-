"""Apply reviewed generated source files, then recheck only the affected sittings."""
import copy
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
sys.path.insert(0,'scripts/markbank/authoring')
from clt_all import Sitting
from clt_scheme import CltScheme

lane=Path(__file__).parent
out=lane/'remaining-reviewed-preview'
free=shutil.disk_usage('/').free/(1024**3)
battery=subprocess.check_output(['pmset','-g','batt'],text=True)
percent=re.search(r'(\d+)%;',battery)
if free<8 or ('AC Power' not in battery and percent and int(percent[1])<30):
    raise SystemExit(f'HELD: resource gate at acquisition; {free:.1f} GiB free; {battery.strip()}')
proof=json.loads((out/'2014-glyph-reextraction-proof.json').read_text())
assert all(p['wholeTextCompared'] and not p['answerWordingChanged'] and p.get('glyphIntroductionViewed') for p in proof)
norm=lambda text:' '.join(text.split())
expected_changed={c['id'] for tag in ['2014-hl','2014-ol']
                  for c in json.loads((out/f'{tag}-cards.json').read_text())
                  if c.get('answerPresentation')=='reference'
                  and len([r for r in c['rows'] if r['id']!='other-valid-points'])>1}
assert len(expected_changed)==15
changed=[]
for p in proof:
    source=Path(p['source']).with_suffix('.md')
    tag=source.stem
    candidate=out/f'{tag}-glyph-reextracted.md'
    assert hashlib.sha256(source.read_bytes()).hexdigest()==p['beforeSha256']
    assert hashlib.sha256(candidate.read_bytes()).hexdigest()==p['candidateSha256']
    before=json.loads((out/f'{tag}-cards.json').read_text())
    original=source.read_bytes()
    source.write_bytes(candidate.read_bytes())
    try:
        year,level=tag.split('-')
        s=Sitting(int(year),level)
        s.ledger=json.loads((out/f'{tag}-ledger.json').read_text())
        s.S=CltScheme(int(year),level,relabel=s.ledger.get('relabel'),opens=s.ledger.get('opens'))
        wanted={c['id'] for c in before}
        after=[c for c in s.cards() if c['id'] in wanted]
        assert not s.flags and not s.S.problems, (tag,s.flags,s.S.problems)
        assert len(after)==len(before)
        after_by_id={c['id']:c for c in after}
        for old in before:
            new=after_by_id[old['id']]
            if old==new: continue
            old_meta=copy.deepcopy(old);new_meta=copy.deepcopy(new)
            old_rows=old_meta.pop('rows');new_rows=new_meta.pop('rows')
            assert old_meta==new_meta,old['id']
            assert norm(' '.join(r['verbatim'] for r in old_rows))==norm(' '.join(r['verbatim'] for r in new_rows)),old['id']
            assert all(r['marks'] is None and r['kind']=='point' for r in old_rows+new_rows)
            assert [r['contextNote'] for r in old_rows if r.get('contextNote')]==[r['contextNote'] for r in new_rows if r.get('contextNote')]
            assert old['id'] in expected_changed,old['id']
            assert len([r for r in new_rows if r['id']!='other-valid-points'])==1,old['id']
            changed.append(old['id'])
        (out/f'{tag}-cards-before-glyph-repair.json').write_text(json.dumps(before,ensure_ascii=False,indent=2)+'\n')
        (out/f'{tag}-cards.json').write_text(json.dumps(after,ensure_ascii=False,indent=2)+'\n')
        p['applied']=True
        p['recheckedCards']=len(after)
        print(tag,len(after),'cards checked; no source flags',flush=True)
    except BaseException:
        source.write_bytes(original)
        raise
assert set(changed)==expected_changed,(changed,sorted(expected_changed))
(out/'2014-glyph-reextraction-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
(out/'2014-whole-passage-proof.json').write_text(json.dumps({'checked':185,'wholePassagesRestored':changed,
    'unchangedQuestionSourceAndScoring':True,'authoredWritten':False,'releaseReady':False},indent=2)+'\n')
print('PASS: fifteen original passages now trace whole; all questions, guidance words and awards unchanged.',flush=True)
