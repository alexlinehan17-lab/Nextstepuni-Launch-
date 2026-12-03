const fs = require('node:fs'), cp = require('node:child_process'), vm = require('node:vm'), assert = require('node:assert/strict');
const root = process.cwd(), ts = require(root + '/node_modules/typescript');
const base = process.argv[2] || '15743d043ea063f4662ceb4dc4f322bb800184b6';
const folder = 'scripts/markbank/authoring/reviews/classical-2011-higher-athens-allocations-20261203';
const read = p => fs.readFileSync(root + '/' + p, 'utf8');
const old = p => cp.execFileSync('git', ['show', base + ':' + p], {cwd: root, encoding: 'utf8', maxBuffer: 32 * 1024 * 1024});
const canon = v => JSON.stringify(v, (_k, x) => x && typeof x === 'object' && !Array.isArray(x) ? Object.fromEntries(Object.keys(x).sort().map(k => [k, x[k]])) : x);
const runtime = text => {const exports = {}; vm.runInNewContext(ts.transpileModule(text, {compilerOptions: {module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022}}).outputText, {exports}); return JSON.parse(JSON.stringify(exports.CARDS));};
const inputs = JSON.parse(read(folder + '/cards.json')), ids = new Set(inputs.map(c => c.id));
assert.equal(ids.size, 4);
const path = 'scripts/markbank/authored/classical-studies.json', previous = JSON.parse(old(path)), authored = JSON.parse(read(path));
assert.equal(previous.length, 733);
assert.equal(canon(authored), canon([...previous, ...inputs]));
const counts = {};
for (const level of ['higher', 'ordinary']) {
  const p = `components/MarkBank/cards/classical-studies/${level}.ts`, before = runtime(old(p)), after = runtime(read(p));
  assert.equal(canon(after.filter(c => !ids.has(c.id))), canon(before), level + ': every previous whole object/order');
  assert.equal(new Set(after.map(c => c.id)).size, after.length);
  for (const c of inputs.filter(c => c.level === level)) {
    const actual = after.find(a => a.id === c.id); assert.ok(actual, c.id);
    for (const [k, v] of Object.entries(c)) {
      if (k === 'coversAsks') assert.equal(actual[k], undefined);
      else assert.equal(canon(actual[k]), canon(v), c.id + ':' + k);
    }
  }
  assert.equal(after.length, level === 'higher' ? 339 : 398); counts[level] = after.length;
}
const f = 'scripts/atlas-model/filings/classical-studies.json', before = JSON.parse(old(f)), after = JSON.parse(read(f));
for (const [id, v] of Object.entries(before.asks)) assert.equal(canon(after.asks[id]), canon(v), id);
assert.equal(Object.keys(after.asks).length, 737);
for (const f of JSON.parse(read(folder + '/filings.json'))) assert.equal(canon(after.asks[f.id]), canon([f.headings, 'x']), f.id);
const changed = cp.execFileSync('git', ['diff', '--name-only', base, '--', 'components/MarkBank/cards'], {cwd: root, encoding: 'utf8'}).trim().split('\n').filter(Boolean).sort();
assert.deepEqual(changed, ['components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/sizes.json']);
const proof = {at: new Date().toISOString(), base, authoredBefore: 733, authoredAfter: 737, allPreviousCompleteObjectsAndOrderExact: true, previousFilingsPreserved: 733, exactSourceAdditions: 4, allOtherDecksUnchanged: true, counts, independentReview: 'PENDING', visualReview: 'PENDING', liveAccepted: false};
fs.writeFileSync(__dirname + '/preservation-proof.json', JSON.stringify(proof, null, 2) + '\n'); console.log(JSON.stringify(proof, null, 2));
