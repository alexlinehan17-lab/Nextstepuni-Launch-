import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { transformSync } from 'esbuild';

const subject = process.argv[2];
assert(['maths', 'construction-studies'].includes(subject), 'Choose a reviewed subject');
const name = subject === 'maths' ? 'maths' : 'construction';
const manifest = JSON.parse(readFileSync(`scripts/markbank/authoring/reviews/${name}-reader-corrections-20261201.json`, 'utf8'));
const fromBase = path => execFileSync('git', ['show', `${manifest.base}:${path}`], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
const levels = subject === 'maths' ? ['higher', 'ordinary', 'foundation'] : ['higher', 'ordinary'];
const decode = text => {
  const module = { exports: {} };
  runInNewContext(transformSync(text, { loader: 'ts', format: 'cjs' }).code, { module, exports: module.exports });
  return JSON.parse(JSON.stringify(module.exports.CARDS));
};
const hash = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');
const before = levels.flatMap(level => decode(fromBase(`components/MarkBank/cards/${subject}/${level}.ts`)));
const after = levels.flatMap(level => decode(readFileSync(`components/MarkBank/cards/${subject}/${level}.ts`, 'utf8')));
const authoredPath = `scripts/markbank/authored/${subject}.json`;
const authoredBefore = JSON.parse(fromBase(authoredPath));
const authoredAfter = JSON.parse(readFileSync(authoredPath, 'utf8'));

function expectedCards(cards, served) {
  const expected = structuredClone(cards);
  const byId = new Map(expected.map(card => [card.id, card]));
  assert.equal(byId.size, cards.length, 'Duplicate card identity');
  for (const fix of manifest.fixes) {
    const card = byId.get(fix.cardId);
    assert(card, `Missing ${fix.cardId}`);
    if (subject === 'maths') {
      assert.equal(card.stem, fix.beforeFix);
      card.stem = fix.proposedAfter;
      if (served) {
        assert(card.questionFigure.alt.includes(fix.beforeFix), `Missing figure text: ${card.id}`);
        card.questionFigure.alt = card.questionFigure.alt.replace(fix.beforeFix, fix.proposedAfter);
      }
    } else {
      for (const [id, rowId] of [[fix.cardId, fix.rowId], ...fix.alsoOn]) {
        const row = byId.get(id)?.rows.find(item => item.id === rowId);
        assert.equal(row?.contextNote, fix.beforeFix, `${id}/${rowId}`);
        row.contextNote = fix.proposedAfter;
      }
    }
  }
  return expected;
}

assert.deepEqual(authoredAfter, expectedCards(authoredBefore, false), 'Authored cards differ outside approved corrections');
const expectedRuntime = expectedCards(before, true);
const boundaryIds = [];
if (subject === 'maths') {
  const boundaries = JSON.parse(readFileSync('scripts/markbank/authoring/reviews/maths-boundaries-20261201/review.json', 'utf8'));
  for (const record of boundaries.records) {
    const card = expectedRuntime.find(item => item.id === record.cardId);
    assert(card, record.cardId);
    const review = JSON.parse(readFileSync(record.review, 'utf8')).cards.find(item => item.id === record.cardId);
    assert(record.accepted.review.some(accepted => hash({ ...accepted, ...record.fields }) === hash(review)), `${record.cardId}: unreviewed source record`);
    assert.deepEqual(card.mathematicsScale.schemePages, review.schemePages);
    assert.deepEqual(card.sourceMaterial.pages, review.sourcePages);
    card.mathematicsScale.schemeRegions = record.fields.schemeRegions;
    card.mathematicsScale.generalNotesPages = record.fields.generalNotesPages;
    if (record.fields.sourceRegions) card.sourceMaterial.regions = record.fields.sourceRegions;
    boundaryIds.push(card.id);
  }
  const crop = boundaries.questionCrop;
  const card = expectedRuntime.find(item => item.id === crop.cardId);
  assert.equal(card.questionFigure.candId, crop.key);
  card.questionFigure.srcHash = crop.imageMd5;
}
if (subject === 'construction-studies') {
  const boundaries = JSON.parse(readFileSync('scripts/markbank/authoring/reviews/construction-boundaries-20261201/review.json', 'utf8'));
  for (const record of [...boundaries.records, ...(boundaries.readerOnlyRecords ?? [])]) {
    const raw = authoredAfter.find(card => card.id === record.cardId);
    assert(record.rawAccepted.some(accepted => hash(accepted) === hash(raw)), `${record.cardId}: unreviewed authored input`);
    const card = expectedRuntime.find(item => item.id === record.cardId);
    assert.equal(card.kind, 'question');
    assert.deepEqual(card.sourceMaterial, raw.sourceMaterial, `${card.id}: original reader`);
    assert.equal(card.questionFigure.candId, raw.questionFigureKey);
    if (record.retainedSolution) assert.equal(card.figure.candId, (record.previousSolution ?? record.retainedSolution).key);
    if (record.correctionAfter?.set.rows) {
      // These rows keep their identities/tariffs. Only the incorrectly divided
      // illustrative excerpts disappear; the complete original guide remains.
      assert.deepEqual(card.rows.map((row, index) => {
        if (record.correctionAfter.set.rows[index].contextNote !== undefined) return row;
        const { contextNote, ...retained } = row;
        return retained;
      }), record.correctionAfter.set.rows);
      card.rows = record.correctionAfter.set.rows;
    }
    if (record.correctionAfter?.set.stem === null) delete card.stem;
    if (record.correctionAfter?.set.additionalSourceMaterials) {
      assert.equal(card.additionalSourceMaterials, undefined, `${card.id}: existing supplementary source`);
      card.additionalSourceMaterials = record.correctionAfter.set.additionalSourceMaterials;
    }
    card.sourceMaterial = {
      kind: 'source-illustration', label: 'OFFICIAL QUESTION PAGE', title: 'Official question page',
      pages: record.bindingAfter.pages, regions: record.bindingAfter.regions,
      ...(record.bindingAfter.sourceFileid ? { sourceFileid: record.bindingAfter.sourceFileid } : {}),
      attribution: `SEC Construction Studies ${card.year} ${card.level === 'higher' ? 'Higher' : 'Ordinary'} Level examination paper — © State Examinations Commission.`,
      presentationNote: 'Open the exact examination page to use its published chart, table, photograph or diagram.',
    };
    if (record.figureAfter) card.questionFigure = {
      candId: record.figureKey, src: record.figureAfter.src, srcHash: record.figureAfter.md5,
      alt: record.figureAfter.alt, lettersVisible: [], attribution: record.figureAfter.attribution, includesPrompt: true,
    };
    if (record.previousSolution) {
      const solution = record.retainedSolution;
      card.figure = {
        candId: solution.key, src: solution.figure.src, srcHash: solution.figure.md5,
        alt: solution.figure.alt, attribution: solution.figure.attribution,
        solution: true, lettersVisible: [],
      };
    }
    boundaryIds.push(card.id);
  }
  const mixedCredit = JSON.parse(readFileSync('scripts/markbank/authoring/reviews/construction-mixed-credit-20261202.json', 'utf8'));
  assert.equal(mixedCredit.publishedItems, 9);
  assert.deepEqual(mixedCredit.perItemAwards, [0, 1, 3, 4]);
  let sums = [0];
  for (let i = 0; i < 9; i++) sums = [...new Set(sums.flatMap(sum => mixedCredit.perItemAwards.map(award => sum + award)))].sort((a, b) => a - b);
  assert.deepEqual(sums, Array.from({ length: 37 }, (_, i) => i));
  for (const record of mixedCredit.records) {
    const card = expectedRuntime.find(item => item.id === record.cardId);
    const row = card.rows.find(item => item.id === record.rowId);
    assert.equal(row.marks, 36);
    assert.deepEqual(row.permittedMarks, record.beforePermittedMarks);
    assert.deepEqual(record.afterPermittedMarks, sums);
    row.permittedMarks = sums;
  }
}
assert.deepEqual(after, expectedRuntime, 'Served cards differ outside approved corrections and inspected question boundaries');
assert.deepEqual(JSON.parse(readFileSync('components/MarkBank/cards/sizes.json', 'utf8'))[subject], JSON.parse(fromBase('components/MarkBank/cards/sizes.json'))[subject], 'Reviewed subject deck counts changed');

// Refresh only this subject's content fingerprint, after proving every card field above.
// Historical counts, address hashes, paper scope and preservation baselines remain frozen.
const baselinePath = 'scripts/markbank/coverage-baseline.json';
const baselineRaw = readFileSync(baselinePath, 'utf8');
const baseline = JSON.parse(baselineRaw);
const measured = JSON.parse(fromBase(baselinePath));
const digest = createHash('sha256');
for (const level of ['higher', 'ordinary', ...(subject === 'maths' ? ['foundation'] : [])]) {
  digest.update(readFileSync(`components/MarkBank/cards/${subject}/${level}.ts`));
}
const fingerprint = digest.digest('hex').slice(0, 16);
measured[subject].contentHash = baseline[subject].contentHash;
// Main may contain other lanes' independent releases. This subject's historical
// measurements stay frozen; the full card comparison above remains exact.
assert.deepEqual(baseline[subject], measured[subject], 'Reviewed subject historical coverage measurement changed');
const beforeFingerprint = baseline[subject].contentHash;
if (beforeFingerprint !== fingerprint) {
  const needle = `"${subject}": {\n    "count":`;
  const start = baselineRaw.indexOf(`"${subject}": {`);
  assert(start >= 0, needle);
  const index = baselineRaw.indexOf(`"contentHash": "${beforeFingerprint}"`, start);
  assert(index > start);
  const replacement = baselineRaw.slice(0, index) + baselineRaw.slice(index).replace(`"contentHash": "${beforeFingerprint}"`, `"contentHash": "${fingerprint}"`);
  const check = JSON.parse(replacement);
  baseline[subject].contentHash = fingerprint;
  assert.deepEqual(check, baseline);
  writeFileSync(baselinePath, replacement);
}
const result = {
  subject, base: manifest.base, cards: before.length,
  changedIds: after.filter((card, index) => hash(card) !== hash(before[index])).map(card => card.id),
  beforeSha256: hash(before), afterSha256: hash(after),
  authoredBeforeSha256: hash(authoredBefore), authoredAfterSha256: hash(authoredAfter),
  reviewedBoundaryIds: boundaryIds,
  idsOrderMarksAndAllOtherFieldsPreserved: true,
  previousContentHash: JSON.parse(fromBase(baselinePath))[subject].contentHash,
  contentHash: fingerprint,
};
console.log(JSON.stringify(result, null, 2));
if (process.argv[3]) writeFileSync(process.argv[3], JSON.stringify(result, null, 2) + '\n');
