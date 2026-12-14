import pathlib,subprocess,json,hashlib,datetime
root=pathlib.Path('/Users/alexlinehan/Nextstepuni-MarkBank-Business-Release-20261203');out=root/'scripts/markbank/audit-20261130/combined-release-20261203';d=json.loads((out/'borrowed-figure-detachment.json').read_text());index={}
for line in subprocess.check_output(['git','ls-files','-s','--','public/exam-figures'],cwd=root,text=True).splitlines():
 meta,name=line.split('\t',1);index[name]=meta.split()[1]
rows=[]
for r in d['directories']:
 local=root/r['path'];target=pathlib.Path(r['target'])
 if local.exists():continue
 names=[p for p in index if p.startswith(r['path']+'/')];bad=[]
 for name in names:
  candidate=target/pathlib.Path(name).relative_to(r['path'])
  if not candidate.is_file():bad.append(name);continue
  b=candidate.read_bytes()
  if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=index[name]:bad.append(name)
 if bad:
  local.mkdir(parents=True,exist_ok=True)
  for name in names:
   p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(subprocess.check_output(['git','cat-file','blob',index[name]]))
  rows.append({'path':r['path'],'action':'restored exact index as owned regular files','files':len(names),'staleBorrowedPaths':bad})
 else:
  local.symlink_to(target,target_is_directory=True);rows.append({'path':r['path'],'target':str(target),'action':'temporary read-only alias, every tracked original blob verified','files':len(names)})
(out/'test-figure-inputs.json').write_text(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'directories':rows,'removeAliasesBeforeFinalMainMerge':True},indent=2)+'\n');print(json.dumps({'directories':len(rows),'verifiedFiles':sum(r['files'] for r in rows)}))
