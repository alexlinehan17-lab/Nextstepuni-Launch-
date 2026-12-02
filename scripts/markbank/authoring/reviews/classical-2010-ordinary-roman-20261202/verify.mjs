import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';
const dir = 'scripts/markbank/authoring/reviews/classical-2010-ordinary-roman-20261202/';
const inputs = JSON.parse(readFileSync(dir + 'inputs.json', 'utf8'));
const drafts = JSON.parse(readFileSync(dir + 'draft-cards.json', 'utf8'));
const ids = new Set(drafts.map(c => c.id));
const canonical = value => JSON.stringify(value, (_k, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]])) : v);
const old = path => execFileSync('git', ['show', `${inputs.base}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const hash = data => createHash('sha256').update(data).digest('hex');
const runtime = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
let count = 0, priorCount = 0;
for (const path of ['scripts/markbank/authored/classical-studies.json', 'components/MarkBank/cards/classical-studies/higher.ts', 'components/MarkBank/cards/classical-studies/ordinary.ts']) {
  const parse = path.endsWith('.json') ? JSON.parse : runtime;
  const before = parse(old(path)), after = parse(readFileSync(path, 'utf8'));
  assert.equal(new Set(after.map(c => c.id)).size, after.length);
  assert.equal(canonical(after.filter(c => !ids.has(c.id))), canonical(before), path + ': all prior full objects/order');
  const added = after.filter(c => ids.has(c.id));
  if (path.endsWith('.json')) assert.equal(canonical(added), canonical(drafts));
  else {
    count += after.length; priorCount += before.length;
    for (const c of added) {
      const source = drafts.find(d => d.id === c.id);
      for (const key of ['id', 'subjectId', 'level', 'year', 'topicId', 'conceptId', 'questionRef', 'questionText', 'stem', 'rows', 'tariffModel', 'totalMarks', 'sourceMaterial', 'additionalSourceMaterials']) {
        assert.equal(canonical(c[key]), canonical(source[key]), `${c.id}:${key}`);
      }
      assert.equal(c.questionFigure.includesPrompt, false);
      assert.equal(c.questionFigure.src, `/exam-figures/classical-studies/${source.questionFigureKey}.png`);
    }
  }
}
assert.equal(count, 644); assert.equal(priorCount, 639);
const figurePath = 'components/MarkBank/figures-classical-studies.json';
const beforeFigures = JSON.parse(old(figurePath)), figures = JSON.parse(readFileSync(figurePath, 'utf8'));
for (const [key, value] of Object.entries(beforeFigures)) assert.equal(canonical(figures[key]), canonical(value));
const addedFigures = Object.keys(figures).filter(key => !(key in beforeFigures));
assert.deepEqual(addedFigures.sort(), [...inputs.newFigures].sort());
for (const key of addedFigures) assert.equal(createHash('md5').update(readFileSync('public' + figures[key].src)).digest('hex'), figures[key].md5);
const filingPath = 'scripts/atlas-model/filings/classical-studies.json';
const beforeFilings = JSON.parse(old(filingPath)), filings = JSON.parse(readFileSync(filingPath, 'utf8'));
for (const [id, value] of Object.entries(beforeFilings.asks)) assert.equal(canonical(filings.asks[id]), canonical(value));
for (const id of ids) assert.deepEqual(filings.asks[id], [[inputs.filings.find(f => f.id === id).heading], 'r2']);
assert.equal(canonical(filings.groups), canonical(beforeFilings.groups));
const atlasPath = 'data/atlasModel/classical-studies.json';
const beforeAtlas = JSON.parse(old(atlasPath)), atlas = JSON.parse(readFileSync(atlasPath, 'utf8'));
assert.equal(canonical(atlas.groups), canonical(beforeAtlas.groups));
assert.equal(canonical(atlas.topics), canonical(beforeAtlas.topics));
const joins = file => Object.fromEntries(file.questions.flatMap(q => q[5].map(([id, topics]) => [id, topics])));
const beforeJoins = joins(beforeAtlas), afterJoins = joins(atlas);
assert.equal(Object.keys(afterJoins).length, 644); assert.equal(atlas.unplaced.length, 0);
for (const [id, value] of Object.entries(beforeJoins)) assert.equal(canonical(afterJoins[id]), canonical(value));
for (const id of ids) assert.deepEqual(afterJoins[id].map(i => atlas.topics[i].id), [inputs.filings.find(f => f.id === id).heading]);
const independent = JSON.parse(readFileSync(dir + 'independent-source-review.json', 'utf8'));
const shared = JSON.parse(readFileSync(dir + 'independent-shared-noun-review.json', 'utf8'));
const successor = JSON.parse(readFileSync(dir + 'successor-integrity.json', 'utf8'));
assert.equal(hash(readFileSync(dir + 'original-six-drafts.json')), independent.draftsSha256);
assert.equal(hash(readFileSync(dir + 'draft-source-records.json')), independent.recordsSha256);
assert.equal(hash(readFileSync(dir + 'accepted-shared-noun-card.json')), shared.candidateSha256);
assert.equal(hash(readFileSync(dir + 'draft-cards.json')), successor.fiveDraftsSha256);
const expected = JSON.parse(readFileSync(dir + 'original-six-drafts.json', 'utf8'));
const entertainment = expected.find(c => c.id === 'clas-2010-ol-t10iiid');
entertainment.rows[0].verbatim = shared.contract.verbatim;
entertainment.rows[0].group.options[0] = shared.contract.options[0];
assert.equal(canonical(entertainment), canonical(JSON.parse(readFileSync(dir + 'accepted-shared-noun-card.json', 'utf8'))));
assert.equal(canonical(drafts), canonical(expected.filter(c => c.id !== 'clas-2010-ol-t10iia')));
assert.equal(independent.readerAFilingsRead, false);
for (const f of inputs.filings) assert.equal(f.heading, independent.blindFilings.find(x => x.id === f.id).heading);
const proof = JSON.parse(readFileSync(dir + 'source-proof.json', 'utf8'));
for (const s of proof.originalSources) assert.equal(hash(readFileSync(s.path)), s.sha256);
assert.equal(hash(readFileSync(dir + proof.originalCreditCrop.file)), proof.originalCreditCrop.sha256);
let bindings = 0;
for (const c of drafts) for (const s of [c.sourceMaterial, ...c.additionalSourceMaterials]) for (const region of s.regions) {
  const matches = proof.ownSourceRegionBindings.filter(b => b.id === c.id && b.label === s.label && b.sourceFileid === s.sourceFileid
    && b.page === region.p && canonical(b.region) === canonical(region.r));
  assert.equal(matches.length, 1);
  const b = matches[0]; assert.equal(hash(readFileSync(dir + b.file)), b.sha256); bindings++;
}
assert.equal(bindings, 25);
if (process.argv.includes('--refresh-preservation-pin')) {
  const path = 'test/markBankCardPreservation.test.ts'; let text = readFileSync(path, 'utf8');
  const cards = runtime(readFileSync('components/MarkBank/cards/classical-studies/ordinary.ts', 'utf8'));
  const digest = hash(cards.map(c => c.id).sort().join('\n'));
  const from = "['classical-studies:ordinary', CLAS_ORDINARY, 358, '8012795ef48d418f5e2ad3feca1e05a31908d6d99832f63e984a43c6125fa217']";
  const to = `['classical-studies:ordinary', CLAS_ORDINARY, 363, '${digest}']`;
  assert.ok(text.includes(from) || text.includes(to)); text = text.replace(from, to);
  for (const [a, b] of [['+ peDeferredTotal + 123);', '+ peDeferredTotal + 128);'], ['+ russianAdditionIds.size + 123', '+ russianAdditionIds.size + 128']]) {
    assert.ok(text.includes(a) || text.includes(b)); text = text.replace(a, b);
  }
  writeFileSync(path, text);
}
if (process.argv.includes('--final')) {
  const p = 'scripts/markbank/coverage-baseline.json';
  const before = JSON.parse(old(p)), after = JSON.parse(readFileSync(p, 'utf8'));
  const otherSubjectBase = inputs.integratedMain ? JSON.parse(execFileSync('git', ['show', `${inputs.integratedMain}:${p}`], { encoding: 'utf8' })) : before;
  for (const key of Object.keys(otherSubjectBase)) if (key !== 'classical-studies') assert.equal(canonical(after[key]), canonical(otherSubjectBase[key]), key);
  const measured = JSON.parse(readFileSync(dir + 'measurement.json', 'utf8'));
  assert.equal(measured.cards, 644); assert.deepEqual(measured.orphans, []); assert.deepEqual(measured.unparsed, []);
  assert.equal(after['classical-studies'].cards, 644); assert.equal(after['classical-studies'].covered, measured.covered);
  assert.equal(after['classical-studies'].open, measured.open); assert.ok(measured.covered > before['classical-studies'].covered);
  assert.equal(after['classical-studies'].contentHash, hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16));
}
const report = { base: inputs.base, cards: count, previousFullObjectsExact: priorCount, additions: [...ids], acceptedSourceObjects: 5,
  ownSourceRegionsReplayed: bindings, atlasJoins: 644, unplaced: 0, previousJoinsExact: 639, addedFigures,
  independentSourceAndFilingsAccepted: true, visualAcceptance: false, released: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n'); console.log(JSON.stringify(report));
