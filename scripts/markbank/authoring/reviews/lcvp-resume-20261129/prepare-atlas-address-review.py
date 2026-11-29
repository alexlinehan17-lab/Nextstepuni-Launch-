"""Read-only address projection against pinned, committed Atlas data.

This deliberately does not run the application model or invent final filings.
"""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
import hashlib
import json
import re
import subprocess

here=Path(__file__).resolve().parent
out=here/'atlas-address-review'
out.mkdir(exist_ok=True)
pin=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
snapshots={}
def read_main(path):
    data=subprocess.check_output(['git','show',pin+':'+path]);snapshots[path]=hashlib.sha256(data).hexdigest();return data
read=lambda p:json.loads(p.read_text())
def dump(name,obj):
    (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
compact=json.loads(read_main('data/paperTrail/paperTopicTags-runtime.json'))
model=json.loads(read_main('data/atlasModel/lcvp.json'))
known=json.loads(read_main('test/fixtures/atlasModelKnownMisses.json'))
main=json.loads(read_main('scripts/markbank/authored/lcvp.json'))
source=read_main('scripts/atlas-model/cardAtlasAddress.ts').decode()
branch=source.split("case 'lcvp': {",1)[1].split("case 'home-economics':",1)[0]
assert '({ A: 0, B: 8, C: 11 }' in branch
assert 'String(off + Number(q))' in branch
(out/'unchanged-lcvp-address-rule.txt').write_text(("case 'lcvp': {"+branch).rstrip()+'\n')
qnum_source=re.search(r'const qnum = .*?;',source).group(0)
assert r'/\bQ\s*(\d+)/' in qnum_source
subject=compact['subjects'].index('link-modules')
papers={}
for p in compact['papers']:
    if p[0]!=subject or p[2]!='e' or not 2010<=p[3]<=2026:continue
    assert p[1]=='c'
    key=(p[3],'common',compact['files'][p[4]])
    assert key not in papers
    papers[key]={'paperKey':p[5],'numbers':[q[0] for q in p[6]],'rawQuestions':p[6]}
assert len(papers)==17
atlas_keys={(*p,n) for p,data in papers.items() for n in data['numbers']}
current_model_by_id={}
current_keys=set()
for q in model['questions']:
    assert q[0]=='link-modules'
    key=tuple(q[1:5]);current_keys.add(key)
    for cid,topics in q[5]:
        assert cid not in current_model_by_id
        current_model_by_id[cid]={'key':key,'headingIds':[model['topics'][i]['id'] for i in topics]}
assert len(current_model_by_id)==len(main)==518 and not model['unplaced']
assert not known['cards']['lcvp']
serial=lambda key:'|'.join(map(str,key))
assert sorted(serial(k) for k in atlas_keys-current_keys)==known['questions']['link-modules']
assert len(atlas_keys)==295 and len(atlas_keys-current_keys)==85

def address(card,fileid):
    match=re.search(r'\bQ\s*(\d+)',card['questionRef']);assert match
    return (card['year'],card['level'],fileid,str({'A':0,'B':8,'C':11}[card['section']]+int(match[1])))
# The independently read Python projection must match every existing generated
# card address before it is used on any future input.
for c in main:
    old=current_model_by_id[c['id']]['key']
    assert address(c,old[2])==old,(c['id'],old)

# Read the subject's actual index records; each record is a JSON object on one line.
index_text=read_main('paperTrailData.ts').decode()
start=index_text.index('"link-modules":',index_text.index('export const PAPER_TRAIL_INDEX'))
block=index_text[start:index_text.index('\n  "',start+10)]
index_entries=[json.loads(line.strip().rstrip(',')) for line in block.splitlines() if line.strip().startswith('{')]
english=[e for e in index_entries if e['lang']=='ev' and e['level']=='common' and 2010<=e['year']<=2026]
booklets={}
for entry in english:
    key=(entry['year'],entry.get('sitting','main'))
    # Some years also index the loose case-study supplement. The question
    # address belongs to the main printed booklet, not that supplement.
    main_booklets=[p for p in entry['papers'] if re.fullmatch(r'LC462CLP[0O]00EV(?:-deferred)?\.pdf',p['doc']['f'])]
    assert key not in booklets and len(main_booklets)==1
    booklets[key]=main_booklets[0]
assert len(booklets)==19
candidate=read(here/'complete-input-index/candidate-905-review-only.json')
assert len(candidate)==905
mapped=defaultdict(list)
for c in candidate:
    sitting='deferred' if '-deferred-' in c['id'] else 'main'
    fid=booklets[(c['year'],sitting)]['doc']['f']
    key=address(c,fid)
    mapped[key].append({'cardId':c['id'],'questionRef':c['questionRef'],'questionText':c['questionText'],'internalTopicIdUnchanged':c['topicId'],'sourceQuestionPages':c.get('sourceMaterial',{}).get('pages',[]),'sourceQuestionTitle':c.get('sourceMaterial',{}).get('title')})
assert len(mapped)==331
new_keys=set(mapped)-atlas_keys
assert len(new_keys)==36 and all(k[2].endswith('-deferred.pdf') for k in new_keys)
assert sum(len(mapped[k]) for k in new_keys)==100
assert atlas_keys-set(mapped)==set()
old_gap_links=[{'atlasKey':serial(k),'cardIds':[c['cardId'] for c in mapped[k]]} for k in sorted(atlas_keys-current_keys)]
assert len(old_gap_links)==85
proposed=[]
for key in sorted(new_keys):
    year,level,fileid,n=key;cards=mapped[key]
    sections={re.search(r'Section ([ABC]) Q(\d+)',c['questionRef']).group(1,2) for c in cards}
    assert len(sections)==1
    section,number=next(iter(sections))
    proposed.append({'subjectId':'link-modules','year':year,'level':level,'lang':'ev','fileid':fileid,'n':n,'label':f'Section {section} · Q{number}','sitting':'deferred','cardCount':len(cards),'parts':cards,'finalHeadingIds':None,'status':'Missing Atlas question row; source addresses prepared, final part filings must determine headings'})
for year in [2022,2023]:
    rows=[x for x in proposed if x['year']==year]
    assert len(rows)==18 and sorted(int(x['n']) for x in rows)==list(range(1,19))
    reading=read(here/f'{year}-deferred-reading.json')
    for source_record in reading['sources']:
        local=Path(source_record['path']);assert hashlib.sha256(local.read_bytes()).hexdigest()==source_record['sha256']
        size_key='doc' if source_record['role']=='paper' else 'scheme'
        assert local.stat().st_size==booklets[(year,'deferred')][size_key]['b']

dump('deferred-question-rows.candidate.json',{'status':'Review data only; no wave, generated list, canonical filing or shared code changed','rows':proposed})
dump('existing-question-gap-links.json',{'mainPin':pin,'questionGapsOnMain':85,'rows':old_gap_links})
dump('all-addresses.json',{'mainPin':pin,'rows':[{'atlasKey':serial(k),'cardIds':[c['cardId'] for c in mapped[k]]} for k in sorted(mapped)]})
dump('measurement.json',{'recordedAt':datetime.now(timezone.utc).isoformat(),'mainPin':pin,'sourceFileSha256':snapshots,'baseline':{'actualGeneratedCardAddressesChecked':518,'generatedUnplacedCards':0,'listedCardGaps':0,'atlasQuestions':295,'questionGapsRecomputedFromGeneratedModel':85},'projectionWithAllPreparedCards':{'preparedCards':905,'cardsWithExistingAtlasAddress':805,'cardsMissingAtlasPaperRows':100,'missingQuestionRows':36,'missingSittings':['2022 deferred','2023 deferred'],'existingAtlasQuestionsWithoutPreparedAddress':0,'questionsAfterAddingMissingRows':331},'existingPaperIndexHasBothDeferredPairs':True,'deferredPaperAndSchemeBytesMatchSavedSourceHashesAndIndexSizes':True,'sharedAddressRuleChanged':False,'actualModelExecutedNow':False,'headingsVerifiedNow':False,'applicationChanged':False,'limits':['This is a data/address projection, not either full automatic Atlas check.','The Python branch agrees with all 518 current generated addresses; complete model execution remains required after integration.','Final section 9 filings and the shared deferred builder repair remain necessary.','The current 85 question gaps only disappear on main after card release; none is removed from the known-miss file here.','Missing deferred rows must be added through the subject wave/source generator, never by hand-editing generated topic files.']})
(out/'README.md').write_text('''# Link Modules Atlas address review

On the checked main, the committed model has **518 cards reaching 210 questions**, with **85 Atlas questions lacking a card**. Those 85 are the 17 questions in each of 2010–2014. The address calculation reproduced every one of the 518 generated card addresses before projecting the prepared inputs.

The 905 prepared asks cover all **295 existing English Atlas questions**. The remaining **100 deferred asks** need **36 question rows**: 18 for 2022 and 18 for 2023. Both deferred paper/scheme pairs already exist in Paper Trail's index, and its recorded byte sizes match the hash-checked original files. The compact Atlas question list contains no English deferred LCVP paper yet.

`existing-question-gap-links.json` maps every existing gap to its prepared cards. `deferred-question-rows.candidate.json` lists all 36 missing addresses, printed section/question labels, associated cards and their source-page records. `all-addresses.json` lists the projected 331 questions. Final headings are deliberately unset for the missing rows: each card's final filing must supply them under CARD-STANDARD section 9.

This is an address-only projection, not a whole-model or same-heading pass. It neither changes the known-miss list nor runs the application checks. The coordinator's shared deferred recognizer repair is still needed; final filings and source/recording requirements remain. Add the missing rows through the subject's source/wave data and regenerate; never hand-edit generated output. No shared code, canonical filing or application file changed.
''')
print(json.dumps({'main':pin,'baselineQuestionGaps':85,'allCurrentAddressesMatched':518,'futureAsksMissingAtlasRows':100,'requiredDeferredQuestionRows':36,'existingQuestionsWithoutPreparedAddress':0,'headingsVerified':False}))
