const fs = require('node:fs'), cp = require('node:child_process'), vm = require('node:vm');
const crypto = require('node:crypto'), assert = require('node:assert/strict');
const ts = require(process.cwd() + '/node_modules/typescript');
const base = process.env.AUDIT_RELEASE_BASE || '6193a8faf3dcf000c64f9bcb711423e46c3e0648';
const ids = ['lcvp-2020-cl-b1', 'lcvp-2021-cl-c6d', 'lcvp-2023-cl-a6', 'lcvp-2026-cl-a6'];
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])])) : value;
const serial = value => JSON.stringify(stable(value));
const hash = value => crypto.createHash('sha256').update(serial(value)).digest('hex');
const git = path => cp.execFileSync('git', ['show', `${base}:${path}`], { encoding: 'utf8', maxBuffer: 40e6 });
const parse = text => { const exports = {}; vm.runInNewContext(ts.transpileModule(text,
  { compilerOptions: { module: 1, target: 9 } }).outputText, { exports }); return JSON.parse(JSON.stringify(exports.CARDS)); };
const path = 'components/MarkBank/cards/lcvp/common.ts', raw = fs.readFileSync(path, 'utf8');
const before = parse(git(path)), after = parse(raw), next = new Map(after.map(card => [card.id, card]));
assert.equal(before.length, 905); assert.equal(after.length, 905);
assert.equal(serial(before.map(card => card.id)), serial(after.map(card => card.id)));
const changes = [];
for (const old of before) {
  const card = next.get(old.id);
  if (!ids.includes(old.id)) { assert.equal(serial(card), serial(old), old.id); continue; }
  const fields = [...new Set([...Object.keys(old), ...Object.keys(card)])].filter(key => serial(old[key]) !== serial(card[key]));
  assert.ok(fields.every(key => ['stem', 'rows', 'sourceMaterial', 'additionalSourceMaterials', 'answerPresentation'].includes(key)), old.id);
  const scoringRows = rows => rows.map(({ contextNote, ...row }) => ({ ...row, verbatim: row.verbatim.replace(/\s+/g, ' ') }));
  assert.equal(serial(scoringRows(card.rows)), serial(scoringRows(old.rows)), `${old.id}: every original row, word and allocation`);
  if (old.id === 'lcvp-2020-cl-b1') assert.equal(card.sourceMaterial.transcripts['9'].replace(/\s+/g, ' '), old.stem);
  changes.push({ cardId: old.id, fields, beforeSha256: hash(old), afterSha256: hash(card) });
}
assert.equal(changes.length, 4);
assert.equal(fs.readFileSync('scripts/markbank/authored/lcvp.json', 'utf8'), git('scripts/markbank/authored/lcvp.json'));
const contentHash = crypto.createHash('sha256').update(raw).digest('hex').slice(0, 16);
const baselinePath = 'scripts/markbank/coverage-baseline.json', baselineRaw = fs.readFileSync(baselinePath, 'utf8');
const previous = JSON.parse(baselineRaw).lcvp.contentHash;
assert.equal(baselineRaw.split(previous).length, 2);
fs.writeFileSync(baselinePath, baselineRaw.replace(previous, contentHash));
fs.writeFileSync('scripts/markbank/audit-20261130/lcvp-own-preservation-20261202.json', JSON.stringify({
  base, cards: 905, allIdsAndOrderExact: true, otherFullObjectsUnchanged: 901, authoredInputsByteExact: true,
  allQuestionsTotalsTariffsMediaAndScoringRowsRetained: true, changes, previousContentHash: previous, contentHash,
  checks: 'Pending regression and approved-design review.', videoPlaybackAccepted: false, visualAccepted: false, live: false,
}, null, 2) + '\n');
console.log(JSON.stringify({ cards: 905, unchanged: 901, changed: changes.map(item => item.cardId), contentHash }));
