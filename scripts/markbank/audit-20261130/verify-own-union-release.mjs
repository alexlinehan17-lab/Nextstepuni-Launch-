// Read-only full-object proof for the twelve-card DCG/LCVP/Politics release.
import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtemp, rm, readFile, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve, relative, extname } from 'node:path';
import { pathToFileURL } from 'node:url';
const root = process.cwd(), base = process.env.AUDIT_RELEASE_BASE || '3239605362342327df026204d2abb7a2f20f3e8f';
const qa = process.env.AUDIT_QA_ROOT;
assert.ok(qa, 'Set AUDIT_QA_ROOT to the checked approved-design checkout for exact object comparison.');
const temporary = await mkdtemp(join(tmpdir(), 'markbank-own-union-'));
const ids = ['dcg-2017-hl-c5a-7','dcg-2018-ol-a4a','dcg-2024-hl-c2d','lcvp-2020-cl-b1','lcvp-2021-cl-c6d','lcvp-2023-cl-a6','lcvp-2026-cl-a6','politics-2018-ol-q1-e-i','politics-2020-hl-q4','politics-2021-hl-q2-e','politics-2024-ol-q3-e','politics-2026-hl-q3-a'];
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key,stable(value[key])])) : value;
const serial = value => JSON.stringify(stable(value));
const hash = value => createHash('sha256').update(serial(value)).digest('hex');
const git = path => execFileSync('git',['show',`${base}:${path}`],{cwd:root,encoding:'utf8',maxBuffer:40e6});
async function capture(directory, name, historical = false) {
  const outfile = join(temporary,name+'.mjs');
  const imports = [
    ['dcgHigher','dcg/higher'],['dcgOrdinary','dcg/ordinary'],['lcvp','lcvp/common'],
    ['politicsHigher','politics-and-society/higher'],['politicsOrdinary','politics-and-society/ordinary'],
  ];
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
  const before=await capture(root,'before',true), after=await capture(root,'after'), reviewed=await capture(qa,'qa');
  const changes=[],decks=[];
  for(const name of Object.keys(before)){
    const old=before[name],next=after[name],visual=new Map(reviewed[name].map(card=>[card.id,card]));
    assert.equal(serial(old.map(card=>card.id)),serial(next.map(card=>card.id)),name+': IDs/order');
    let changed=0;
    for(let i=0;i<old.length;i++){
      const a=old[i],b=next[i];
      if(!ids.includes(a.id)){assert.equal(serial(a),serial(b),a.id+': unchanged full object');continue;}
      assert.notEqual(serial(a),serial(b),a.id+': expected repair');
      assert.equal(serial(b),serial(visual.get(a.id)),a.id+': exact actual approved-QA object');
      changes.push({id:a.id,beforeSha256:hash(a),afterSha256:hash(b),fields:[...new Set([...Object.keys(a),...Object.keys(b)])].filter(k=>serial(a[k])!==serial(b[k]))});changed++;
    }
    decks.push({name,cards:next.length,unchangedFullObjects:next.length-changed,allIdsOrderExact:true,sha256:hash(next)});
  }
  assert.equal(changes.length,12);assert.equal(decks.reduce((n,d)=>n+d.cards,0),2812);
  const corrections=JSON.parse(await readFile('scripts/markbank/card-corrections.json','utf8')),old=JSON.parse(git('scripts/markbank/card-corrections.json'));
  for(const key of Object.keys(corrections))if(!['dcg','lcvp'].includes(key))assert.equal(serial(corrections[key]),serial(old[key]),key+': unrelated corrections');
  const report={at:new Date().toISOString(),base,qaHead:execFileSync('git',['rev-parse','HEAD'],{cwd:qa,encoding:'utf8'}).trim(),method:'Execute actual bundled generated modules from exact historical Git inputs, release working tree and unchanged approved-QA application. No source mutation.',cards:2812,unchangedFullObjects:2800,changes,decks,allTwelveObjectsEqualActualQa:true,visualAcceptance:'Separate actual screenshot review remains required.',live:false};
  await writeFile('scripts/markbank/audit-20261130/own-union-preservation-20261202.json',JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({cards:report.cards,unchanged:report.unchangedFullObjects,changed:changes.map(c=>c.id),qaHead:report.qaHead}));
} finally { await rm(temporary,{recursive:true,force:true}); }
