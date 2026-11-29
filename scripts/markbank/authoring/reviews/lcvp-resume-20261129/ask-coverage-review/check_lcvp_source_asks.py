"""Additional LCVP ask audit. Does not replace or change the shared printed-part ledger.

The denominator comes only from the frozen original-paper census. Bindings are
reviewed explicit identities; an unbound card, or the sibling of a missing split
card, cannot supply coverage. Answer and Atlas correctness remain separate checks.
"""
from pathlib import Path
import argparse, collections, hashlib, json, re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

def read(path):
    return json.loads(Path(path).read_text())

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def load_sources(census_dir):
    summary_path = census_dir/'summary.json'
    summary=read(summary_path)
    rows={}
    sittings={}
    errors=[]
    for item in summary['sittings']:
        path=census_dir/item['file']
        if not path.exists() or digest(path)!=item['sha256']:
            errors.append(dict(sitting=item['sitting'],reason='Missing or changed source-reading file'))
            continue
        sitting=read(path)
        assert len(sitting['rows'])==item['asks']==sitting['count']
        sittings[item['sitting']]=[r['sourceAskId'] for r in sitting['rows']]
        for row in sitting['rows']:
            assert row['sourceAskId'] not in rows
            rows[row['sourceAskId']]=row
    return summary,rows,sittings,errors

def question_pages(card):
    materials=[card.get('sourceMaterial',{})]+card.get('additionalSourceMaterials',[])
    return {p for m in materials if m.get('kind') in ['source-question','source-text'] for p in m.get('pages',[])}

def normalize(text):
    return re.sub(r'\s+',' ',text).strip()

def audit(cards,exclusions,census_dir,bindings_path):
    summary,source,sittings,errors=load_sources(census_dir)
    bindings=read(bindings_path)
    assert bindings['sourceCensusSha256']==digest(census_dir/'summary.json')
    by_source={b['sourceAskId']:b for b in bindings['bindings']}
    assert len(by_source)==len(bindings['bindings'])
    assert set(by_source)==set(source), 'Bindings must cover the paper census exactly.'
    bound_cards={b['cardId'] for b in by_source.values()}
    assert len(bound_cards)==len(by_source), 'Every LCVP ask has its own reviewed card identity.'
    grouped=collections.defaultdict(list)
    for c in cards:
        grouped[c['id']].append(c)
    duplicates=sorted(k for k,v in grouped.items() if len(v)>1)
    orphans=sorted(set(grouped)-bound_cards)
    covered=[]
    open_asks=[]
    for source_id,row in source.items():
        b=by_source[source_id]
        assert b['marks']==row['marks'] and b['sourceIdentity']==row['sourceIdentity']
        matches=grouped.get(b['cardId'],[])
        problems=[]
        if len(matches)!=1:
            problems.append('missing card' if not matches else 'duplicate card identity')
        else:
            card=matches[0]
            for field,value in [('subjectId','lcvp'),('level','common'),('year',row['sourceIdentity']['year']),('conceptId',b['conceptId']),('totalMarks',row['marks']),('questionRef',b['questionRef'])]:
                if card.get(field)!=value:
                    problems.append(field+' differs from the reviewed ask')
            if normalize(card.get('questionText',''))!=normalize(b['questionText']):
                problems.append('questionText differs from the reviewed source question')
            deferred=row['sourceIdentity']['sitting']=='deferred'
            if bool(re.match(r'^lcvp-\d{4}-cl-deferred-',card['id']))!=deferred or (' — Deferred sitting' in card.get('questionRef',''))!=deferred:
                problems.append('year/sitting identity is inconsistent')
            if not question_pages(card).intersection(row['paperPhysicalPages']):
                problems.append('original question page is absent')
        if problems:
            open_asks.append(dict(sourceAskId=source_id,cardId=b['cardId'],reasons=problems))
        else:
            covered.append(source_id)
    covered_set=set(covered)
    report=dict(sourceAsks=summary['asks'],observedCards=len(cards),coveredAsks=len(covered),openAsks=len(open_asks),excluded=len(exclusions),orphans=len(orphans),duplicateIdentities=len(duplicates),unreadSourceRecords=len(errors),papers=[dict(sitting=s,asks=len(ids),covered=sum(i in covered_set for i in ids),open=sum(i not in covered_set for i in ids)) for s,ids in sittings.items()],open=open_asks,orphanIds=orphans,duplicateIds=duplicates,exclusions=exclusions,sourceErrors=errors,limits=['Coverage of explicit written-paper asks, not an answer, Atlas, audio, video, deployment or browser check.','The archived absence records for 2024/2025 deferred papers remain separate; zero unread here describes the 19 available written papers.','The shared printed-part ledger is unchanged and must also be run.'])
    report['passed']=all(report[k]==0 for k in ['openAsks','excluded','orphans','duplicateIdentities','unreadSourceRecords']) and report['coveredAsks']==report['sourceAsks']
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cards',required=True,type=Path,help='JSON export of actual generated CARDS, or explicitly labelled draft input.')
    parser.add_argument('--exclusions',required=True,type=Path)
    parser.add_argument('--census',type=Path,default=ROOT/'ledger-source-census')
    parser.add_argument('--bindings',type=Path,default=HERE/'bindings-with-term-order-fix.json')
    parser.add_argument('--out',required=True,type=Path)
    args=parser.parse_args()
    result=audit(read(args.cards),read(args.exclusions),args.census,args.bindings)
    result['inputFiles']={str(p):digest(p) for p in [args.cards,args.exclusions,args.bindings]}
    args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['sourceAsks','observedCards','coveredAsks','openAsks','excluded','orphans','duplicateIdentities','unreadSourceRecords','passed']}))
    raise SystemExit(0 if result['passed'] else 1)
