"""Read-only projection of the proposed Russian links, including approved splits.

This does not register or alter the app model, update known misses, or stand in
for browser verification of the coordinator's eventual shared implementation.
"""
from pathlib import Path
import datetime, hashlib, json, re

root=Path.cwd()
here=Path(__file__).resolve().parent
read=lambda p: json.loads(Path(p).read_text())
key=lambda y,l,f,n: f'{y}|{l}|{f}|{n}'
cards={c['id']:c for c in read(root/'components/MarkBank/cards/russian/reviewed.json')}
tags=read(root/'scripts/paper-trail/topic-tags/tags/russian.json')
questions={key(t['year'],t['level'],t['fileid'],q['n']):q for t in tags
    if t['lang']=='ev' and 2010<=t['year']<=2026 for q in t['q']}
filings=read(root/'scripts/atlas-model/filings/russian.json')['asks']
known=read(root/'test/fixtures/atlasModelKnownMisses.json')
corrections={r['cardId']:r for r in read(here/'canonical-address-corrections.candidate.json')['rows']}
aliases=read(here/'legacy-row-links.candidate.json')['rows']
splits=read(here.parent/'split-filing-decisions.json')['asks']
future={**cards, **{c['id']:c for c in read(here.parent/'replay-inputs/approved-runtime-targets.json')}}

# Mirror only the Russian address rule for the baseline comparison. The exact
# expected misses tie this standalone projection to the committed baseline.
def address(card, correction=None):
    n=re.sub(r'^ru-\d{4}-(?:hl|ol)-(?:deferred-)?','',card['id'])
    fileid=card['paperFileid']
    if not fileid.endswith('.pdf'): fileid+='.pdf'
    if correction:
        fileid,n=correction['fileid'],correction['n']
    address=key(card['year'],card['level'],fileid,n)
    if address not in questions and re.fullmatch(r'l[1-4]',n):
        alternative=key(card['year'],card['level'],fileid,n[1:])
        if alternative in questions: address=alternative
    return address

def measure(deck, use_proposal=False):
    records={}; by_question={}; missing=[]
    for cid,card in deck.items():
        place=address(card,corrections.get(cid) if use_proposal else None)
        headings=filings[cid][0] if cid in filings else splits[cid]['headings']
        assert headings and card['subjectId']=='russian'
        record={'id':cid,'canonical':place,'headings':headings}
        records[cid]=record
        if place not in questions: missing.append(cid)
        else: by_question.setdefault(place,[]).append(record)
    if use_proposal:
        for row in aliases:
            alias_key=key(row['year'],row['level'],row['fileid'],row['n'])
            assert alias_key in questions and alias_key not in by_question, alias_key
            resolved=[]
            for cid in row['cardIds']:
                card=deck[cid];record=records[cid]
                assert (card['year'],card['level'],card['paperFileid'].removesuffix('.pdf')+'.pdf')==(row['year'],row['level'],row['fileid']), (cid,alias_key)
                assert record['canonical'] in by_question, cid
                resolved.append(record) # reuse the canonical record, including headings
            assert len(resolved)==len({r['id'] for r in resolved})
            by_question[alias_key]=resolved
    return records,by_question,sorted(missing),sorted(set(questions)-set(by_question))

_,_,baseline_cards,baseline_questions=measure(cards)
assert baseline_cards==sorted(known['cards']['russian']), baseline_cards
assert baseline_questions==sorted(known['questions']['russian']), baseline_questions
added=[]
for cid,decision in splits.items():
    card=future[cid]
    assert decision['questionSha256']==hashlib.sha256(card['questionText'].encode()).hexdigest()
    place=address(card,corrections.get(cid))
    if place not in questions:
        assert decision['newCard']
        questions[place]={'n':place.rsplit('|',1)[1],'preparedBy':'approved sitting anchor generator'}
        added.append(place)
records,by_question,missing_cards,missing_questions=measure(future,True)
assert not missing_cards and not missing_questions,(missing_cards,missing_questions)
assert len(future)==1495 and len(added)==7
for row in aliases:
    for record in by_question[key(row['year'],row['level'],row['fileid'],row['n'])]:
        assert record is records[record['id']]
assert all(by_question[r['canonical']] and r in by_question[r['canonical']] for r in records.values())
new_ids=sorted(set(future)-set(cards))
assert len(new_ids)==10 and all(splits[cid]['newCard'] for cid in new_ids)
heading_parts=[]
for row in aliases:
    grouped={}
    for record in by_question[key(row['year'],row['level'],row['fileid'],row['n'])]:
        for heading in record['headings']:
            grouped.setdefault(heading,[]).append(record['id'])
    heading_parts.append({'year':row['year'],'level':row['level'],'fileid':row['fileid'],'n':row['n'],
        'label':row['label'],'partsByHeading':grouped})
assert sum(len(row['partsByHeading'])>1 for row in heading_parts)==17
(here/'alias-heading-parts.json').write_text(json.dumps({'status':'expected topic-specific parts from candidate aliases; runtime unchanged','rows':heading_parts},ensure_ascii=False,indent=2)+'\n')
report={
    'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'status':'read-only projection; shared model not changed; not live completion',
    'baseline':{'cards':len(cards),'missingCardLinks':len(baseline_cards),'missingQuestionLinks':len(baseline_questions),'matchesCommittedKnownMisses':True},
    'projectedAfterApprovedSittingsAndCoordinatorChange':{'cards':len(future),'asksCountedFromPapers':1496,'atlasQuestions':len(questions),'missingCardLinks':len(missing_cards),'missingQuestionLinks':len(missing_questions),'numericAliasQuestions':len(aliases),'aliasCardLinks':sum(len(r['cardIds']) for r in aliases),'explicitAddressCorrections':len(corrections),'newSplitCards':new_ids,'newLanguageAnchors':added,'headingsReusedFromCanonicalFiling':True,'aliasSubjectYearLevelBookletBoundariesChecked':True,'aliasRowsWithMultipleHeadings':17,'aliasRowsWithOneHeading':186},
    'limits':['The app still has the baseline misses.','Seven anchors and ten new filings are installed only with the approved sitting commits.','The coordinator must implement and check runtime aliases and both navigation directions.','This verifies the candidate data and boundaries, not source semantics or actual app behavior.']
}
(here/'candidate-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
