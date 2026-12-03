import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtemp, mkdir, rm, readFile, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve, relative, extname } from 'node:path';
import { pathToFileURL } from 'node:url';
import { sourceMaterialRegionsFault } from '../../sourceMaterialRegions.mjs';
const root=process.cwd();
const base=process.env.COMBINED_BASE;
const finalMain=base==='fc47f4713c5728a380a7872a43e59a0f5a048636';
const output='scripts/markbank/audit-20261130/combined-release-20261203/'+(finalMain?'runtime-main-fc47':'runtime-after518');
await mkdir(output,{recursive:true});
assert.match(base??'',/^[a-f0-9]{40}$/,'COMBINED_BASE must pin the exact reviewed predecessor; final main equivalence is bound separately.');
const includeAthens=process.env.COMBINED_ATHENS==='true';
const stable=v=>Array.isArray(v)?v.map(stable):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,stable(v[k])])):v;
const serial=v=>JSON.stringify(stable(v));
const sha=b=>createHash('sha256').update(b).digest('hex');
const hash=v=>sha(serial(v));
const git=(ref,path)=>execFileSync('git',['show',ref+':'+path],{cwd:root,maxBuffer:80e6});
const business=JSON.parse(await readFile('scripts/markbank/audit-20261130/business-release-review-cases-20261203.json'));
const changedExpected=new Map(business.cards.map(c=>[c.id,c]));
const athens=includeAthens?JSON.parse(git('31472fa911ddff66b4f76e8c5f96884cc948c650','scripts/markbank/audit-20261130/published-allocations-2011-20261203/canonical-fixtures.json')).filter(c=>c.year===2011):[];
const addedExpected=new Map(athens.map(c=>[c.id,c]));
const addedExpectedHashes=new Map(athens.map(c=>[c.id,hash(c)]));
let predecessorFixtureSha256=null;
if(finalMain){
 assert.ok(includeAthens);
 const bytes=git('15743d043ea063f4662ceb4dc4f322bb800184b6','scripts/markbank/authoring/reviews/classical-2011-higher-athens-20261203/independent-review/classical518-4717-source-20261203.json');
 predecessorFixtureSha256=sha(bytes);assert.equal(predecessorFixtureSha256,'344ef96b4b632dc8d833b80268d18ec51f8f20f92cce5acd8fc78f5e3ebadfcb');
 const prior=JSON.parse(bytes).decks.flatMap(d=>d.cards);
 for(const id of ['clas-2011-hl-t1iia','clas-2011-hl-t1iib']){const c=prior.find(c=>c.id===id);assert.ok(c);addedExpectedHashes.set(id,c.hash);}
}
const temporary=await mkdtemp(join(tmpdir(),'combined-release-runtime-'));
const geometry={sources:0,regions:0};
function inspect(v,location){
 if(!v||typeof v!=='object')return;
 if(Array.isArray(v)){v.forEach((x,i)=>inspect(x,`${location}[${i}]`));return;}
 if(Object.hasOwn(v,'pages')&&Object.hasOwn(v,'regions')){
  geometry.sources++;geometry.regions+=v.regions?.length??0;
  assert.equal(sourceMaterialRegionsFault(v,location),null,location);
 }
 for(const [k,x] of Object.entries(v))inspect(x,location+'.'+k);
}
async function capture(name,historical){
 const outfile=join(temporary,name+'.mjs');
 const built=await build({stdin:{resolveDir:root,sourcefile:'combined-release.ts',loader:'ts',contents:"export { builtDecks, loadCards } from './components/MarkBank/deck';"},bundle:true,platform:'node',format:'esm',outfile,metafile:true,logLevel:'warning',plugins:historical?[{name:'immutable-main',setup(api){api.onLoad({filter:/\.(?:ts|tsx|js|mjs|json)$/},args=>{
  const p=relative(root,args.path);if(p.startsWith('..')||p.startsWith('node_modules/'))return;
  return{contents:git(base,p).toString(),loader:extname(p)==='.json'?'json':extname(p)==='.tsx'?'tsx':extname(p)==='.ts'?'ts':'js',resolveDir:resolve(args.path,'..')};
 });}}]:[]});
 const dependencies={};
 for(const p of Object.keys(built.metafile.inputs).filter(p=>p!=='combined-release.ts'&&p!=='<stdin>')){
  assert.ok(!p.startsWith('../')&&!p.includes('node_modules/'),p);
  dependencies[p]=sha(historical?git(base,p):await readFile(p));
 }
 const {builtDecks,loadCards}=await import(pathToFileURL(outfile).href),decks=[];
 for(const d of builtDecks()){
  const cards=await loadCards(d.subjectId,d.level), records=[];
  for(const c of cards){
   if(!historical){inspect(c,c.id);if(changedExpected.has(c.id))assert.equal(serial(c),serial(changedExpected.get(c.id)),c.id+': reviewed Business complete object');if(addedExpected.has(c.id))assert.equal(serial(c),serial(addedExpected.get(c.id)),c.id+': reviewed Athens complete object');if(addedExpectedHashes.has(c.id))assert.equal(hash(c),addedExpectedHashes.get(c.id),c.id+': immutable reviewed full object hash');}
   records.push({id:c.id,sha256:hash(c)});
  }
  decks.push({...d,cards:records,sha256:hash(cards)});
 }
 return{dependencies,decks};
}
try{
 const before=await capture('before',true),after=await capture('after',false),changed=[],added=[],decks=[];
 assert.deepEqual(after.decks.map(d=>[d.subjectId,d.level]),before.decks.map(d=>[d.subjectId,d.level]));
 let preserved=0;
 for(let i=0;i<before.decks.length;i++){
  const old=before.decks[i],next=after.decks[i],om=new Map(old.cards.map(c=>[c.id,c])),nm=new Map(next.cards.map(c=>[c.id,c]));
  assert.equal(om.size,old.cards.length);assert.equal(nm.size,next.cards.length);
  assert.deepEqual(next.cards.filter(c=>om.has(c.id)).map(c=>c.id),old.cards.map(c=>c.id),'Every previous ID and relative order retained.');
  for(const c of old.cards){assert.ok(nm.has(c.id),c.id);if(nm.get(c.id).sha256!==c.sha256){assert.ok(changedExpected.has(c.id),c.id+': unexpected changed card');changed.push({id:c.id,before:c.sha256,after:nm.get(c.id).sha256});}else preserved++;}
  for(const c of next.cards)if(!om.has(c.id)){assert.ok(addedExpectedHashes.has(c.id),c.id+': unexpected added card');added.push(c);}
  decks.push({subjectId:next.subjectId,level:next.level,before:old.cards.length,after:next.cards.length,beforeSha256:old.sha256,afterSha256:next.sha256});
 }
 assert.deepEqual(changed.map(c=>c.id).sort(),[...changedExpected.keys()].sort());
 assert.deepEqual(added.map(c=>c.id).sort(),[...addedExpectedHashes.keys()].sort());
 assert.equal(decks.length,95);assert.equal(new Set(decks.map(d=>d.subjectId)).size,55);
 const total=decks.reduce((n,d)=>n+d.after,0);assert.equal(total,includeAthens?81679:81675);assert.equal(preserved,finalMain?81642:81644);
 await writeFile(output+'/runtime-before.json',JSON.stringify(before,null,2)+'\n');
 await writeFile(output+'/runtime-after.json',JSON.stringify(after,null,2)+'\n');
 const report={at:new Date().toISOString(),status:'PASS_ALL_RUNTIME_OBJECTS_AND_REVIEWED_FIXTURES',base,finalMain,predecessorFixtureSha256,includeAthens,total,unchangedFullObjects:preserved,changed,added,decks,geometry,allPriorIdsAndRelativeOrderPreserved:true,allReviewedFixturesExact:true,beforeSnapshotSha256:sha(await readFile(output+'/runtime-before.json')),afterSnapshotSha256:sha(await readFile(output+'/runtime-after.json')),limits:'Latest required CI, serving approved-design browser integration and serialized production/owner plus independent live checks remain.'};
 await writeFile(output+'/runtime-preservation.json',JSON.stringify(report,null,2)+'\n');
 console.log(JSON.stringify({total,preserved,changed:changed.length,added:added.length,decks:95,subjects:55,geometry}));
}finally{await rm(temporary,{recursive:true,force:true});}
