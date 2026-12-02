import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';
import { comparableScheme, claimMatches } from '../../../schemeText.mjs';
import { groupSourceClaims } from '../../../unlistedAnswerGroup.mjs';
const dir = 'scripts/markbank/authoring/reviews/classical-2010-higher-athens-20261202/';
const read = p => JSON.parse(readFileSync(p, 'utf8'));
const inputs = read(dir + 'inputs.json'), accepted = read(dir + 'concrete-six/draft-cards.json'), drafts = read(dir + 'runtime-input-drafts.json');
const ids = new Set(drafts.map(c => c.id));
const canon = v => JSON.stringify(v, (_k, x) => x && typeof x === 'object' && !Array.isArray(x) ? Object.fromEntries(Object.keys(x).sort().map(k => [k, x[k]])) : x);
const hash = d => createHash('sha256').update(d).digest('hex');
const old = p => execFileSync('git', ['show', `${inputs.base}:${p}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const runtime = text => { const module = { exports: {} }; runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports }); return JSON.parse(JSON.stringify(module.exports.CARDS)); };
const source = read(dir + 'independent-six-serving-review.json'), audit = read(dir + 'concrete-six/audit-concrete-review-20261202.json'), normalized = read(dir + 'runtime-input-normalization.json');
assert.equal(hash(readFileSync(dir + 'concrete-six/draft-cards.json')), source.draftSha256);
assert.equal(source.draftSha256, audit.draftSha256);
assert.equal(source.draftSha256, normalized.sourceDraftSha256);
assert.equal(hash(readFileSync(dir + 'runtime-input-drafts.json')), normalized.runtimeInputSha256);
assert.equal(hash(readFileSync(dir + 'concrete-six/source-proof.json')), source.sourceProofSha256);
assert.equal(source.sourceProofSha256, audit.sourceProofSha256);
const expected = structuredClone(accepted);
let normalizations = 0;
for (const c of expected) for (const row of c.rows) if (row.group?.perOptionSteps && row.group.perOption === undefined) {
  row.group.perOption = row.group.perOptionSteps[0]; normalizations++;
}
assert.equal(normalizations, 1); assert.equal(canon(drafts), canon(expected));
assert.equal(ids.size, 6); assert.equal(drafts.reduce((n, c) => n + c.totalMarks, 0), 200);
const scheme = comparableScheme(readFileSync(dir + 'original-scheme-text.txt', 'utf8'));
let sourceClaims = 0;
for (const c of drafts) for (const row of c.rows) {
  for (const text of row.group ? groupSourceClaims(row) : [row.verbatim]) { assert.ok(claimMatches(scheme, text), `${c.id}:${row.id}:${text}`); sourceClaims++; }
  if (row.contextNote) { assert.ok(claimMatches(scheme, row.contextNote)); sourceClaims++; }
}
let total = 0, prior = 0;
for (const path of ['scripts/markbank/authored/classical-studies.json', 'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts']) {
  const parse = path.endsWith('.json') ? JSON.parse : runtime;
  const before = parse(old(path)), after = parse(readFileSync(path, 'utf8'));
  assert.equal(new Set(after.map(c => c.id)).size, after.length);
  assert.equal(canon(after.filter(c => !ids.has(c.id))), canon(before), `${path}: previous full objects and order`);
  const added = after.filter(c => ids.has(c.id));
  if (path.endsWith('.json')) assert.equal(canon(added), canon(drafts));
  else {
    total += after.length; prior += before.length;
    for (const c of added) {
      const d = drafts.find(v => v.id === c.id);
      for (const k of ['id','subjectId','level','year','topicId','conceptId','questionRef','questionText','stem','rows','tariffModel','totalMarks','answerPresentation','sourceMaterial','additionalSourceMaterials']) assert.equal(canon(c[k]), canon(d[k]), `${c.id}:${k}`);
      assert.equal(c.notes, undefined); assert.equal(c.questionFigure, undefined);
    }
  }
}
assert.equal(total, 686); assert.equal(prior, 680);
const figurePath = 'components/MarkBank/figures-classical-studies.json';
assert.equal(canon(read(figurePath)), canon(JSON.parse(old(figurePath))));
assert.deepEqual(inputs.newFigures, []);
const filingsPath = 'scripts/atlas-model/filings/classical-studies.json', filings = read(filingsPath), beforeFilings = JSON.parse(old(filingsPath));
for (const [id, value] of Object.entries(beforeFilings.asks)) assert.equal(canon(filings.asks[id]), canon(value));
assert.equal(Object.keys(filings.asks).length, 686);
assert.equal(canon(filings.groups), canon(beforeFilings.groups));
const author = read(dir + 'concrete-six/author-final-filings.json');
assert.equal(canon(author.filings), canon(source.filings));
for (const f of author.filings) assert.deepEqual(filings.asks[f.id], [[f.heading], 'r2']);
const atlasPath = 'data/atlasModel/classical-studies.json', atlas = read(atlasPath), beforeAtlas = JSON.parse(old(atlasPath));
const joins = file => Object.fromEntries(file.questions.flatMap(q => q[5].map(([id, topics]) => [id, topics.map(i => file.topics[i].id)])));
const beforeJoins = joins(beforeAtlas), afterJoins = joins(atlas);
assert.equal(Object.keys(afterJoins).length, 686); assert.deepEqual(atlas.unplaced, []);
for (const [id, topics] of Object.entries(beforeJoins)) assert.deepEqual(afterJoins[id], topics, id);
for (const f of author.filings) assert.deepEqual(afterJoins[f.id], [f.heading]);
for (const topic of beforeAtlas.topics) assert.equal(canon(atlas.topics.find(t => t.id === topic.id)), canon(topic));
assert.equal(atlas.topics.length, 18);
const headingsPath = 'data/atlasModel/headings.json', headings = read(headingsPath), oldHeadings = JSON.parse(old(headingsPath));
assert.equal(canon(headings), canon(oldHeadings));
const proof = read(dir + 'concrete-six/source-proof.json');
for (const s of proof.originalSources) assert.equal(hash(readFileSync(s.path)), s.sha256);
let bindings = 0;
for (const c of drafts) for (const s of [c.sourceMaterial, ...c.additionalSourceMaterials]) for (const region of s.regions) {
  const matches = proof.ownSourceRegionBindings.filter(b => b.id === c.id && b.label === s.label && b.sourceFileid === s.sourceFileid && b.page === region.p && canon(b.region) === canon(region.r));
  assert.equal(matches.length, 1); const b = matches[0]; assert.equal(hash(readFileSync(dir + 'concrete-six/' + b.file)), b.sha256); bindings++;
}
assert.equal(bindings, 23);
if (process.argv.includes('--refresh-preservation-pin')) {
  const path = 'test/markBankCardPreservation.test.ts'; let text = readFileSync(path, 'utf8');
  const cards = runtime(readFileSync('components/MarkBank/cards/classical-studies/higher.ts', 'utf8'));
  const digest = hash(cards.map(c => c.id).sort().join('\n'));
  const from = old(path).match(/\['classical-studies:higher', CLAS_HIGHER, 303, '[a-f0-9]+'\]/)?.[0]; assert.ok(from);
  const to = `['classical-studies:higher', CLAS_HIGHER, ${cards.length}, '${digest}']`; assert.ok(text.includes(from) || text.includes(to)); text = text.replace(from, to);
  for (const [a,b] of [['+ peDeferredTotal + 164);','+ peDeferredTotal + 170);'],['+ russianAdditionIds.size + 164','+ russianAdditionIds.size + 170']]) { assert.ok(text.includes(a) || text.includes(b)); text = text.replace(a,b); }
  writeFileSync(path, text);
}
if (process.argv.includes('--final')) {
  const path = 'scripts/markbank/coverage-baseline.json', before = JSON.parse(old(path)), after = read(path), measurement = read(dir + 'measurement.json');
  for (const key of Object.keys(before)) if (key !== 'classical-studies') assert.equal(canon(after[key]), canon(before[key]), key);
  assert.equal(measurement.cards, 686); assert.deepEqual(measurement.orphans, []); assert.deepEqual(measurement.unparsed, []);
  assert.equal(after['classical-studies'].cards, 686); assert.equal(after['classical-studies'].covered, measurement.covered); assert.equal(after['classical-studies'].open, measurement.open);
  assert.equal(after['classical-studies'].contentHash, hash(Buffer.concat(['higher','ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0,16));
}
const report = { base: inputs.base, cards: total, priorFullObjectsAndOrderExact: prior, additions: [...ids], sourceClaims, sourceBindings: bindings, originalPDFs: 2, newFigures: [], priorHeadingMeaningAndJoinsExact: 680, allSubjectHeadingMetadataExact: true, explicitPowerIdentityFilings: 6, completeAccountAllocations: [12,12,11], supportedResponseSlots: [8,7], visualAccepted: false, released: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report,null,2)+'\n'); console.log(JSON.stringify(report));
