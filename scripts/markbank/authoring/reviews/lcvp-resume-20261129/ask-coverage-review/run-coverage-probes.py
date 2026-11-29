from pathlib import Path
import copy,datetime,json,subprocess
from check_lcvp_source_asks import audit,read

P=Path(__file__).resolve().parent
ROOT=P.parent
APP='/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119'
subprocess.run(['node',str(P/'capture-generated-cards.cjs'),APP],check=True)
def dump(name,value):
    (P/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
bindings=P/'bindings-with-term-order-fix.json'
census=ROOT/'ledger-source-census'
def check(cards, exclusions=None):
    return audit(cards,[] if exclusions is None else exclusions,census,bindings)
def brief(result):
    return {k:result[k] for k in ['sourceAsks','observedCards','coveredAsks','openAsks','excluded','orphans','duplicateIdentities','unreadSourceRecords','passed']}

cards=read(P/'candidate-905-with-term-order-fix.json')
positive=check(cards)
dump('prepared-positive-result.json',positive)
assert positive['passed'],positive['open'][:5]
print('Prepared draft:',brief(positive))
observed={}
for label in ['observed-main','submitted-386']:
    result=check(read(P/(label+'-runtime-coverage-fields.json')),read(P/(label+'-exclusions.json')))
    dump(label+'-result.json',result)
    assert not result['passed']
    observed[label]=brief(result)
    print(label,brief(result))

probes=[]
multi=[b for b in read(bindings)['bindings'] if 'choiceEvidence' in b]
assert len(multi)==183
for b in multi:
    result=check([c for c in cards if c['id']!=b['cardId']])
    assert not result['passed'] and result['openAsks']==1 and result['open'][0]['sourceAskId']==b['sourceAskId']
    probes.append(dict(case='Delete one real multi-ask card',cardId=b['cardId'],sourceAskId=b['sourceAskId'],open=1,passed=False))

target='lcvp-2023-cl-deferred-a1'
for field,value in [('questionRef','2023 CL Section A Q1'),('year',2022),('totalMarks',99),('conceptId','wrong-concept')]:
    changed=copy.deepcopy(cards)
    next(c for c in changed if c['id']==target)[field]=value
    result=check(changed)
    assert not result['passed'] and result['openAsks']==1 and result['open'][0]['cardId']==target
    probes.append(dict(case='Mutate real deferred identity '+field,cardId=target,result=brief(result),open=result['open']))

duplicate=cards+[copy.deepcopy(cards[0])]
result=check(duplicate);assert not result['passed'] and result['duplicateIdentities']==1 and result['openAsks']==1
probes.append(dict(case='Duplicate a bound card',result=brief(result)))
orphan=copy.deepcopy(cards[0]);orphan['id']='lcvp-2020-cl-unbound-audit-probe'
result=check(cards+[orphan]);assert not result['passed'] and result['orphans']==1
probes.append(dict(case='Add an unbound card',result=brief(result)))
result=check(cards,[dict(reason='synthetic negative-check exclusion')]);assert not result['passed'] and result['excluded']==1
probes.append(dict(case='Add one exclusion',result=brief(result)))
dump('negative-probes.json',dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),deletedRealMultiAskCards=len(multi),additionalNegativeChecks=7,allCaught=True,probes=probes))
dump('summary.json',dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),prepared=brief(positive),actualGeneratedSnapshots=observed,deletedRealMultiAskCards=len(multi),additionalNegativeChecks=7,allNegativesCaught=True,sharedCodeChanged=False,applicationChanged=False,notAWholeSubjectCompletion=True))
print('Caught all 183 real split-card deletions and seven other negative checks.')
