const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm'), crypto = require('node:crypto');
const app = '/Users/alexlinehan/Documents/Nextstepuni-LCVP-Release-20261119';
const ru = '/Users/alexlinehan/Documents/Nextstepuni-Russian-Release-20261119';
const source = path.join(app, 'components/MarkBank/cards/lcvp/common.ts');
const ts = require(path.join(app, 'node_modules/typescript'));
const js = ts.transpileModule(fs.readFileSync(source, 'utf8'), {compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS}}).outputText;
const context = {exports: {}};
vm.runInNewContext(js, context, {timeout: 10000});
const before = context.exports.CARDS.find(c => c.id === 'lcvp-2021-cl-b1');
if (!before) throw new Error('Original live card missing');
const proposedFile = path.resolve(__dirname, '../prepared-after.json');
const proposed = JSON.parse(fs.readFileSync(proposedFile, 'utf8'));
const after = structuredClone(before);
after.questionText = proposed.questionText;
if (Object.keys(after).filter(k => JSON.stringify(after[k]) !== JSON.stringify(before[k])).join(',') !== 'questionText') throw new Error('Unexpected field changes');
if (after.totalMarks !== 6 || after.id !== proposed.id || after.conceptId !== proposed.conceptId) throw new Error('Identity/mark mismatch');
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const component = path.join(ru, 'components/MarkBank/SessionScreen.tsx');
fs.writeFileSync(path.join(__dirname, 'live-before.json'), JSON.stringify(before, null, 2) + '\n');
fs.writeFileSync(path.join(__dirname, 'cards.json'), JSON.stringify([after], null, 2) + '\n');
fs.writeFileSync(path.join(__dirname, 'input-manifest.json'), JSON.stringify({
  at: new Date().toISOString(), id: after.id,
  inputs: [source, proposedFile, component].map(file => ({file, sha256: sha(file)})),
  onlyChangedField: 'questionText', applicationChanged: false,
  scope: 'Current generated live card with proposed question only, in the unchanged local SessionScreen.'
}, null, 2) + '\n');
