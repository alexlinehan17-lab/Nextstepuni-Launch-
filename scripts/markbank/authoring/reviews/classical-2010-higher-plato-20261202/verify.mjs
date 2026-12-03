import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';
import { comparableScheme, claimMatches } from '../../../schemeText.mjs';

const dir = 'scripts/markbank/authoring/reviews/classical-2010-higher-plato-20261202/';
const read = path => JSON.parse(readFileSync(path, 'utf8'));
const inputs = read(dir + 'inputs.json'), drafts = read(dir + 'draft-cards.json');
const ids = new Set(drafts.map(c => c.id));
const canonical = value => JSON.stringify(value, (_k, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]])) : v);
const old = path => execFileSync('git', ['show', `${inputs.base}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const hash = data => createHash('sha256').update(data).digest('hex');
const runtime = text => { const module = { exports: {} }; runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports }); return JSON.parse(JSON.stringify(module.exports.CARDS)); };
const source = read(dir + 'accepted-source-drafts.json'), successor = read(dir + 'paragraph-successor.json');
const serving = read(dir + 'independent-source-review.json'), audit = read(dir + 'independent-scoring-review.json');
assert.equal(hash(readFileSync(dir + 'accepted-source-drafts.json')), serving.draftSha256);
assert.equal(serving.draftSha256, audit.draftSha256);
assert.equal(serving.draftSha256, successor.sourceDraftSha256);
assert.equal(hash(readFileSync(dir + 'draft-cards.json')), successor.successorDraftSha256);
const expected = structuredClone(source);
for (const c of expected) {
  const phrase = c.id === 'clas-2010-hl-t9ia' ? 'Socrates does allow' : c.id === 'clas-2010-hl-t9iv' ? 'On the other hand' : null;
  if (phrase) c.rows[0].verbatim = c.rows[0].verbatim.replace(' ' + phrase, '\n\n' + phrase);
}
assert.equal(canonical(drafts), canonical(expected));
assert.equal(ids.size, 8); assert.equal(drafts.reduce((n, c) => n + c.totalMarks, 0), 200);
const scheme = comparableScheme(readFileSync(dir + 'original-scheme-text.txt', 'utf8'));
let rows = 0;
for (const c of drafts) {
  assert.equal(c.answerPresentation, 'reference'); assert.equal(c.tariffModel.kind, 'questionTotal');
  for (const row of c.rows) { assert.equal(row.marks, null); assert.ok(claimMatches(scheme, row.verbatim), `${c.id}:${row.id}`); rows++; }
}
assert.equal(rows, 17);
let count = 0, priorCount = 0;
for (const path of ['scripts/markbank/authored/classical-studies.json', 'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts']) {
  const parse = path.endsWith('.json') ? JSON.parse : runtime;
  const before = parse(old(path)), after = parse(readFileSync(path, 'utf8'));
  assert.equal(new Set(after.map(c => c.id)).size, after.length);
  assert.equal(canonical(after.filter(c => !ids.has(c.id))), canonical(before), path + ': previous full objects/order');
  const added = after.filter(c => ids.has(c.id));
  if (path.endsWith('.json')) assert.equal(canonical(added), canonical(drafts));
  else {
    count += after.length; priorCount += before.length;
    for (const c of added) {
      const source = drafts.find(d => d.id === c.id);
      for (const key of ['id', 'subjectId', 'level', 'year', 'topicId', 'conceptId', 'questionRef', 'questionText', 'stem', 'rows', 'tariffModel', 'totalMarks', 'answerPresentation', 'sourceMaterial', 'additionalSourceMaterials']) assert.equal(canonical(c[key]), canonical(source[key]), `${c.id}:${key}`);
      assert.equal(c.notes, undefined, c.id + ': author-only notes'); assert.equal(c.questionFigure, undefined);
    }
  }
}
assert.equal(count, inputs.draftTotal); assert.equal(priorCount, inputs.priorCards);
assert.equal(readFileSync('components/MarkBank/figures-classical-studies.json', 'utf8'), old('components/MarkBank/figures-classical-studies.json'));
const filingPath = 'scripts/atlas-model/filings/classical-studies.json', beforeFilings = JSON.parse(old(filingPath)), filings = read(filingPath);
for (const [id, value] of Object.entries(beforeFilings.asks)) assert.equal(canonical(filings.asks[id]), canonical(value));
const author = read(dir + 'author-filings.json'), blind = read(dir + 'independent-filings.json'), replay = read(dir + 'review-replay.json');
assert.equal(hash(readFileSync(dir + 'author-filings.json')), replay.authorFilingsSha256);
assert.equal(hash(readFileSync(dir + 'independent-filings.json')), replay.blindFilingsSha256);
assert.equal(author.frozenBeforeIndependentReader, true); assert.equal(blind.status, 'BLIND_FILINGS_FROZEN_BEFORE_READING_READER_A');
for (const f of inputs.filings) {
  assert.deepEqual(filings.asks[f.id], [[f.heading], 'r2']);
  assert.equal(author.filings.find(x => x.id === f.id).heading, f.heading);
  assert.equal(blind.filings.find(x => x.cardId === f.id).headingId, f.heading);
}
assert.equal(canonical(filings.groups), canonical(beforeFilings.groups));
const atlasPath = 'data/atlasModel/classical-studies.json', beforeAtlas = JSON.parse(old(atlasPath)), atlas = read(atlasPath);
assert.equal(canonical(atlas.groups), canonical(beforeAtlas.groups)); assert.equal(canonical(atlas.topics), canonical(beforeAtlas.topics));
const joins = file => Object.fromEntries(file.questions.flatMap(q => q[5].map(([id, topics]) => [id, topics])));
const beforeJoins = joins(beforeAtlas), afterJoins = joins(atlas); assert.equal(Object.keys(afterJoins).length, inputs.draftTotal); assert.equal(atlas.unplaced.length, 0);
for (const [id, value] of Object.entries(beforeJoins)) assert.equal(canonical(afterJoins[id]), canonical(value));
for (const id of ids) assert.deepEqual(afterJoins[id].map(i => atlas.topics[i].id), [inputs.filings.find(f => f.id === id).heading]);
const proof = read(dir + 'source-proof.json'); assert.equal(proof.runtimeInputDraftSha256, hash(readFileSync(dir + 'draft-cards.json')));
for (const s of proof.originalSources) assert.equal(hash(readFileSync(s.path)), s.sha256);
let bindings = 0;
for (const c of drafts) for (const s of [c.sourceMaterial, ...c.additionalSourceMaterials]) for (const region of s.regions) {
  const matches = proof.ownSourceRegionBindings.filter(b => b.id === c.id && b.label === s.label && b.sourceFileid === s.sourceFileid && b.page === region.p && canonical(b.region) === canonical(region.r));
  assert.equal(matches.length, 1); const b = matches[0]; assert.equal(hash(readFileSync(dir + b.file)), b.sha256); bindings++;
}
assert.equal(bindings, 29);
if (process.argv.includes('--refresh-preservation-pin')) {
  const path = 'test/markBankCardPreservation.test.ts'; let text = readFileSync(path, 'utf8');
  const cards = runtime(readFileSync('components/MarkBank/cards/classical-studies/higher.ts', 'utf8'));
  const digest = hash(cards.map(c => c.id).sort().join('\n'));
  const from = "['classical-studies:higher', CLAS_HIGHER, 281, '939dae0a50bf9850449f4b3a485136e55cd5f78500ab42c9dbfccd3e846d424e']";
  const to = `['classical-studies:higher', CLAS_HIGHER, ${cards.length}, '${digest}']`; assert.ok(text.includes(from) || text.includes(to)); text = text.replace(from, to);
  for (const [a, b] of [['+ peDeferredTotal + 142);', '+ peDeferredTotal + 150);'], ['+ russianAdditionIds.size + 142', '+ russianAdditionIds.size + 150']]) { assert.ok(text.includes(a) || text.includes(b)); text = text.replace(a, b); }
  writeFileSync(path, text);
}
if (process.argv.includes('--final')) {
  const p = 'scripts/markbank/coverage-baseline.json', before = JSON.parse(old(p)), after = read(p), measured = read(dir + 'measurement.json');
  for (const key of Object.keys(before)) if (key !== 'classical-studies') assert.equal(canonical(after[key]), canonical(before[key]), key);
  assert.equal(measured.cards, inputs.draftTotal); assert.deepEqual(measured.orphans, []); assert.deepEqual(measured.unparsed, []);
  assert.equal(after['classical-studies'].cards, inputs.draftTotal); assert.equal(after['classical-studies'].covered, measured.covered); assert.equal(after['classical-studies'].open, measured.open); assert.ok(measured.covered > before['classical-studies'].covered);
  assert.equal(after['classical-studies'].contentHash, hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16));
}
const report = { base: inputs.base, cards: count, previousFullObjectsExact: priorCount, additions: [...ids], acceptedSourceObjects: 8, originalSourceRowsMatched: rows, ownSourceRegionsReplayed: bindings, atlasJoins: count, unplaced: 0, previousJoinsExact: priorCount, independentSourceAndFilingsAccepted: true, visualAcceptance: false, released: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n'); console.log(JSON.stringify(report));
