import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { relative, resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { build } from 'esbuild';

const root = process.cwd();
const reviewed = 'b6866d4b2d95e44e4ca028f0527583318727cd2e';
const beforeFixes = '08a85f916420d1e4b6c7c9588e29c1e9cc0623de';
const subjects = ['japanese', 'agricultural-science', 'german'];
const hash = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');
const at = (ref, path) => execFileSync('git', ['show', `${ref}:${path}`], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
async function cards(ref) {
  const entry = subjects.flatMap((subject, s) => ['higher', 'ordinary'].map((level, l) =>
    `import { CARDS as c${s}${l} } from './components/MarkBank/cards/${subject}/${level}';`)).join('\n')
    + '\nexport const cards = [' + subjects.map((_, s) => `[...c${s}0,...c${s}1]`).join(',') + '];';
  const output = await build({ stdin: { contents: entry, resolveDir: root, loader: 'ts' },
    bundle: true, write: false, platform: 'node', format: 'cjs', logLevel: 'silent',
    plugins: ref ? [{ name: 'reviewed-git-sources', setup(builder) {
      builder.onLoad({ filter: /\.(?:ts|tsx|json)$/ }, args => {
        const path = relative(root, args.path);
        assert(!path.startsWith('..') && !path.includes('node_modules'), path);
        return { contents: at(ref, path), loader: path.endsWith('.json') ? 'json' : path.endsWith('.tsx') ? 'tsx' : 'ts', resolveDir: resolve(args.path, '..') };
      });
    } }] : [] });
  const module = { exports: {} };
  runInNewContext(output.outputFiles[0].text, { module, exports: module.exports, console, structuredClone });
  return JSON.parse(JSON.stringify(module.exports.cards));
}
const old = await cards(beforeFixes);
const accepted = await cards(reviewed);
const current = await cards();
const expected = structuredClone(old);
const japanese = expected[0].find(card => card.id === 'ja-2011-ol-3b-1').rows[4];
const oldSuffix = ' — Source discrepancy: scheme labels で as d, but the paper labels it b and has no d option. Preserve the answer text で and both literal labels.';
assert(japanese.contextNote.endsWith(oldSuffix));
japanese.contextNote = japanese.contextNote.slice(0, -oldSuffix.length) + ' — The scheme prints this answer as d. で; on the paper で is option b, and there is no option d.';
const agriculture = expected[1].find(card => card.id === 'agsci-2025-hl-q1a').rows[0];
assert(agriculture.contextNote.startsWith('Two bulls photographed side by side.'));
delete agriculture.contextNote;
const german = expected[2].find(card => card.id === 'de-2014-ol-at-b').rubric.criteria[0].guidance;
assert.equal(german[1], 'Ich bin ... Jahre alt. Ich komme aus Irland.');
german[1] = 'Ich heiβe .... Ich bin ... Jahre alt. Ich komme aus Irland.';
assert.deepEqual(accepted, expected, 'Original PR changes fields beyond the three source-reviewed corrections');
const boundaries = JSON.parse(readFileSync('scripts/markbank/authoring/reviews/three-faults-reader-20261201/source-reader-boundaries.json')).fixes;
const withBoundaries = structuredClone(accepted);
for (const fix of boundaries) {
  const card = withBoundaries.flat().find(item => item.id === fix.id);
  assert.deepEqual(card.sourceMaterial, fix.runtimeBefore, `${fix.id}: original reader binding`);
  card.sourceMaterial = fix.runtimeAfter;
}
const breedsReview = JSON.parse(readFileSync('scripts/markbank/authoring/reviews/agricultural-science-q1a-boundary-20261201/review.json'));
const breeds = withBoundaries[1].find(card => card.id === breedsReview.cardId);
assert.equal(breeds.kind, 'diagram');
assert.deepEqual(breeds.rows, breedsReview.correctionBefore.set.rows);
assert.equal(breeds.figure.candId, 'agricultural-science-2025-HL-paper-p03-art');
assert.deepEqual(breeds.labelKey, [
  { letter: 'A', meaning: 'Aberdeen Angus', askedInThisQuestion: true },
  { letter: 'B', meaning: 'Hereford', askedInThisQuestion: true },
]);
assert.deepEqual(breeds.sourceMaterial.pages, breedsReview.bindingBefore.pages);
assert.equal(breeds.sourceMaterial.regions, undefined);
breeds.kind = 'question';
breeds.rows = breedsReview.correctionAfter.set.rows;
breeds.sourceMaterial.regions = breedsReview.bindingAfter.regions;
delete breeds.figure;
delete breeds.labelKey;
breeds.questionFigure = {
  candId: breedsReview.figureKey, src: breedsReview.figureAfter.src,
  srcHash: breedsReview.figureAfter.md5, alt: breedsReview.figureAfter.alt,
  lettersVisible: [], attribution: breedsReview.figureAfter.attribution, includesPrompt: true,
};
assert.deepEqual(current, withBoundaries, 'Regeneration changes fields beyond the reviewed wording, two reader bindings and inspected Agricultural Science crop/5+1 tariff');
for (const path of ['scripts/markbank/authored/german.json', 'scripts/markbank/authoring/reviews/japanese-2011-ol.json']) {
  const original = JSON.parse(at(reviewed, path));
  for (const fix of boundaries) {
    const card = (Array.isArray(original) ? original : original.cards).find(item => item.id === fix.id);
    if (!card) continue;
    assert.deepEqual(card.sourceMaterial, fix.authoredBefore, `${fix.id}: original authored binding`);
    card.sourceMaterial = fix.authoredAfter;
  }
  assert.deepEqual(JSON.parse(readFileSync(path)), original, `Authored record changed beyond the two source bindings: ${path}`);
}
const sizesPath = 'components/MarkBank/cards/sizes.json';
const sizesBefore = JSON.parse(at(reviewed, sizesPath)), sizesAfter = JSON.parse(readFileSync(sizesPath));
for (const subject of subjects) assert.deepEqual(sizesAfter[subject], sizesBefore[subject], `${subject} deck count changed`);

// Only refresh content fingerprints after the complete runtime and authored
// comparisons above. Every historical measurement remains frozen.
const baselinePath = 'scripts/markbank/coverage-baseline.json';
let baselineRaw = readFileSync(baselinePath, 'utf8');
const baselineBefore = JSON.parse(at(reviewed, baselinePath));
const baselineAfter = JSON.parse(baselineRaw);
const fingerprints = {};
// Main's coverage contract also hashes the Japanese saved-card aliases. They
// are unchanged by this release and must participate in the same file order.
const aliasesPath = 'components/MarkBank/cards/japanese/aliases.json';
assert.equal(readFileSync(aliasesPath, 'utf8'), at('9982663b9905af3d594f9a719f0e83c4ca95fff0', aliasesPath), 'Japanese aliases changed');
for (const subject of subjects) {
  const measured = structuredClone(baselineBefore[subject]);
  measured.contentHash = baselineAfter[subject].contentHash;
  assert.deepEqual(baselineAfter[subject], measured, `${subject}: historical coverage changed`);
  const digest = createHash('sha256');
  for (const name of ['higher.ts', 'ordinary.ts', 'common.ts', ...(subject === 'japanese' ? ['reviewed.ts', 'reviewed.json', 'aliases.json'] : [])]) {
    const path = `components/MarkBank/cards/${subject}/${name}`;
    if (existsSync(path)) digest.update(readFileSync(path));
  }
  const fingerprint = digest.digest('hex').slice(0, 16);
  fingerprints[subject] = fingerprint;
  const oldFingerprint = baselineAfter[subject].contentHash;
  if (oldFingerprint === fingerprint) continue;
  const start = baselineRaw.indexOf(`"${subject}": {`);
  const index = baselineRaw.indexOf(`"contentHash": "${oldFingerprint}"`, start);
  assert(start >= 0 && index > start);
  baselineRaw = baselineRaw.slice(0, index) + baselineRaw.slice(index).replace(`"contentHash": "${oldFingerprint}"`, `"contentHash": "${fingerprint}"`);
  baselineAfter[subject].contentHash = fingerprint;
}
assert.deepEqual(JSON.parse(baselineRaw), baselineAfter, 'Unrelated baseline changes');
writeFileSync(baselinePath, baselineRaw);
const proof = { reviewedHead: reviewed, originalBase: beforeFixes, idsOrderMarksAndAllOtherFieldsPreserved: true,
  reviewedReaderBindingIds: [...boundaries.map(fix => fix.id), breedsReview.cardId],
  reviewedScoringAndFigureIds: [breedsReview.cardId], fingerprints,
  subjects: subjects.map((subject, i) => ({ subject, count: current[i].length, beforeSha256: hash(old[i]), afterSha256: hash(current[i]),
    changedIds: current[i].filter((card, j) => hash(card) !== hash(old[i][j])).map(card => card.id) })) };
console.log(JSON.stringify(proof, null, 2));
writeFileSync(process.argv[2], JSON.stringify(proof, null, 2) + '\n');
