// Execute both complete Agricultural Science decks and compare every full object with current main and the pinned approved-design review inputs.
import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtemp, rm, readFile, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve, relative, extname } from 'node:path';
import { pathToFileURL } from 'node:url';
const root = process.cwd(), base = process.env.AUDIT_RELEASE_BASE || 'ca06b9785bbb5205f5a170639886fb591e6d52e5';
const temporary = await mkdtemp(join(tmpdir(), 'markbank-own-union-'));
const manifest=JSON.parse(await readFile('scripts/markbank/audit-20261130/agricultural-release-review-cases-20261202.json','utf8'));
const ids=manifest.cards.map(c=>c.id);assert.equal(ids.length,8);
const visualPath='scripts/markbank/audit-20261130/agricultural-release-visual-20261203.json';
const visualBytes=await readFile(visualPath),visual=JSON.parse(visualBytes.toString('utf8'));
assert.equal(visual.status,'PASS_SCOPED_APPROVED_DESIGN');
assert.deepEqual([...visual.scope].sort(),[...ids].sort());
assert.deepEqual(visual.errors,[]);assert.deepEqual(visual.writes,[]);
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key,stable(value[key])])) : value;
const serial = value => JSON.stringify(stable(value));
const hash = value => createHash('sha256').update(serial(value)).digest('hex');
const git = path => execFileSync('git',['show',`${base}:${path}`],{cwd:root,encoding:'utf8',maxBuffer:40e6});
async function capture(directory, name, historical = false) {
  const outfile = join(temporary,name+'.mjs');
  const imports = [['agriHigher','agricultural-science/higher'],['agriOrdinary','agricultural-science/ordinary']];
  await build({stdin:{resolveDir:directory,sourcefile:'own-union-capture.ts',loader:'ts',contents:
    imports.map(([name,path])=>`import {CARDS as ${name}} from './components/MarkBank/cards/${path}';`).join('\n')
    + `\nexport const decks={${imports.map(([name])=>name).join(',')}};`},
    bundle:true,platform:'node',format:'esm',outfile,logLevel:'warning',
    plugins: historical ? [{name:'exact-main-inputs',setup(api){api.onLoad({filter:/\.(?:ts|tsx|js|mjs|json)$/},args=>{
      const path=relative(root,args.path); if(path.startsWith('..') || path.startsWith('node_modules/'))return;
      return {contents:git(path),loader:extname(path)==='.json'?'json':extname(path)==='.tsx'?'tsx':extname(path)==='.ts'?'ts':'js',resolveDir:resolve(args.path,'..')};
    });}}] : []});
  return JSON.parse(JSON.stringify((await import(pathToFileURL(outfile).href)).decks));
}
try {
 const before=await capture(root,'before',true),after=await capture(root,'after');
 const approved=new Map(manifest.cards.map(c=>[c.id,c])),changes=[],decks=[];
 for(const name of Object.keys(before)){
  assert.equal(serial(before[name].map(c=>c.id)),serial(after[name].map(c=>c.id)),name+': every ID and order preserved');
  for(let i=0;i<before[name].length;i++){
   const a=before[name][i],b=after[name][i];if(serial(a)===serial(b))continue;
   assert.ok(approved.has(a.id),'Unexpected changed card: '+a.id);
   assert.equal(serial(b),serial(approved.get(a.id)),'Entire changed card equals pinned approved-design review input: '+a.id);
   changes.push({id:a.id,fields:[...new Set([...Object.keys(a),...Object.keys(b)])].filter(k=>serial(a[k])!==serial(b[k])),beforeSha256:hash(a),afterSha256:hash(b)});
  }
  decks.push({name,cards:after[name].length,sha256:hash(after[name])});
 }
 assert.deepEqual(changes.map(c=>c.id).sort(),[...ids].sort());
 const total=decks.reduce((n,x)=>n+x.cards,0);assert.equal(total,2549);
 const receipt={at:new Date().toISOString(),base,approvedVisualAcceptance:{status:visual.status,receipt:visualPath,receiptSha256:createHash('sha256').update(visualBytes).digest('hex'),qaHead:visual.qaHead,run:visual.run,manifestSha256:visual.manifestSha256},cards:total,unchangedFullObjects:total-changes.length,changed:changes.length,identitiesAndOrderExact:true,allChangedObjectsExactApprovedInputs:true,decks,changes};
 await writeFile('scripts/markbank/audit-20261130/agricultural-release-preservation-20261202.json',JSON.stringify(receipt,null,2)+'\n');
 console.log(JSON.stringify({cards:total,unchangedFullObjects:total-changes.length,changed:changes.length,idsAndOrderExact:true,approvedInputsExact:true}));
} finally { await rm(temporary,{recursive:true,force:true}); }
