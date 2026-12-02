"""Inventory retained Classical Studies sources, without network requests."""
from pathlib import Path
import collections,datetime,hashlib,json,re,subprocess
import fitz
ROOT=Path.cwd()
PLANS=Path('/Users/alexlinehan/Documents/NextStepUni-MarkBank-Lanes-20261104')
OUT=ROOT/'scripts/markbank/authoring/reviews/classical-studies-20261130'
MANIFEST=PLANS/'sources-tools/sec-archive-manifest-20260831.jsonl'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=[json.loads(line) for line in MANIFEST.read_text().splitlines() if line.strip()]
records=[r for r in manifest if r.get('exam')=='lc' and str(r.get('subjectId','')).lstrip('0')=='8' and 2010<=int(r['year'])<=2026 and r['fileid'].endswith(('EV.pdf','BV.pdf'))]
sources=json.loads((PLANS/'sources.json').read_text())['subjects']['classical-studies']
files=[];missing=[];links=[]
for r in records:
 p=ROOT/'paper-trail-corpus'/r['view']/r['year']/r['fileid']
 role='scheme' if 'markingscheme' in r['view'] else 'illustrations' if re.fullmatch(r'LC008[AG]LP0{2,3}4[EB]V.pdf',r['fileid']) else 'paper'
 level='hl' if r['fileid'].startswith('LC008ALP') else 'ol' if r['fileid'].startswith('LC008GLP') else None
 item={'archive':r,'role':role,'level':level,'path':str(p.relative_to(ROOT)),'exists':p.is_file()}
 if p.is_file():
  item.update(sha256=sha(p),bytes=p.stat().st_size)
  with fitz.open(p) as doc:item.update(pages=len(doc),pageTextLengths=[len(page.get_text()) for page in doc])
  if r['view']=='exampapers' and level:
   alias=ROOT/'examiner-reports/classical-studies/papers'/f"{r['year']}-{level}-{'004' if role=='illustrations' else '000'}-paper.pdf"
   alias.parent.mkdir(parents=True,exist_ok=True)
   if not alias.exists():alias.symlink_to(p.resolve())
   assert sha(alias)==item['sha256'],f'Alias mismatch: {alias} vs {p}';links.append({'alias':str(alias.relative_to(ROOT)),'archivePath':item['path'],'sha256':item['sha256'],'role':role,'officialFileid':r['fileid']})
 else:missing.append(item)
 files.append(item)
absence=[]
for year in [2022,2023,2024,2025]:
 for view in ['deferredexams','deferredmarkingschemes']:
  all_year=[r for r in manifest if r.get('exam')=='lc' and r.get('view')==view and int(r['year'])==year]
  ours=[r for r in all_year if str(r.get('subjectId','')).lstrip('0')=='8']
  absence.append({'year':year,'view':view,'allSubjectRecordsInSavedListing':len(all_year),'classicalStudiesRecords':ours,'scope':'Saved 31 August 2026 listing only; not a fresh nonpublication finding.'})
ordinary2020=[r for r in records if r['year']=='2020' and r['fileid'].startswith('LC008GLP')]
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'base':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'manifest':{'path':str(MANIFEST),'sha256':sha(MANIFEST)},'sourceRegister':{'path':str(PLANS/'sources.json'),'sha256':sha(PLANS/'sources.json')},'networkRequests':0,'files':files,'localReaderAliases':links,'missingLocalFiles':missing,'sittings':sorted({(int(r['archive']['year']),r['level']) for r in files if r['role']=='paper'}),'deferredArchiveEvidence':absence,'ordinary2020SavedEntries':ordinary2020,'readStatus':'Inventory only. No new complete-paper reading or independent ask count is claimed.'}
(OUT/'source-inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(OUT/'saved-classical-archive-records.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
(OUT/'previous-source-register.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'files':len(files),'roles':dict(collections.Counter(r['role'] for r in files)),'sittings':len(report['sittings']),'missingLocalFiles':[(r['path'],r['role']) for r in missing],'pages':sum(r.get('pages',0) for r in files),'deferredSavedEntries':sum(len(r['classicalStudiesRecords']) for r in absence),'ordinary2020SavedEntries':len(ordinary2020)}))
