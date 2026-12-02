const fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),vm=require('node:vm');
const assert=require('node:assert/strict');
const root=process.cwd();
const ts=require(root+'/node_modules/typescript');
const out=__dirname, main=process.argv[2]||'ca06b9785bbb5205f5a170639886fb591e6d52e5', source='855d3a8258b6a7cc256ce6f5728394cc35415f3c', repairs='906ea667581b8d7b5072714dedde89b2d982e48a';
const get=(ref,path)=>cp.execFileSync('git',['show',ref+':'+path],{cwd:root,encoding:'utf8',maxBuffer:24*1024*1024});
const current=path=>fs.readFileSync(root+'/'+path,'utf8');
const runtime=text=>{const ex={};vm.runInNewContext(ts.transpileModule(text,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText,{exports:ex});return JSON.parse(JSON.stringify(ex.CARDS));};
const canon=v=>JSON.stringify(v,(_k,x)=>x&&typeof x==='object'&&!Array.isArray(x)?Object.fromEntries(Object.keys(x).sort().map(k=>[k,x[k]])):x);
const hash=s=>crypto.createHash('sha256').update(s).digest('hex');
const accepted=JSON.parse(fs.readFileSync(out+'/accepted-28-authored-objects.json'));
const changed=new Set(accepted.map(c=>c.id)), totals=[];
assert.equal(changed.size,28);
for(const path of ['scripts/markbank/authored/classical-studies.json',...['higher','ordinary'].map(l=>'components/MarkBank/cards/classical-studies/'+l+'.ts')]) {
 const parse=path.endsWith('.json')?JSON.parse:runtime;
 const before=parse(get(main,path)),addedSource=parse(get(source,path)),repairSource=parse(get(repairs,path)),after=parse(current(path));
 const priorById=new Map(before.map(c=>[c.id,c]));
 const acceptedById=new Map(repairSource.map(c=>[c.id,c]));
 const expected=addedSource.map(c=>changed.has(c.id)?acceptedById.get(c.id):c);
 assert.equal(canon(after),canon(expected),path+': exact accepted full objects/order');
 assert.deepEqual(after.filter(c=>priorById.has(c.id)).map(c=>c.id),before.map(c=>c.id),path+': prior IDs/order');
 let unchanged=0,added=0,repaired=0;
 for(const c of after){if(changed.has(c.id)){repaired++;continue;}if(priorById.has(c.id)){assert.equal(canon(c),canon(priorById.get(c.id)),c.id);unchanged++;}else added++;}
 assert.equal(new Set(after.map(c=>c.id)).size,after.length);
 totals.push({path,prior:before.length,total:after.length,unchanged,added,repaired,sha256:hash(current(path))});
}
const authoredPath='scripts/markbank/authored/classical-studies.json';
const beforeAuthored=JSON.parse(get(main,authoredPath)),afterAuthored=JSON.parse(current(authoredPath));
const totalChanges=afterAuthored.filter(c=>changed.has(c.id)&&c.totalMarks!==beforeAuthored.find(b=>b.id===c.id).totalMarks).map(c=>({id:c.id,from:beforeAuthored.find(b=>b.id===c.id).totalMarks,to:c.totalMarks}));
assert.equal(canon(totalChanges),canon([{id:'clas-2023-ol-q9a',from:4,to:10},{id:'clas-2025-ol-q10a',from:20,to:4}]));
const baselinePath='scripts/markbank/coverage-baseline.json',baseline=JSON.parse(current(baselinePath)),beforeBaseline=JSON.parse(get(main,baselinePath));
for(const key of Object.keys(beforeBaseline))if(key!=='classical-studies')assert.equal(canon(baseline[key]),canon(beforeBaseline[key]),key+': other baseline unchanged');
const measure=JSON.parse(fs.readFileSync(out+'/union-measurement.json'));assert.equal(measure.cards,686);assert.deepEqual(measure.orphans,[]);assert.deepEqual(measure.unparsed,[]);
assert.equal(baseline['classical-studies'].cards,686);assert.equal(baseline['classical-studies'].contentHash,hash(['higher','ordinary'].map(l=>current('components/MarkBank/cards/classical-studies/'+l+'.ts')).join('')).slice(0,16));
const filingsPath='scripts/atlas-model/filings/classical-studies.json';assert.equal(canon(JSON.parse(current(filingsPath))),canon(JSON.parse(get(source,filingsPath))));
const otherDeckDiffs=cp.execFileSync('git',['diff','--name-only',main,'--','components/MarkBank/cards'],{cwd:root,encoding:'utf8'}).trim().split('\n').filter(Boolean);
assert.deepEqual(otherDeckDiffs.sort(),['components/MarkBank/cards/classical-studies/higher.ts','components/MarkBank/cards/classical-studies/ordinary.ts','components/MarkBank/cards/sizes.json'].sort());
const report={at:new Date().toISOString(),main,source,repairs,totals,totalChanges,otherDeckFilesExactMain:true,filingsExactAcceptedSource:true,measurement:{cards:measure.cards,covered:measure.covered,open:measure.open},checks:'PASS exact full authored/runtime objects, identities/order, canonical coverage and other deck files',visualAccepted:false,released:false};
fs.writeFileSync(out+'/runtime-union-proof.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
