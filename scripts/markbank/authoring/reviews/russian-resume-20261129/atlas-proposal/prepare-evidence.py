from pathlib import Path
import json, re, hashlib
ROOT=Path('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119')
OUT=ROOT/'scripts/markbank/authoring/reviews/russian-resume-20261129/atlas-proposal'
OUT.mkdir(exist_ok=True)
read=lambda f:json.loads((ROOT/f).read_text())
cards={c['id']:c for c in read('components/MarkBank/cards/russian/reviewed.json')}
sources={s['id']:s for s in read('scripts/markbank/authoring/russian-reviewed-sources.json')}
known=read('test/fixtures/atlasModelKnownMisses.json')
# Each list follows the legacy map's printed labels, checked against the original-paper recount.
# A trailing * explicitly names all parts of a printed parent question, not a positional guess.
mapping={
'2010-hl':'c1-1 c1-2-i c1-2-ii c1-2-iii c1-3-i c1-3-ii c1-4 c1-5 c2-1 c2-2 c2-3 c2-4 c2-5',
'2010-ol':'ir1-*+la1 ir2-*+la2 mm sd cd-1-i cd-1-ii cd-2-i cd-3 cd-4',
'2011-hl':'c1-1-i c1-1-ii c1-2-i c1-2-ii c1-3-i c1-3-ii c1-4-i c1-4-ii',
'2011-ol':'ir1-* ir2-*+la2 mm sd cd-1-i cd-1-ii cd-2 cd-3 cd-4-i cd-4-ii cd-5-i cd-5-ii',
'2012-hl':'c1-1-i c1-1-ii c1-2-i c1-2-ii c1-2-iii c1-3-i c1-3-ii c1-4 c2-1 c2-2 c2-3 c2-4',
'2012-ol':'ir1-* ir2-*+la2 mm cd-1-i cd-1-ii cd-1-iii cd-2-i cd-2-ii cd-2-iii cd-3 cd-4',
'2013-hl':'c1-1-i c1-1-ii c1-1-iii c1-2-ii c1-3-i c1-3-ii c1-3-iii c1-4-i c1-4-ii',
'2013-ol':'ir1-i ir1-ii-* ir1-iii la1 ir2-i ir2-ii la2 sd cd-1-i cd-1-ii cd-1-iii cd-1-iv cd-2-i cd-2-ii cd-3-i cd-3-ii cd-4-i cd-4-ii cd-4-iii cd-4-iv',
'2014-hl':'c1-1-i c1-1-ii c1-2-i c1-2-ii c1-2-iii c1-3-i c1-3-ii c1-4 la1 c2-1 c2-2 c2-3 c2-4 la2-i la2-ii',
'2014-ol':'ir1-*+la1 ir2-*+la2 mm sd cd-*',
'2015-hl':'c1-1-i c1-1-ii c1-1-iii c1-2-i c1-2-ii c1-2-iii c1-3-i c1-3-ii c1-3-iii c1-4-i c1-4-ii c1-4-iii c1-4-iv c2-1 c2-2 c2-3 c2-4',
'2015-ol':'ir1-*+la1 ir2-*+la2 mm-i mm-ii mm-iii sd cd-1-* cd-2-* cd-3-* cd-4-*',
'2016-hl':'c1-*+la1 c2-*+la2-* sd',
'2016-ol':'ir1-*+la1 ir2-*+la2 cd-1-i cd-1-ii cd-1-iii cd-2-i cd-2-ii cd-2-iii cd-3-i cd-3-ii cd-3-iii cd-4-i cd-4-ii cd-4-iii cd-4-iv',
'2017-hl':'c1-1 c1-2-i c1-2-ii c1-2-iii c1-3-i c1-3-ii c1-4-i c1-4-ii c1-4-iii c1-4-iv c2-1 c2-2 c2-3 c2-4',
'2017-ol':'ir1-*+la1 ir2-*+la2 mm-* cd-*',
'2018-hl':'c1-1-i c1-1-ii c1-1-iii c1-2-i c1-2-ii c1-3-i c1-3-ii c1-4-i c1-4-ii c2-1 c2-2 c2-3 c2-4',
'2018-ol':'ir1-*+la1 ir2-*+la2 mm sd cd-1-i cd-1-ii cd-1-iii cd-1-iv cd-2-i cd-2-ii cd-3 cd-4-i cd-4-ii',
}
rows=[]
for sitting, specs in mapping.items():
 year,short=sitting.split('-');year=int(year);level='higher' if short=='hl' else 'ordinary';fid=f"LC099{'A' if short=='hl' else 'G'}LP000EV.pdf"
 file=f'scripts/paper-trail/answers/{year}/{fid}.json';data=read(file);numeric=[q for q in data['q'] if q['n'].isdigit()]
 specs=specs.split();assert len(numeric)==len(specs),(sitting,len(numeric),len(specs))
 for q,spec in zip(numeric,specs):
  selected=[]
  for selector in spec.split('+'):
   pattern='ru-'+sitting+'-'+selector
   matches=sorted(k for k in cards if k.startswith(pattern[:-1])) if pattern.endswith('*') else [pattern]
   assert matches and all(k in cards for k in matches),(sitting,q['n'],pattern)
   selected+=matches
  selected=list(dict.fromkeys(selected));assert all(k in sources for k in selected)
  row={'year':year,'level':level,'fileid':fid,'n':q['n'],'label':q['label'],'originalQuestionPage':q['pP'],'originalSchemePages':[x['p'] for x in q['region']],'cardIds':selected,'evidence':[]}
  for k in selected:
   s=sources[k];assert s['paperFileid']==fid
   row['evidence'].append({'cardId':k,'questionRef':cards[k]['questionRef'],'questionText':cards[k]['questionText'],'paperPages':s['paperPages'],'questionPages':s.get('questionPages',s['paperPages']),'schemePages':s['schemePages'],'paperPageIncluded':q['pP'] in s['paperPages'],'schemePagesOverlap':bool(set(row['originalSchemePages'])&set(s['schemePages']))})
  rows.append(row)
assert len(rows)==203,len(rows)
missingNumeric=[k for k in known['questions']['russian'] if k.rsplit('|',1)[1].isdigit()]
assert sorted(f"{r['year']}|{r['level']}|{r['fileid']}|{r['n']}" for r in rows)==missingNumeric
corrections=[]
for k in known['cards']['russian']:
 s=sources[k]
 n=s.get('atlasQuestionKey') or (s.get('atlasQuestions') or [{}])[0].get('n')
 assert n,(k,s)
 corrections.append({'cardId':k,'fileid':s['paperFileid'],'n':n,'questionRef':s['questionRef'],'paperPages':s['paperPages'],'schemePages':s['schemePages']})
(OUT/'legacy-row-links.candidate.json').write_text(json.dumps({'status':'candidate; shared-model change not applied','note':'Preserve every Atlas and card identity. Explicit mappings follow printed labels and original-paper evidence. Parent rows collect their printed parts, including language awareness when inside that question. Review source boundaries before use.','rows':rows},ensure_ascii=False,indent=2)+'\n')
(OUT/'canonical-address-corrections.candidate.json').write_text(json.dumps({'status':'candidate; shared-model change not applied','rows':corrections},ensure_ascii=False,indent=2)+'\n')
for r in rows:
 odd=[e['cardId'] for e in r['evidence'] if not e['paperPageIncluded'] or not e['schemePagesOverlap']]
 if odd: print('BOUNDARY REVIEW',r['year'],r['level'],r['n'],r['label'],odd)
print('Mapped',len(rows),'legacy questions and',len(corrections),'canonical addresses; data only.')
