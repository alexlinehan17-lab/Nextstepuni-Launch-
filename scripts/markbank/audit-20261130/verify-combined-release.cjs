// Replay the narrow audit union against its frozen source-reviewed inputs.
const fs = require('node:fs');
const cp = require('node:child_process');
const vm = require('node:vm');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ts = require(process.cwd() + '/node_modules/typescript');
const base = process.env.AUDIT_RELEASE_BASE || '1a91cba0c743cc22c38bbfaba1e614e944b6ccdc';
const audit = 'de756ca4f4f1e70ea6f4ea420777da504c96944b';
const qaHead = 'd324ca2be6d2b5164b31d9ce3ddbac028550de0c';
const stable = value => Array.isArray(value) ? value.map(stable) : value && typeof value === 'object'
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])])) : value;
const serial = value => JSON.stringify(stable(value));
const digest = value => crypto.createHash('sha256').update(serial(value)).digest('hex');
const git = (ref, path) => cp.execFileSync('git', ['show', `${ref}:${path}`], { encoding: 'utf8', maxBuffer: 40e6 });
const cards = source => {
  const exports = {};
  vm.runInNewContext(ts.transpileModule(source, { compilerOptions: { module: 1, target: 9 } }).outputText, { exports });
  return JSON.parse(JSON.stringify(exports.CARDS));
};
const targets = {
  physics: ['phys-2013-ol-q3-ii'],
  'ancient-greek': ['agr-2022-hl-b-q3-ii-g', 'agr-2023-hl-q4-viii'],
  chemistry: ['chem-2026-hl-q2-b-i-iv', 'chem-2012-hl-q1-a', 'chem-2024-ol-q9-a-i', 'chem-2015-ol-q11-b-kc'],
};
const checked = {
  physics: '04ea757e5abd9d5c678e4d96ada583e54f64b92d',
  'ancient-greek': '1ab67c17d6c31b61c620aaf300c7fe279b29bbec',
};
const addition = 'agr-2022-hl-b-q3-ii-g-metre';
const subjects = {};
for (const [subject, ids] of Object.entries(targets)) {
  const before = [], after = [], reviewed = [], visual = [];
  const hash = crypto.createHash('sha256');
  for (const level of ['higher', 'ordinary']) {
    const path = `components/MarkBank/cards/${subject}/${level}.ts`;
    const bytes = fs.readFileSync(path, 'utf8');
    before.push(...cards(git(base, path))); after.push(...cards(bytes)); hash.update(bytes);
    reviewed.push(...cards(git(checked[subject] || audit, path)));
    visual.push(...cards(git(qaHead, path)));
    if (checked[subject]) assert.equal(bytes, git(checked[subject], path), `${subject}: exact checked module`);
  }
  assert.equal(serial(before.map(card => card.id)), serial(after.filter(card => card.id !== addition).map(card => card.id)), `${subject}: old IDs and order`);
  const next = new Map(after.map(card => [card.id, card]));
  const approved = new Map(reviewed.map(card => [card.id, card]));
  const pictured = new Map(visual.map(card => [card.id, card]));
  const changes = [];
  for (const old of before) {
    const current = next.get(old.id);
    if (serial(old) === serial(current)) continue;
    assert.ok(ids.includes(old.id), `Unexpected changed card ${old.id}`);
    assert.equal(serial(current), serial(approved.get(old.id)), `${old.id}: full reviewed object`);
    assert.equal(serial(current), serial(pictured.get(old.id)), `${old.id}: full approved-frame object`);
    for (const field of ['id', 'conceptId', 'topicId', 'questionRef']) assert.equal(current[field], old[field], field);
    if (old.id !== 'agr-2022-hl-b-q3-ii-g') assert.equal(current.totalMarks, old.totalMarks, `${old.id}: original total`);
    changes.push({ cardId: old.id, fields: [...new Set([...Object.keys(old), ...Object.keys(current)])].filter(key => serial(old[key]) !== serial(current[key])), beforeSha256: digest(old), afterSha256: digest(current) });
  }
  assert.equal(serial(changes.map(item => item.cardId).sort()), serial([...ids].sort()), `${subject}: exact repair scope`);
  const additions = after.filter(card => !before.some(old => old.id === card.id));
  assert.equal(serial(additions.map(card => card.id)), serial(subject === 'ancient-greek' ? [addition] : []));
  if (subject === 'ancient-greek') {
    assert.equal(serial(additions[0]), serial(approved.get(addition)));
    assert.equal(serial(additions[0]), serial(pictured.get(addition)));
    const old = before.find(card => card.id === 'agr-2022-hl-b-q3-ii-g');
    const scansion = next.get(old.id), metre = next.get(addition);
    assert.equal(scansion.totalMarks + metre.totalMarks, old.totalMarks);
    assert.equal(scansion.questionText + ' ' + metre.questionText, old.questionText);
  }
  subjects[subject] = { cards: after.length, oldIdsAndOrder: 'unchanged', otherFullObjectsUnchanged: before.length - changes.length, changes, additions: additions.map(card => card.id), contentHash: hash.digest('hex').slice(0, 16) };
}
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const raw = fs.readFileSync(baselinePath, 'utf8'), baseline = JSON.parse(raw);
for (const subject of ['physics', 'ancient-greek']) assert.equal(baseline[subject].contentHash, subjects[subject].contentHash);
const previous = baseline.chemistry.contentHash;
assert.equal(raw.split(previous).length, 2, 'Unique prior Chemistry fingerprint');
fs.writeFileSync(baselinePath, raw.replace(previous, subjects.chemistry.contentHash));
const report = { base, sourceHeads: { ...checked, chemistry: audit }, qaHead, allEightTargetFullObjectsEqualQa: true, subjects, chemistryFingerprintBefore: previous,
  scope: 'Seven repaired existing tasks and one additive metre task; no other existing full card object changed. The original Greek10mark task retains its exact wording and total as6+4.',
  checks: 'Source, combined regression and approved-frame checks recorded separately; no production claim.' };
fs.writeFileSync('scripts/markbank/audit-20261130/combined-source-release-20261202.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ base, subjects: Object.fromEntries(Object.entries(subjects).map(([key, value]) => [key, { cards: value.cards, unchanged: value.otherFullObjectsUnchanged, changes: value.changes.length, additions: value.additions.length, contentHash: value.contentHash }])) }));
