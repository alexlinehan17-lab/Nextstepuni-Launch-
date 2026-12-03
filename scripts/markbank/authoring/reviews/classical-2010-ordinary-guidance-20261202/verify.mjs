import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { transformSync } from 'esbuild';
import { runInNewContext } from 'node:vm';
const dir = 'scripts/markbank/authoring/reviews/classical-2010-ordinary-guidance-20261202/';
const read = path => JSON.parse(readFileSync(path, 'utf8'));
const inputs = read(dir + 'inputs.json'), drafts = read(dir + 'draft-cards.json');
const ids = new Set(drafts.map(c => c.id));
const canonical = value => JSON.stringify(value, (_k, v) => v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]])) : v);
const old = path => execFileSync('git', ['show', `${inputs.base}:${path}`], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024 });
const hash = data => createHash('sha256').update(data).digest('hex');
const runtime = text => { const module = { exports: {} }; runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports }); return JSON.parse(JSON.stringify(module.exports.CARDS)); };
const plato = read(dir + 'original-eight-plato-drafts.json'), roman = read(dir + 'original-nine-roman-drafts.json'), comparison = read(dir + 'comparison-source-draft.json');
const sourcePlato = read(dir + 'independent-plato-source-review.json'), auditPlato = read(dir + 'independent-plato-scoring-review.json');
const sourceRoman = read(dir + 'independent-roman-source-review.json'), auditRoman = read(dir + 'independent-roman-final-object-review.json'), sourceComparison = read(dir + 'independent-comparison-source-review.json');
assert.equal(hash(readFileSync(dir + 'original-eight-plato-drafts.json')), sourcePlato.draftSha256);
assert.equal(sourcePlato.draftSha256, auditPlato.draftCardsSha256);
assert.equal(hash(readFileSync(dir + 'original-nine-roman-drafts.json')), sourceRoman.draftSha256);
assert.equal(sourceRoman.draftSha256, auditRoman.files['draft-cards.json']);
assert.equal(hash(readFileSync(dir + 'comparison-source-draft.json')), sourceComparison.draftSha256);
const originalDrafts = [...plato, ...roman.filter(c => !inputs.unfiledRomanDrafts.includes(c.id)), comparison];
assert.equal(canonical(read(dir + 'original-fourteen-source-drafts.json')), canonical(originalDrafts));
const successor = read(dir + 'reference-paragraph-successor.json');
assert.equal(hash(readFileSync(dir + 'original-fourteen-source-drafts.json')), successor.originalDraftsSha256);
assert.equal(hash(readFileSync(dir + 'paragraph-successor-drafts.json')), successor.successorDraftsSha256);
const citationSuccessor = read(dir + 'citation-format-successor.json');
assert.equal(hash(readFileSync(dir + 'paragraph-successor-drafts.json')), citationSuccessor.predecessorSha256);
assert.equal(hash(readFileSync(dir + 'pre-instruction-context-drafts.json')), citationSuccessor.successorSha256);
const instructionSuccessor = read(dir + 'instruction-context-successor.json');
assert.equal(hash(readFileSync(dir + instructionSuccessor.predecessor)), instructionSuccessor.predecessorSha256);
assert.equal(hash(readFileSync(dir + 'pre-wealth-paragraph-drafts.json')), instructionSuccessor.successorSha256);
const wealthSuccessor = read(dir + 'wealth-paragraph-successor.json');
assert.equal(hash(readFileSync(dir + wealthSuccessor.predecessor)), wealthSuccessor.predecessorSha256);
assert.equal(hash(readFileSync(dir + 'draft-cards.json')), wealthSuccessor.successorSha256);
const expected = structuredClone(originalDrafts);
for (const c of expected) if (c.answerPresentation === 'reference') {
  const [allocation, guidance, ...remaining] = c.rows;
  assert.equal(allocation.id, 'allocation'); assert.equal(guidance.id, 'guidance');
  const full = c.rows.map(row => row.verbatim).join(' ');
  guidance.verbatim = allocation.verbatim + ' ' + guidance.verbatim; c.rows = [guidance, ...remaining];
  assert.equal(c.rows.map(row => row.verbatim).join(' '), full);
}
assert.equal(canonical(read(dir + 'paragraph-successor-drafts.json')), canonical(expected));
for (const c of expected) {
  c.questionRef = c.questionRef.replace(/(Topic \d+\([ivx]+\))\(([a-z])\)/, '$1 Q($2)');
  c.section = c.questionRef.match(/(Topic \d+\([ivx]+\)) Q\([a-z]\)/)[1];
}
assert.equal(canonical(read(dir + 'pre-instruction-context-drafts.json')), canonical(expected));
const comparisonSuccessor = expected.find(c => c.id === instructionSuccessor.changedCard);
assert.equal(comparisonSuccessor.rows.length, 2);
const instruction = comparisonSuccessor.rows.pop();
assert.equal(instruction.id, 'other-valid-points'); assert.equal(instruction.marks, null);
assert.equal(instruction.verbatim, instructionSuccessor.originalInstruction);
comparisonSuccessor.rows[0].contextNote = instruction.verbatim;
assert.equal(canonical(read(dir + 'pre-wealth-paragraph-drafts.json')), canonical(expected));
const wealthGuidance = expected.find(c => c.id === wealthSuccessor.changedCard).rows[0];
const wealthBefore = wealthGuidance.verbatim;
assert.equal(wealthBefore.split('trade. At the other extreme').length, 2);
wealthGuidance.verbatim = wealthBefore.replace('trade. At the other extreme', 'trade.\n\nAt the other extreme');
assert.equal(wealthGuidance.verbatim.replace(/\s+/g, ' '), wealthBefore.replace(/\s+/g, ' '));
assert.equal(canonical(drafts), canonical(expected));
assert.equal(ids.size, 14); assert.equal(drafts.reduce((n, c) => n + c.totalMarks, 0), 240);
assert.equal(drafts.filter(c => c.answerPresentation === 'reference').length, 10);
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
      assert.equal(c.notes, undefined, c.id + ': author-only notes');
      if (source.questionFigureKey) { assert.equal(c.questionFigure.includesPrompt, false); assert.equal(c.questionFigure.src, `/exam-figures/classical-studies/${source.questionFigureKey}.png`); }
      else assert.equal(c.questionFigure, undefined);
    }
  }
}
assert.equal(count, inputs.draftTotal); assert.equal(priorCount, inputs.priorCards);
const figurePath = 'components/MarkBank/figures-classical-studies.json', beforeFigures = JSON.parse(old(figurePath)), figures = read(figurePath);
for (const [key, value] of Object.entries(beforeFigures)) assert.equal(canonical(figures[key]), canonical(value));
const addedFigures = Object.keys(figures).filter(key => !(key in beforeFigures)); assert.deepEqual(addedFigures.sort(), [...inputs.newFigures].sort());
for (const key of addedFigures) assert.equal(createHash('md5').update(readFileSync('public' + figures[key].src)).digest('hex'), figures[key].md5);
const filingPath = 'scripts/atlas-model/filings/classical-studies.json', beforeFilings = JSON.parse(old(filingPath)), filings = read(filingPath);
for (const [id, value] of Object.entries(beforeFilings.asks)) assert.equal(canonical(filings.asks[id]), canonical(value));
const platoA = read(dir + 'author-plato-filings.json'), platoB = read(dir + 'independent-plato-filings.json');
const romanA = read(dir + 'author-roman-filings.json'), romanB = read(dir + 'independent-roman-filings.json');
assert.equal(sourcePlato.readerAFilingsRead, false); assert.equal(romanB.readerAFilingsRead, false);
for (const f of inputs.filings) {
  assert.deepEqual(filings.asks[f.id], [[f.heading], 'r2']);
  if (f.id.startsWith('clas-2010-ol-t9')) {
    assert.equal(platoA.decisions.find(x => x.id === f.id).heading, f.heading);
    const b = platoB.filings.find(x => x.id === f.id || x.futureCardId === f.id); assert.ok(b, f.id + ': blind filing'); assert.equal(b.canonicalTopic ?? b.heading, f.heading);
  } else {
    const original = f.originalSourceAsk;
    assert.equal(romanA.decisions.find(x => x.id === 'clas-2010-ol-' + original).heading, f.heading);
    assert.equal(romanB.tasks.find(x => x.id === original).canonicalTopic, f.heading);
  }
}
assert.equal(canonical(filings.groups), canonical(beforeFilings.groups));
const atlasPath = 'data/atlasModel/classical-studies.json', beforeAtlas = JSON.parse(old(atlasPath)), atlas = read(atlasPath);
assert.equal(canonical(atlas.groups), canonical(beforeAtlas.groups)); assert.equal(canonical(atlas.topics), canonical(beforeAtlas.topics));
const joins = file => Object.fromEntries(file.questions.flatMap(q => q[5].map(([id, topics]) => [id, topics])));
const beforeJoins = joins(beforeAtlas), afterJoins = joins(atlas); assert.equal(Object.keys(afterJoins).length, inputs.draftTotal); assert.equal(atlas.unplaced.length, 0);
for (const [id, value] of Object.entries(beforeJoins)) assert.equal(canonical(afterJoins[id]), canonical(value));
for (const id of ids) assert.deepEqual(afterJoins[id].map(i => atlas.topics[i].id), [inputs.filings.find(f => f.id === id).heading]);
const proof = read(dir + 'source-proof.json'); assert.equal(proof.acceptedDraftSha256, hash(readFileSync(dir + 'draft-cards.json')));
for (const s of proof.originalSources) assert.equal(hash(readFileSync(s.path)), s.sha256);
assert.equal(hash(readFileSync(dir + proof.originalCreditCrop.file)), proof.originalCreditCrop.sha256);
let bindings = 0;
for (const c of drafts) for (const s of [c.sourceMaterial, ...c.additionalSourceMaterials]) for (const region of s.regions) {
  const matches = proof.ownSourceRegionBindings.filter(b => b.id === c.id && b.label === s.label && b.sourceFileid === s.sourceFileid && b.page === region.p && canonical(b.region) === canonical(region.r));
  assert.equal(matches.length, 1); const b = matches[0]; assert.equal(hash(readFileSync(dir + b.file)), b.sha256); bindings++;
}
assert.equal(bindings, 60);
if (process.argv.includes('--refresh-preservation-pin')) {
  const path = 'test/markBankCardPreservation.test.ts'; let text = readFileSync(path, 'utf8');
  const cards = runtime(readFileSync('components/MarkBank/cards/classical-studies/ordinary.ts', 'utf8'));
  const digest = hash(cards.map(c => c.id).sort().join('\n'));
  const from = "['classical-studies:ordinary', CLAS_ORDINARY, 363, 'ab5b7c964bc5a27a07922ce598aba2a00e2c3a837f53a3ebab3e20754c4f6204']";
  const to = `['classical-studies:ordinary', CLAS_ORDINARY, ${cards.length}, '${digest}']`; assert.ok(text.includes(from) || text.includes(to)); text = text.replace(from, to);
  for (const [a, b] of [['+ peDeferredTotal + 128);', '+ peDeferredTotal + 142);'], ['+ russianAdditionIds.size + 128', '+ russianAdditionIds.size + 142']]) { assert.ok(text.includes(a) || text.includes(b)); text = text.replace(a, b); }
  writeFileSync(path, text);
}
if (process.argv.includes('--final')) {
  const p = 'scripts/markbank/coverage-baseline.json', before = JSON.parse(old(p)), after = read(p), measured = read(dir + 'measurement.json');
  for (const key of Object.keys(before)) if (key !== 'classical-studies') assert.equal(canonical(after[key]), canonical(before[key]), key);
  assert.equal(measured.cards, inputs.draftTotal); assert.deepEqual(measured.orphans, []); assert.deepEqual(measured.unparsed, []);
  assert.equal(after['classical-studies'].cards, inputs.draftTotal); assert.equal(after['classical-studies'].covered, measured.covered); assert.equal(after['classical-studies'].open, measured.open); assert.ok(measured.covered > before['classical-studies'].covered);
  assert.equal(after['classical-studies'].contentHash, hash(Buffer.concat(['higher', 'ordinary'].map(level => readFileSync(`components/MarkBank/cards/classical-studies/${level}.ts`)))).slice(0, 16));
}
const report = { base: inputs.base, cards: count, previousFullObjectsExact: priorCount, additions: [...ids], acceptedSourceObjects: 14, ownSourceRegionsReplayed: bindings, atlasJoins: count, unplaced: 0, previousJoinsExact: priorCount, addedFigures, independentSourceAndFilingsAccepted: true, visualAcceptance: false, released: false };
writeFileSync(dir + 'integrity.json', JSON.stringify(report, null, 2) + '\n'); console.log(JSON.stringify(report));
