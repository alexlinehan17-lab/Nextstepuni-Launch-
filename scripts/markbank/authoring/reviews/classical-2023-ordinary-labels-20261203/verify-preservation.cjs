const fs = require('node:fs');
const cp = require('node:child_process');
const vm = require('node:vm');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const root = process.cwd();
if (process.platform === 'darwin') {
  const battery = cp.execFileSync('pmset', ['-g', 'batt'], {encoding: 'utf8'});
  assert.ok(battery.includes('AC Power') || Number(battery.match(/(\d+)%/)?.[1]) >= 25, 'Battery below shared heavy-work guard');
}
const ts = require(root + '/node_modules/typescript');
const base = process.argv[2] || 'a1994ac8e02d5a308787ed7c69181f97557697e1';
const read = p => fs.readFileSync(root + '/' + p, 'utf8');
const old = p => cp.execFileSync('git', ['show', base + ':' + p], {cwd: root, encoding: 'utf8', maxBuffer: 24 * 1024 * 1024});
const canon = v => JSON.stringify(v, (_k, x) => x && typeof x === 'object' && !Array.isArray(x)
  ? Object.fromEntries(Object.keys(x).sort().map(k => [k, x[k]])) : x);
const sha = value => crypto.createHash('sha256').update(value).digest('hex');
const runtime = text => {
  const exports = {};
  vm.runInNewContext(ts.transpileModule(text, {compilerOptions: {module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022}}).outputText, {exports});
  return JSON.parse(JSON.stringify(exports.CARDS));
};
const folder = 'scripts/markbank/authoring/reviews/classical-2023-ordinary-labels-20261203';
const inputs = JSON.parse(read(folder + '/cards.json'));
const newIds = new Set(inputs.map(c => c.id));
assert.equal(newIds.size, 2);
const rows = [];
const authoredPath = 'scripts/markbank/authored/classical-studies.json';
const authored = JSON.parse(read(authoredPath)), beforeAuthored = JSON.parse(old(authoredPath));
assert.equal(canon(authored), canon([...beforeAuthored, ...inputs]));
assert.equal(beforeAuthored.length, 697);
for (const level of ['higher', 'ordinary']) {
  const path = `components/MarkBank/cards/classical-studies/${level}.ts`;
  const before = runtime(old(path)), after = runtime(read(path));
  assert.equal(canon(after.filter(c => !newIds.has(c.id))), canon(before), `${level}: every previous full object and order`);
  assert.equal(new Set(after.map(c => c.id)).size, after.length);
  for (const card of inputs.filter(c => c.level === level)) {
    const actual = after.find(c => c.id === card.id);
    assert.ok(actual, card.id);
    for (const [key, expected] of Object.entries(card)) {
      if (['coversAsks', 'figureKey'].includes(key)) continue;
      if (key === 'questionFigureIncludesPrompt') {
        assert.equal(actual.questionFigure?.includesPrompt, expected, `${card.id}: resolved figure prompt flag`);
        continue;
      }
      assert.equal(canon(actual[key]), canon(expected), `${card.id}: ${key}`);
    }
    if (card.figureKey) {
      const figure = JSON.parse(read('components/MarkBank/figures-classical-studies.json'))[card.figureKey];
      assert.equal(actual.kind, 'diagram');
      assert.equal(canon(actual.figure), canon({candId: card.figureKey, src: figure.src,
        srcHash: figure.md5, alt: figure.alt, lettersVisible: ['1', '2', '3', '4'], attribution: figure.attribution}), `${card.id}: complete original labelled figure`);
      assert.equal(sha(fs.readFileSync(root + '/public' + figure.src)), JSON.parse(read(folder + '/figure-inputs.json'))[card.figureKey].sha256);
    }
  }
  rows.push({level, before: before.length, after: after.length, oldFullObjectsExact: true, sourceSha256: sha(read(path))});
}
const filingsPath = 'scripts/atlas-model/filings/classical-studies.json';
const filings = JSON.parse(read(filingsPath)), beforeFilings = JSON.parse(old(filingsPath));
for (const [id, value] of Object.entries(beforeFilings.asks)) assert.equal(canon(filings.asks[id]), canon(value), id);
assert.equal(Object.keys(filings.asks).length, 699);
const changed = cp.execFileSync('git', ['diff', '--name-only', base, '--', 'components/MarkBank/cards'], {cwd: root, encoding: 'utf8'}).trim().split('\n').filter(Boolean).sort();
assert.deepEqual(changed, ['components/MarkBank/cards/classical-studies/ordinary.ts', 'components/MarkBank/cards/sizes.json']);
const result = {at: new Date().toISOString(), base, authoredBefore: 697, authoredAfter: 699, newCards: 2,
  exactOldObjectsAndOrder: true, exactNewSourceInputs: true, allOtherDecksUnchanged: true, rows,
  independentReview: 'PENDING', approvedDesignReview: 'PENDING', releaseAccepted: false};
fs.writeFileSync(__dirname + '/preservation-proof.json', JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result, null, 2));
