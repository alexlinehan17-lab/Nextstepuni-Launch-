// Read-only, small predicate checks. Does NOT import/execute build-deck or run a browser.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
const root=path.dirname(fileURLToPath(import.meta.url));
const run=path.resolve(root,'../2026-11-20-lcvp-approved-125-generator-preflight/generator-isolation/run-20261120T113312Z-99eab7a1');
const scratch=path.join(run,'scratch');
const { comparableScheme,claimMatches }=await import(pathToFileURL(path.join(scratch,'scripts/markbank/schemeText.mjs')).href);
const read=n=>JSON.parse(fs.readFileSync(path.join(root,n),'utf8'));
const cards=read('original-dropped-20-cards.json');
const flattened=read('representation-alternative-16-cards.json');
const labels=read('proposed-source-labels-4-cards.json');
const code=fs.readFileSync(path.join(root,'exact-parts-predicate.js.txt'),'utf8');
if((code.match(/row\.parts\.length < 2/g)||[]).length!==1)throw Error('Unexpected predicate');
const current=new Function('c',code+'\nreturn null;');
const proposed=new Function('c',code.replace('row.parts.length < 2','row.parts.length < 1')+'\nreturn null;');
const schemes=new Map();
const trace=c=>{
 if(!schemes.has(c.year))schemes.set(c.year,comparableScheme(fs.readFileSync(path.join(scratch,`examiner-reports/lcvp/schemes/${c.year}-cl.md`),'utf8')));
 return c.rows.filter(r=>!r.unprinted).map(r=>({rowId:r.id,claim:String(r.verbatim).split(/\s[—-]\s/).pop(),matches:claimMatches(schemes.get(c.year),String(r.verbatim).split(/\s[—-]\s/).pop())}));
};
const results=cards.map(c=>({id:c.id,currentPartsFault:current(c),proposedOneOrMorePartsFault:proposed(c),originalClaims:trace(c)}));
const flattenedResults=flattened.map(c=>({id:c.id,currentPartsFault:current(c),claims:trace(c)}));
const labelResults=labels.map(c=>({id:c.id,currentPartsFault:current(c),claims:trace(c)}));
const originalBy=new Map(cards.map(c=>[c.id,c]));
const numericProof=flattened.flatMap(c=>c.rows.filter(r=>r.kind==='criterion'&&!r.unprinted).map(r=>{
 const old=originalBy.get(c.id).rows.find(x=>x.id===r.id),part=old.parts?.[0];
 if(!part||part.marks!==r.marks||JSON.stringify(part.permittedMarks)!==JSON.stringify(r.permittedMarks))throw Error(`${c.id}/${r.id}: numeric control mismatch`);
 return {id:c.id,rowId:r.id,oldPartId:part.id,allowedScoresExactlyEqual:r.permittedMarks,maximumExactlyEqual:r.marks,uiClaimKeyAndLayoutChange:true};
}));
const result={at:new Date().toISOString(),scope:'Small pure predicate/source-match diagnosis only; no actual generator, UI, shared-code or source-payload mutation.',predicateSha256:createHash('sha256').update(code).digest('hex'),currentInvalidPartsCards:results.filter(r=>r.currentPartsFault).length,proposedOneOrMoreInvalidPartsCards:results.filter(r=>r.proposedOneOrMorePartsFault).length,results,flattenedResults,labelResults,numericProof};
fs.writeFileSync(path.join(root,'pure-predicate-proof.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify({currentInvalidPartsCards:result.currentInvalidPartsCards,proposedOneOrMoreInvalidPartsCards:result.proposedOneOrMoreInvalidPartsCards,originalClaimFailureCards:results.filter(r=>r.originalClaims.some(x=>!x.matches)).map(r=>r.id),flattenedRemainingSourceFailures:flattenedResults.filter(r=>r.claims.some(x=>!x.matches)).map(r=>r.id),labelDraftSourceFailures:labelResults.filter(r=>r.claims.some(x=>!x.matches)).map(r=>r.id),numericRowsChecked:numericProof.length}));
