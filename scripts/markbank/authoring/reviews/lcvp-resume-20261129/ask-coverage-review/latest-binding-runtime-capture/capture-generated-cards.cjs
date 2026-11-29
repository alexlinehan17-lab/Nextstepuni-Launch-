const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const vm = require('node:vm');
const child = require('node:child_process');
const app = process.argv[2];
if (!app) throw new Error('Pass the LCVP repository path.');
const ts = require(path.join(app, 'node_modules/typescript'));
const manifest = JSON.parse(fs.readFileSync(path.join(__dirname, 'runtime-snapshot-manifest.json')));
for (const item of manifest) {
  const raw = child.execFileSync('git', ['show', `${item.commit}:${item.generatedPath}`], {cwd: app, maxBuffer: 20 * 1024 * 1024});
  if (crypto.createHash('sha256').update(raw).digest('hex') !== item.sha256) throw new Error('Generated file hash mismatch');
  const js = ts.transpileModule(raw.toString('utf8'), {compilerOptions: {target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS}}).outputText;
  const context = {exports: {}};
  vm.runInNewContext(js, context, {timeout: 10000, filename: item.generatedPath});
  const cards = context.exports.CARDS;
  if (!Array.isArray(cards)) throw new Error('Generated CARDS export missing');
  const fields = ['id', 'subjectId', 'level', 'year', 'conceptId', 'totalMarks', 'questionRef', 'questionText'];
  const material = m => ({kind: m.kind, pages: m.pages || []});
  const snapshot = cards.map(c => ({...Object.fromEntries(fields.map(k => [k,c[k]])), sourceMaterial: material(c.sourceMaterial || {}), additionalSourceMaterials: (c.additionalSourceMaterials || []).map(material)}));
  fs.writeFileSync(path.join(__dirname, `${item.label}-runtime-coverage-fields.json`), JSON.stringify(snapshot,null,2)+'\n');
  console.log(item.label, item.commit, cards.length, 'actual generated cards');
}
