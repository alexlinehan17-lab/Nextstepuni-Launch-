const fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=process.cwd(),ts=require(root+'/node_modules/typescript'),base=process.argv[2]||'ee39064c3d1cc1e2bc0841f72b9af92cb242f92a';
const folder='scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203';
const read=p=>fs.readFileSync(root+'/'+p,'utf8'),old=p=>cp.execFileSync('git',['show',base+':'+p],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});
const canon=v=>JSON.stringify(v,(_k,x)=>x&&typeof x==='object'&&!Array.isArray(x)?Object.fromEntries(Object.keys(x).sort().map(k=>[k,x[k]])):x);
const runtime=text=>{const exports={};vm.runInNewContext(ts.transpileModule(text,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText,{exports});return JSON.parse(JSON.stringify(exports.CARDS));};
const inputs=JSON.parse(read(folder+'/cards.json')),selection=JSON.parse(read(folder+'/selection.json'));
const added=new Set(selection.addedCardIds),repaired=new Set(selection.repairedCardIds),ids=new Set(inputs.map(c=>c.id)),byid=new Map(inputs.map(c=>[c.id,c]));
const path='scripts/markbank/authored/classical-studies.json',prior=JSON.parse(old(path)),authored=JSON.parse(read(path));
assert.equal(prior.length,727);assert.equal(ids.size,16);assert.equal(added.size,4);assert.equal(repaired.size,12);
assert.equal(canon(authored),canon([...prior.map(c=>repaired.has(c.id)?byid.get(c.id):c),...inputs.filter(c=>added.has(c.id))]));
for(const c of prior){const actual=authored.find(x=>x.id===c.id);assert.equal(actual.conceptId,c.conceptId,c.id);}
const rows=[];
for(const level of ['higher','ordinary']){
 const p=`components/MarkBank/cards/classical-studies/${level}.ts`,before=runtime(old(p)),after=runtime(read(p));
 assert.equal(canon(after.filter(c=>!ids.has(c.id))),canon(before.filter(c=>!repaired.has(c.id))),level+': every complete unrelated record and order');
 assert.equal(canon(after.filter(c=>!added.has(c.id)).map(c=>c.id)),canon(before.map(c=>c.id)),level+': all prior relative order');
 assert.equal(new Set(after.map(c=>c.id)).size,after.length);
 for(const c of inputs.filter(c=>c.level===level)){
  const actual=after.find(a=>a.id===c.id);assert.ok(actual,c.id);
  for(const[k,v]of Object.entries(c)){if(k==='coversAsks'){assert.equal(actual[k],undefined);continue;}assert.equal(canon(actual[k]),canon(v),c.id+':'+k);}
  if(repaired.has(c.id))assert.equal(actual.conceptId,before.find(a=>a.id===c.id).conceptId,c.id+': stable concept');
 }
 assert.equal(after.length,level==='higher'?333:398);rows.push({level,before:before.length,after:after.length,sourceSha256:crypto.createHash('sha256').update(read(p)).digest('hex')});
}
const f='scripts/atlas-model/filings/classical-studies.json',before=JSON.parse(old(f)),after=JSON.parse(read(f));
for(const[id,v]of Object.entries(before.asks))if(!repaired.has(id))assert.equal(canon(after.asks[id]),canon(v),id);
assert.equal(Object.keys(after.asks).length,731);
for(const f of JSON.parse(read(folder+'/filings.json')))assert.equal(canon(after.asks[f.id]),canon([f.headings,'x']),f.id);
const changed=cp.execFileSync('git',['diff','--name-only',base,'--','components/MarkBank/cards'],{cwd:root,encoding:'utf8'}).trim().split('\n').filter(Boolean).sort();
assert.deepEqual(changed,['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','components/MarkBank/cards/sizes.json']);
const result={at:new Date().toISOString(),base,authoredBefore:727,authoredAfter:731,all727PriorIdsConceptIdsAndOrderPreserved:true,exactUnrelatedPriorCompleteObjectsAndOrder:715,exactNewSourceCards:4,exactRepairedSourceCards:12,priorFilingsOutsideRepairsUnchanged:715,authoredCoverageCounts:inputs.map(c=>({id:c.id,coversAsks:c.coversAsks})),allOtherDecksUnchanged:true,rows,independentReview:'PENDING',approvedDesignReview:'PENDING',liveAccepted:false};
fs.writeFileSync(__dirname+'/preservation-proof.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
