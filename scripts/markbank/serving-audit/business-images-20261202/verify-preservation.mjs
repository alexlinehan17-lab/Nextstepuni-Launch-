import assert from 'node:assert/strict';
import { readFile, writeFile, mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { build } from 'esbuild';
const baseline=JSON.parse(await readFile(process.argv[2],'utf8'));
const reviewed=JSON.parse(await readFile('components/MarkBank/cards/business/image-answers.json','utf8'));
const authored=JSON.parse(await readFile('components/MarkBank/cards/business/rubric-authored.json','utf8'));
const canonical=value=>Array.isArray(value)?value.map(canonical):value&&typeof value==='object'?Object.fromEntries(Object.keys(value).sort().map(key=>[key,canonical(value[key])])):value;
const hash=value=>createHash('sha256').update(JSON.stringify(canonical(value))).digest('hex');
const dir=await mkdtemp(join(tmpdir(),'business-source-proof-'));
try {
 const outfile=join(dir,'cards.mjs');
 await build({stdin:{resolveDir:process.cwd(),loader:'ts',contents:"export { CARDS as higher } from './components/MarkBank/cards/business/higher';export { CARDS as ordinary } from './components/MarkBank/cards/business/ordinary';"},bundle:true,format:'esm',platform:'node',outfile,logLevel:'warning'});
 const module=await import(pathToFileURL(outfile).href);const changed=[];let total=0;
 for(const level of ['higher','ordinary']) {
  const cards=module[level];const before=baseline.decks.find(d=>d.subjectId==='business'&&d.level===level);
  assert.deepEqual(cards.map(c=>c.id),before.cards.map(c=>c.id));total+=cards.length;
  for(const [index,card] of cards.entries()) {
   const old=before.cards[index]; const pin=reviewed.cards[card.id];const reconstructed=structuredClone(card);
   if(pin){
    const source=authored.cards.find(c=>c.id===card.id);
    delete reconstructed.sourceMaterial.regions;
    delete reconstructed.rubric.schemeRegions;
    reconstructed.rubric.schemePages=source.rubric.schemePages;
    assert.notEqual(hash(card),old.hash);
    changed.push({id:card.id,before:old.hash,after:hash(card),restoredBefore:hash(reconstructed)});
   }
   assert.equal(hash(reconstructed),old.hash,card.id+': change outside reviewed source fields');
  }
 }
 assert.deepEqual(changed.map(c=>c.id).sort(),Object.keys(reviewed.cards).sort());
 const proof={baselineCapturedAt:baseline.capturedAt,total,changed,unchanged:total-changed.length,scope:'Only six question source regions, answer-first scheme page order and own scheme regions. All other complete card fields exactly preserved.'};
 await writeFile(process.argv[3],JSON.stringify(proof,null,2)+'\n');console.log(JSON.stringify({total,changed:changed.length,unchanged:total-changed.length,sourceOnly:true}));
} finally {await rm(dir,{recursive:true,force:true});}
