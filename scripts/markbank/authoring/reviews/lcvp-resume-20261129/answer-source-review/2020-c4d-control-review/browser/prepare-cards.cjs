const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm'), crypto = require('node:crypto');
const app = '/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119';
const source = path.join(app, 'components/MarkBank/cards/lcvp/common.ts');
const raw = fs.readFileSync(source);
const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
if (sha(raw) !== 'ab71baa3ff028729d99420b4e859a6083fde98b1da21d4315577d2c7e27ca460') throw new Error('Expected exact merged LCVP deck');
const ts = require(path.join(app, 'node_modules/typescript'));
const js = ts.transpileModule(raw.toString('utf8'), {compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS}}).outputText;
const ctx={exports:{}}; vm.runInNewContext(js,ctx,{timeout:10000});
const before=ctx.exports.CARDS.find(c=>c.id==='lcvp-2020-cl-c4d');
if(!before)throw new Error('Live card missing');
const review=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../review.json'),'utf8'));
const after=structuredClone(before);
for(const change of review.changes){
  const keys=change.pointer.slice(1).split('/'); let o=after;
  for(const key of keys.slice(0,-1))o=o[key];
  const key=keys.at(-1);
  if(o[key]!==change.before)throw new Error(`Runtime/source mismatch: ${change.pointer}`);
  o[key]=change.after;
}
const reverted=structuredClone(after);
for(const change of review.changes){const keys=change.pointer.slice(1).split('/');let o=reverted;for(const key of keys.slice(0,-1))o=o[key];o[keys.at(-1)]=change.before;}
if(JSON.stringify(before)!==JSON.stringify(reverted))throw new Error('Unexpected runtime change');
fs.writeFileSync(path.join(__dirname,'cards.json'),JSON.stringify({before,after},null,2)+'\n');
fs.writeFileSync(path.join(__dirname,'input-manifest.json'),JSON.stringify({
  source,sourceSha256:sha(raw),mainPin:review.mainPin,changedStringFields:review.changes.map(x=>x.pointer),
  allOtherRuntimeFieldsIdentical:true,applicationChanged:false,
  componentSha256:sha(fs.readFileSync('/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119/components/MarkBank/SessionScreen.tsx'))
},null,2)+'\n');
