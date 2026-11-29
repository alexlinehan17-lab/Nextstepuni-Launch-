const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const ru='/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119';
const lc='/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119';
const root=path.resolve(__dirname,'../../2026-11-29-lcvp-source-counts');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const targetPath=path.join(ru,'scripts/markbank/authoring/reviews/russian-resume-20261129/replay-inputs/approved-runtime-targets.json');
const russian=structuredClone(read(targetPath).find(c=>c.id==='ru-2010-hl-gw'));
const fixedRussian=read(path.resolve(__dirname,'../russian-prepared-after.json'));
russian.questionText=fixedRussian.questionText;
const generatedPath=path.join(lc,'components/MarkBank/cards/lcvp/common.ts');
const ts=require(path.join(lc,'node_modules/typescript'));
const js=ts.transpileModule(fs.readFileSync(generatedPath,'utf8'),{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS}}).outputText;
const context={exports:{}};vm.runInNewContext(js,context,{timeout:10000});
const terms=structuredClone(context.exports.CARDS.find(c=>c.id==='lcvp-2020-cl-b1'));
Object.assign(terms,read(path.resolve(__dirname,'../lcvp-prepared-after.json')));
delete terms.figureKey;delete terms.labelKey;
const cards=[russian,terms],inputs=[targetPath,generatedPath];
for(const [year,count,ids] of [[2022,48,['lcvp-2022-cl-deferred-b3i','lcvp-2022-cl-deferred-b3i-2']],[2023,52,['lcvp-2023-cl-deferred-c6b','lcvp-2023-cl-deferred-c6b-2']]]) {
  const folder=path.join(root,`${year}-deferred-restored-prompt-check`);
  if(!read(path.join(folder,'generator-result.json')).success)throw new Error('Actual generator check has not passed');
  const file=path.join(folder,`generated-${count}.json`), generated=read(file);
  for(const id of ids){const card=generated.find(c=>c.id===id);if(!card)throw new Error(id);cards.push(card);}
  inputs.push(file);
}
if(cards.length!==6||new Set(cards.map(c=>c.id)).size!==6)throw new Error('Expected six unique prompts');
fs.writeFileSync(path.join(__dirname,'cards.json'),JSON.stringify(cards,null,2)+'\n');
const component=path.join(ru,'components/MarkBank/SessionScreen.tsx');
fs.writeFileSync(path.join(__dirname,'input-manifest.json'),JSON.stringify({inputs:inputs.map(file=>({file,sha256:sha(file)})),component:{file:component,sha256:sha(component)},cards:cards.map(c=>c.id),applicationChanged:false,scope:'Six question-text repairs in the real local component; no shared UI change.'},null,2)+'\n');
