const fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=process.cwd(),ts=require(root+'/node_modules/typescript'),base=process.argv[2]||'7c9baef9b8ef18a6d3829979d134f1dc4b7b43bd';
const folder='scripts/markbank/authoring/reviews/classical-source-approved-followup-20261203';
const read=p=>fs.readFileSync(root+'/'+p,'utf8'),old=p=>cp.execFileSync('git',['show',base+':'+p],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});
const canon=v=>JSON.stringify(v,(_k,x)=>x&&typeof x==='object'&&!Array.isArray(x)?Object.fromEntries(Object.keys(x).sort().map(k=>[k,x[k]])):x);
const runtime=text=>{const exports={};vm.runInNewContext(ts.transpileModule(text,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText,{exports});return JSON.parse(JSON.stringify(exports.CARDS));};
const inputs=JSON.parse(read(folder+'/cards.json')),ids=new Set(inputs.map(c=>c.id)),path='scripts/markbank/authored/classical-studies.json',prior=JSON.parse(old(path)),authored=JSON.parse(read(path));
assert.equal(prior.length,718);assert.equal(ids.size,9);assert.equal(prior.filter(c=>ids.has(c.id)).length,0);assert.equal(canon(authored),canon([...prior,...inputs]));
const rows=[];
for(const level of ['higher','ordinary']){
 const p=`components/MarkBank/cards/classical-studies/${level}.ts`,before=runtime(old(p)),after=runtime(read(p));
 assert.equal(canon(after.filter(c=>!ids.has(c.id))),canon(before),level+': every complete previous record and order');assert.equal(new Set(after.map(c=>c.id)).size,after.length);
 for(const c of inputs.filter(c=>c.level===level)){const actual=after.find(a=>a.id===c.id);assert.ok(actual,c.id);for(const[k,v]of Object.entries(c)){if(k==='coversAsks'){assert.equal(actual[k],undefined,c.id+': coversAsks is authored coverage metadata');continue;}assert.equal(canon(actual[k]),canon(v),c.id+':'+k);}}
 assert.equal(after.length,level==='higher'?329:398);rows.push({level,before:before.length,after:after.length,sourceSha256:crypto.createHash('sha256').update(read(p)).digest('hex')});
}
const f='scripts/atlas-model/filings/classical-studies.json',before=JSON.parse(old(f)),after=JSON.parse(read(f));for(const[id,v]of Object.entries(before.asks))assert.equal(canon(after.asks[id]),canon(v),id);assert.equal(Object.keys(after.asks).length,727);
for(const f of JSON.parse(read(folder+'/filings.json')))assert.equal(canon(after.asks[f.id]),canon([f.headings,'x']),f.id);
const changed=cp.execFileSync('git',['diff','--name-only',base,'--','components/MarkBank/cards'],{cwd:root,encoding:'utf8'}).trim().split('\n').filter(Boolean).sort();assert.deepEqual(changed,['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','components/MarkBank/cards/sizes.json']);
const result={at:new Date().toISOString(),base,authoredBefore:718,authoredAfter:727,exactPriorCompleteObjectsAndOrder:718,exactNewSourceCards:9,priorFilingsUnchanged:718,authoredCoverageCounts:inputs.map(c=>({id:c.id,coversAsks:c.coversAsks})),coverageMetadata:'Exact authored values preserved; canonical runtime generator omits coversAsks for all point cards.',allOtherDecksUnchanged:true,rows,independentReview:'PENDING',approvedDesignReview:'PENDING',liveAccepted:false};fs.writeFileSync(__dirname+'/preservation-proof.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
