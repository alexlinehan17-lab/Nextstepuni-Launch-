import assert from 'node:assert/strict';
import {build} from 'esbuild';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile,mkdtemp,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const manifest=JSON.parse(await readFile('scripts/markbank/audit-20261130/business-allocation-25-review-cases-20261203.json'));
const bytesHash=value=>createHash('sha256').update(value).digest('hex');
const stable=value=>Array.isArray(value)?value.map(stable):value&&typeof value==='object'?Object.fromEntries(Object.keys(value).sort().map(key=>[key,stable(value[key])])):value;
const hash=value=>bytesHash(JSON.stringify(stable(value)));
for(const[file,expected]of Object.entries({...manifest.sources,...manifest.boundedApplicationHashes}))assert.equal(bytesHash(await readFile(file)),expected,file);
const changed=execFileSync('git',['diff','--name-only',manifest.qaBaseline,'--','components','types','design','index.css','.audit-markbank.tsx','package.json','package-lock.json','functions/package.json','functions/package-lock.json'],{encoding:'utf8'}).trim().split('\n').filter(Boolean);
assert.ok(changed.every(file=>manifest.applicationAllowedChanges.includes(file)),JSON.stringify(changed));
// The only panel change is the scheme-region connection already in the latest approved design.
const panel='components/MarkBank/BusinessRubricPanel.tsx';
const baseline=execFileSync('git',['show',`${manifest.qaBaseline}:${panel}`],{encoding:'utf8'});
assert.equal(await readFile(panel,'utf8'),baseline.replace('          pages: rubric.schemePages,\n','          pages: rubric.schemePages,\n          regions: rubric.schemeRegions,\n'));
assert.ok(execFileSync('git',['show',`${manifest.latestApprovedDesign}:${panel}`],{encoding:'utf8'}).includes('regions: rubric.schemeRegions'));
for(const file of ['components/MarkBank/mark-bank-session-paper.css','components/MarkBank/practice-card.css','components/MarkBank/source-reader-7.css','design/tokens.ts','design/quiet-focus.css','index.css']){
 assert.equal(bytesHash(await readFile(file)),bytesHash(execFileSync('git',['show',`${manifest.latestApprovedDesign}:${file}`])),file+': current approved frame');
}
const temporary=await mkdtemp(join(tmpdir(),'business-design-parity-'));
try{
 const outfile=join(temporary,'cards.mjs');
 await build({stdin:{resolveDir:process.cwd(),sourcefile:'capture.ts',loader:'ts',contents:"import{CARDS as higher}from'./components/MarkBank/cards/business/higher';import{CARDS as ordinary}from'./components/MarkBank/cards/business/ordinary';export const decks={higher,ordinary};"},bundle:true,format:'esm',platform:'node',outfile});
 const {decks}=await import(pathToFileURL(outfile));
 for(const[name,cards]of Object.entries(decks))assert.deepEqual({cards:cards.length,sha256:hash(cards)},manifest.runtimeDecks[name],name+': every complete source object');
 const all=Object.values(decks).flat();
 assert.deepEqual(manifest.reviewIds.map(id=>all.find(card=>card.id===id)),manifest.cards);
 assert.equal(manifest.cards.length,25);assert.equal(manifest.referenceIds.length,15);
 console.log(JSON.stringify({status:'PASS',completeObjects:all.length,reviewCards:25,sourceHead:manifest.sourceHead,frame:manifest.latestApprovedDesign}));
}finally{await rm(temporary,{recursive:true,force:true});}
