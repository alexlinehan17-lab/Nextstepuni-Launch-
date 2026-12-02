// Prove the three source-reviewed repairs are the complete DCG release delta.
const fs = require('node:fs');
const cp = require('node:child_process');
const vm = require('node:vm');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ts = require(process.cwd() + '/node_modules/typescript');
const base = process.env.AUDIT_RELEASE_BASE || '87f2b6cfa0bf826ab27531689c31ca1a848ee56b';
const source = '9985d7c5516d2faa63866ec30c251a94d7f1d094';
const qa = '628cd15e8ecb87b3af315025874cefffa2171587';
const ids = ['dcg-2017-hl-c5a-7', 'dcg-2018-ol-a4a', 'dcg-2024-hl-c2d'];
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])])) : value;
const serial = value => JSON.stringify(stable(value));
const digest = value => crypto.createHash('sha256').update(serial(value)).digest('hex');
const git = (ref, path) => cp.execFileSync('git', ['show', `${ref}:${path}`], { encoding: 'utf8', maxBuffer: 40e6 });
const cards = text => {
  const exports = {};
  vm.runInNewContext(ts.transpileModule(text, { compilerOptions: { module: 1, target: 9 } }).outputText, { exports });
  return JSON.parse(JSON.stringify(exports.CARDS));
};
const old = [], current = [], reviewed = [], visual = [];
const rawHash = crypto.createHash('sha256');
for (const level of ['higher', 'ordinary']) {
  const path = `components/MarkBank/cards/dcg/${level}.ts`, raw = fs.readFileSync(path, 'utf8');
  old.push(...cards(git(base, path))); current.push(...cards(raw)); rawHash.update(raw);
  reviewed.push(...cards(git(source, path))); visual.push(...cards(git(qa, path)));
}
assert.equal(current.length, 1284);
assert.equal(serial(old.map(card => card.id)), serial(current.map(card => card.id)), 'All IDs/order retained');
const byId = list => new Map(list.map(card => [card.id, card]));
const next = byId(current), accepted = byId(reviewed), pictured = byId(visual);
const changes = [];
for (const before of old) {
  const after = next.get(before.id);
  if (!ids.includes(before.id)) { assert.equal(serial(after), serial(before), before.id); continue; }
  assert.equal(serial(after), serial(accepted.get(before.id)), `${before.id}: complete reviewed object`);
  assert.equal(serial(after), serial(pictured.get(before.id)), `${before.id}: complete approved-frame object`);
  for (const key of ['id', 'conceptId', 'topicId', 'questionRef', 'questionText', 'stem'])
    assert.equal(serial(after[key]), serial(before[key]), `${before.id}: ${key}`);
  if (before.id === 'dcg-2018-ol-a4a') {
    assert.equal(before.totalMarks, 17); assert.equal(after.totalMarks, 15);
    assert.equal(before.rows.at(-1).marks, 2);
    assert.match(before.rows.at(-1).verbatim, /presentation/i);
    assert.equal(after.rows.reduce((sum, row) => sum + row.marks, 0), 15);
    assert.equal(serial(after.rows.map(row => [row.id, row.verbatim, row.marks])),
      serial(before.rows.slice(0, -1).map(row => [row.id, row.verbatim, row.marks])));
  } else {
    assert.equal(after.totalMarks, before.totalMarks);
    assert.equal(serial(after.rows), serial(before.rows));
    assert.equal(serial(after.tariffModel), serial(before.tariffModel));
  }
  changes.push({ cardId: before.id, fields: [...new Set([...Object.keys(before), ...Object.keys(after)])]
    .filter(key => serial(before[key]) !== serial(after[key])), beforeSha256: digest(before), afterSha256: digest(after) });
}
assert.equal(changes.length, 3);
const authoredPath = 'scripts/markbank/authored/dcg.json';
const oldAuthored = JSON.parse(git(base, authoredPath)), newAuthored = JSON.parse(fs.readFileSync(authoredPath, 'utf8'));
const acceptedAuthored = byId(JSON.parse(git(source, authoredPath)));
assert.equal(serial(oldAuthored.map(card => card.id)), serial(newAuthored.map(card => card.id)));
for (let i = 0; i < oldAuthored.length; i++) {
  const before = oldAuthored[i], after = newAuthored[i];
  assert.equal(serial(after), serial(ids.includes(before.id) ? acceptedAuthored.get(before.id) : before), `${before.id}: authored scope`);
}
const correctionPath = 'scripts/markbank/card-corrections.json';
const oldCorrections = JSON.parse(git(base, correctionPath)), newCorrections = JSON.parse(fs.readFileSync(correctionPath, 'utf8'));
assert.equal(serial(newCorrections.dcg), serial(JSON.parse(git(source, correctionPath)).dcg));
delete newCorrections.dcg; assert.equal(serial(oldCorrections), serial(newCorrections), 'All other correction entries exact');
const contentHash = rawHash.digest('hex').slice(0, 16);
const baselinePath = 'scripts/markbank/coverage-baseline.json', rawBaseline = fs.readFileSync(baselinePath, 'utf8');
const previous = JSON.parse(rawBaseline).dcg.contentHash;
assert.equal(rawBaseline.split(previous).length, 2, 'Unique prior DCG fingerprint');
fs.writeFileSync(baselinePath, rawBaseline.replace(previous, contentHash));
const report = { base, source, qa, cards: current.length, allIdsAndOrderExact: true,
  otherFullObjectsUnchanged: old.length - changes.length, allThreeFullObjectsEqualReviewedSourceAndQa: true,
  allOtherAuthoredObjectsAndCorrectionEntriesExact: true, changes, previousContentHash: previous, contentHash,
  scoringCorrection: '2018 Ordinary A4(a) is 15 = 8+3+2+2; the former extra 2 presentation marks belong to the whole question. All original component rows and published wording retained.',
  visualReceipt: 'dcg-own-visual-review-20261202.json', checks: 'Recorded separately; no production claim.', live: false };
fs.writeFileSync('scripts/markbank/audit-20261130/dcg-own-release-20261202.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ cards: current.length, unchanged: old.length - changes.length, changes: changes.map(item => item.cardId), contentHash }));
