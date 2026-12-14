import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtemp, rm, readFile, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve, relative, extname } from 'node:path';
import { pathToFileURL } from 'node:url';

const root=process.cwd(), directory='scripts/markbank/audit-20261130/';
const fixtureBytes=await readFile(directory+'business-release-review-cases-20261203.json');
const fixture=JSON.parse(fixtureBytes);
const temporary=await mkdtemp(join(tmpdir(),'business-release-'));
const stable=value=>value instanceof Map ? stable([...value]) : Array.isArray(value)?value.map(stable):value&&typeof value==='object'?Object.fromEntries(Object.keys(value).sort().map(key=>[key,stable(value[key])])):value;
const serial=value=>JSON.stringify(stable(value));
const hash=value=>createHash('sha256').update(serial(value)).digest('hex');
const bytesHash=value=>createHash('sha256').update(value).digest('hex');
const git=path=>execFileSync('git',['show',fixture.baseline+':'+path],{cwd:root,encoding:'utf8',maxBuffer:40e6});
async function capture(name,historical){
 const outfile=join(temporary,name+'.mjs');
 await build({stdin:{resolveDir:root,sourcefile:'capture.ts',loader:'ts',contents:"import{CARDS as higher}from'./components/MarkBank/cards/business/higher';import{CARDS as ordinary}from'./components/MarkBank/cards/business/ordinary';export{businessExpectedLayout}from'./components/MarkBank/businessRubric';export const decks={higher,ordinary};"},bundle:true,platform:'node',format:'esm',outfile,logLevel:'warning',plugins:historical?[{name:'exact-main-baseline',setup(api){api.onLoad({filter:/\.(?:ts|tsx|js|mjs|json)$/},args=>{
  const path=relative(root,args.path);if(path.startsWith('..')||path.startsWith('node_modules/'))return;
  return{contents:git(path),loader:extname(path)==='.json'?'json':extname(path)==='.tsx'?'tsx':extname(path)==='.ts'?'ts':'js',resolveDir:resolve(args.path,'..')};
 });}}]:[]});
 return import(pathToFileURL(outfile).href);
}
try{
 const before=await capture('before',true),after=await capture('after',false),scope=new Map(fixture.cards.map(c=>[c.id,c]));
 const changed=[],layouts=[],decks=[];
 for(const name of Object.keys(before.decks)){
  assert.deepEqual(after.decks[name].map(c=>c.id),before.decks[name].map(c=>c.id));
  for(let i=0;i<before.decks[name].length;i++){
   const original=JSON.parse(JSON.stringify(before.decks[name][i])),current=JSON.parse(JSON.stringify(after.decks[name][i]));
   if(scope.has(current.id))assert.deepEqual(current,scope.get(current.id),current.id+': exact whole approved object');
   if(serial(original)!==serial(current)){
    assert.ok(scope.has(current.id),'Unreviewed object changed: '+current.id);
    for(const key of ['id','subjectId','year','level','topicId','conceptId','additionalTopicIds','totalMarks'])assert.deepEqual(current[key],original[key],current.id+': '+key);
    assert.deepEqual(current.rubric.responses,original.rubric.responses,current.id+': all original allocation IDs and tariffs');
    changed.push({id:current.id,fields:[...new Set([...Object.keys(original),...Object.keys(current)])].filter(k=>serial(original[k])!==serial(current[k])),beforeSha256:hash(original),afterSha256:hash(current)});
   }
   if(current.kind==='rubric'&&current.rubric.system==='business'){
    const oldLayout=before.businessExpectedLayout(original.rubric),newLayout=after.businessExpectedLayout(current.rubric);
    if(fixture.explicitReferenceIds.includes(current.id))assert.equal(newLayout.kind,'reference');
    else if(!scope.has(current.id))assert.equal(serial(newLayout),serial(oldLayout),current.id+': unreviewed presentation unchanged');
    if(serial(oldLayout)!==serial(newLayout)){
     assert.ok(scope.has(current.id),'Unreviewed presentation changed: '+current.id);
     layouts.push({id:current.id,before:oldLayout?.kind??null,after:newLayout?.kind??null});
    }
   }
  }
  decks.push({name,cards:after.decks[name].length,sha256:hash(after.decks[name])});
 }
 assert.deepEqual(changed.map(c=>c.id).sort(),[...scope.keys()].sort());
 assert.equal(changed.length,31);assert.equal(decks.reduce((n,d)=>n+d.cards,0),2163);
 const explicit=Object.values(after.decks).flat().filter(c=>c.kind==='rubric'&&c.rubric.system==='business'&&c.rubric.expected?.presentation==='reference').map(c=>c.id);
 assert.deepEqual(explicit.sort(),[...fixture.explicitReferenceIds].sort());assert.equal(explicit.length,18);
 const helper=await readFile('components/MarkBank/businessRubric.ts','utf8');assert.ok(!helper.includes('businessHasCumulativeExamples'));
 const receipt={at:new Date().toISOString(),status:'PASS_BOUNDED_REVIEWED_BUSINESS_RELEASE_RUNTIME',baseline:fixture.baseline,sourceDataHead:fixture.sourceDataHead,fixtureSha256:bytesHash(fixtureBytes),cards:2163,changed:31,unrelatedFullObjectsAndPresentationUnchanged:2132,idsOrderIdentityAndPublishedAllocationsPreserved:true,explicitReferenceIds:explicit,broaderCumulativeHeuristicIncluded:false,decks,changes:changed,presentationChanges:layouts,limitation:'Required release checks, independent integration review, final-main union and live acceptance remain separate gates.'};
 await writeFile(directory+'business-release-preservation-20261203.json',JSON.stringify(receipt,null,2)+'\n');
 console.log(JSON.stringify({cards:2163,changed:31,unchanged:2132,explicitReferences:18,broaderCumulativeHeuristic:false}));
}finally{await rm(temporary,{recursive:true,force:true});}
