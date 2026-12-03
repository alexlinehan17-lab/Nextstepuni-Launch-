const fs = require('node:fs');
const cp = require('node:child_process');
const vm = require('node:vm');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const root = process.cwd(), ts = require(root + '/node_modules/typescript');
const base = process.argv[2] || '9d6ca3e388e2891b746f3235080bbf6471f83f53';
const folder = 'scripts/markbank/authoring/reviews/classical-source-approved-next-20261203';
const read = p => fs.readFileSync(root + '/' + p, 'utf8');
const old = p => cp.execFileSync('git', ['show', `${base}:${p}`], {cwd: root, encoding: 'utf8', maxBuffer: 32*1024*1024});
const canon = v => JSON.stringify(v, (_k,x) => x && typeof x === 'object' && !Array.isArray(x) ? Object.fromEntries(Object.keys(x).sort().map(k => [k,x[k]])) : x);
const sha = x => crypto.createHash('sha256').update(x).digest('hex');
const runtime = text => { const exports = {}; vm.runInNewContext(ts.transpileModule(text, {compilerOptions: {module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022}}).outputText, {exports}); return JSON.parse(JSON.stringify(exports.CARDS)); };
const inputs=JSON.parse(read(folder+'/cards.json')), selected=new Map(inputs.map(c=>[c.id,c])), repair='clas-2024-ol-q10a';
assert.equal(inputs.length,20);assert.equal(selected.size,20);
const authoredPath='scripts/markbank/authored/classical-studies.json', prior=JSON.parse(old(authoredPath)), authored=JSON.parse(read(authoredPath));
assert.equal(prior.length,699);const oldIds=new Set(prior.map(c=>c.id)), additions=inputs.filter(c=>!oldIds.has(c.id));
assert.equal(additions.length,19);assert.deepEqual(inputs.filter(c=>oldIds.has(c.id)).map(c=>c.id),[repair]);
assert.equal(canon(authored),canon([...prior.map(c=>selected.get(c.id)??c),...additions]));
const rows=[];
for(const level of ['higher','ordinary']) {
 const path=`components/MarkBank/cards/classical-studies/${level}.ts`,before=runtime(old(path)),after=runtime(read(path));
 assert.equal(canon(after.filter(c=>oldIds.has(c.id)&&c.id!==repair)),canon(before.filter(c=>c.id!==repair)),`${level}: 698 previous whole records and order`);
 assert.deepEqual(after.filter(c=>oldIds.has(c.id)).map(c=>c.id),before.map(c=>c.id));
 assert.equal(new Set(after.map(c=>c.id)).size,after.length);
 for(const source of inputs.filter(c=>c.level===level)) {
  const actual=after.find(c=>c.id===source.id);assert.ok(actual,source.id);
  for(const [key,value] of Object.entries(source)) {
   if(key==='coversAsks') {assert.equal(actual.coversAsks??1,value,source.id);continue;}
   assert.equal(canon(actual[key]),canon(value),`${source.id}:${key}`);
  }
 }
 assert.equal(after.length,level==='higher'?321:397);rows.push({level,before:before.length,after:after.length,sourceSha256:sha(read(path))});
}
const path='scripts/atlas-model/filings/classical-studies.json',beforeF=JSON.parse(old(path)),afterF=JSON.parse(read(path));
for(const [id,value] of Object.entries(beforeF.asks)) if(id!==repair) assert.equal(canon(afterF.asks[id]),canon(value),id);
for(const f of JSON.parse(read(folder+'/filings.json'))) assert.equal(canon(afterF.asks[f.id]),canon([f.headings,'x']),f.id);
assert.equal(Object.keys(afterF.asks).length,718);
const changed=cp.execFileSync('git',['diff','--name-only',base,'--','components/MarkBank/cards'],{cwd:root,encoding:'utf8'}).trim().split('\n').filter(Boolean).sort();
assert.deepEqual(changed,['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','components/MarkBank/cards/sizes.json']);
const result={at:new Date().toISOString(),base,authoredBefore:699,authoredAfter:718,exactPriorCompleteObjectsAndOrder:698,authorizedRepairIDs:[repair],exactNewSourceCards:19,priorFilingsUnchanged:698,allOtherDecksUnchanged:true,rows,independentReview:'PENDING',approvedDesignReview:'PENDING',liveAccepted:false};
fs.writeFileSync(__dirname+'/preservation-proof.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));
