"""Verify the proposed 2010 glyph repair with its real source builder; no deck writes."""
import copy,datetime,hashlib,importlib.util,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent
OLD=Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Continuation-20261106')
FROZEN=Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119')
SOURCE=FROZEN/'scripts/markbank/authoring/reviews/russian-resume-20261129/replay-inputs/scripts/markbank/authored/russian-reviewed.json'
sys.path.insert(0,str(OLD/'scripts/markbank/authoring'))
from ru_no_answer import annotate_no_answers

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def strip_dates(card):
    result=copy.deepcopy(card)
    if 'review' in result:result['review'].pop('reviewedAt',None)
    return result

expected={c['id']:c for c in json.loads(SOURCE.read_text()) if c['year']==2010 and c['level']=='higher'}
assert len(expected)==43
original=copy.deepcopy(expected)
fixed=json.loads((P/'russian-prepared-after.json').read_text())
assert original[fixed['id']]==json.loads((P/'russian-prepared-before.json').read_text())
expected[fixed['id']]=fixed
script=P/'ru_review_2010_hl.proposed.py'
spec=importlib.util.spec_from_file_location('ru_review_2010_hl_source_layout_proposal',script)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.ROOT=OLD
cards=annotate_no_answers(module.build())
by_id={c['id']:c for c in cards}
assert set(by_id)==set(expected)
differences=[dict(id=k,fields=[f for f in set(by_id[k])|set(expected[k]) if strip_dates(by_id[k]).get(f)!=strip_dates(expected[k]).get(f)]) for k in expected if strip_dates(by_id[k])!=strip_dates(expected[k])]
assert not differences,differences
changes=[dict(id=k,fields=[f for f in set(by_id[k])|set(original[k]) if strip_dates(by_id[k]).get(f)!=strip_dates(original[k]).get(f)]) for k in original if strip_dates(by_id[k])!=strip_dates(original[k])]
assert changes==[dict(id='ru-2010-hl-gw',fields=['questionText'])],changes
assert by_id['ru-2010-hl-gw']['questionText'].count('➢')==11
assert all('\uf0d8' not in c['questionText'] for c in cards)
assert sum(c['totalMarks'] for c in cards)==300
result=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),mode='Original source builder, read-only; no save_reviewed or runtime deck writes.',sitting='2010-hl',builtCards=43,expectedCards=43,offeredMarks=300,otherCardsUnchanged=42,changes=changes,allExpectedFieldsMatch=True,sourceModuleSha256=sha(script),expectedInputSha256=sha(SOURCE),proposedCardSha256=sha(P/'russian-prepared-after.json'),dependencies=[dict(path=str(Path(m.__file__)),sha256=sha(Path(m.__file__))) for n,m in sorted(sys.modules.items()) if n.startswith('ru_') and getattr(m,'__file__',None) and Path(m.__file__).exists()],applicationChanged=False)
(P/'russian-source-reader-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
(P/'russian-2010-hl-builder-candidate.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='dependencies'},ensure_ascii=False))
