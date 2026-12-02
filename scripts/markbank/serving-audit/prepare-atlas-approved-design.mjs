import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';

// CI-only overlay: the approved design is never merged into the release branch.
const [approvedPath, outputPath] = process.argv.slice(2);
assert.ok(approvedPath && outputPath);
const source = process.cwd(), approved = resolve(approvedPath);
const designCommit = '901ec6850a14a0dfa882ef6b58613720b5a9186f';
const subjects = ['accounting', 'agricultural-science', 'french', 'irish', 'maths'];
const git = (cwd, ...args) => execFileSync('git', args, { cwd, encoding: 'utf8' }).trim();
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
assert.equal(git(approved, 'rev-parse', 'HEAD'), designCommit);
assert.equal(git(approved, 'status', '--porcelain'), '');

// Each selected subject's entire authored runtime tree is unchanged in the
// approved frame. A separate loader capture checks complete computed objects.
const cardTrees = {};
for (const subject of subjects) {
  const path = `components/MarkBank/cards/${subject}`;
  cardTrees[subject] = git(source, 'rev-parse', `HEAD:${path}`);
  assert.equal(git(approved, 'rev-parse', `HEAD:${path}`), cardTrees[subject], path);
}
const modelPath = 'components/PaperTrail/atlasModel.ts';
assert.deepEqual(await readFile(resolve(source, modelPath)), await readFile(resolve(approved, modelPath)));

const copied = {};
for (const path of [
  ...subjects.map(subject => `data/atlasModel/${subject}.json`),
  'test/fixtures/atlasCoveredParentRows.json',
  'test/fixtures/atlasCoveredParentNavigation.json',
  'scripts/markbank/serving-audit/verify-atlas-parents-browser.mjs',
]) {
  const target = resolve(approved, path);
  await mkdir(dirname(target), { recursive: true });
  await copyFile(resolve(source, path), target);
  copied[path] = hash(await readFile(target));
}

const componentPath = 'components/PaperTrail/VaultQuestionCard.tsx';
const cssPath = 'components/PaperTrail/atlas.css';
const beforeComponent = await readFile(resolve(approved, componentPath), 'utf8');
const beforeCss = await readFile(resolve(approved, cssPath), 'utf8');
assert.equal(hash(beforeComponent), 'c6f0eefa402181b41adde88801ad9f52650cf1c2f249a3b1efea8d76e40f69a8');
assert.equal(hash(beforeCss), 'c32ffd7174c070e989b40a33026aa84297faf1b4184fb18b660959618593d17e');
const needle = '<span className="ta-parts-text">';
assert.equal(beforeComponent.split(needle).length, 2);
const component = beforeComponent.replace(needle, '<span data-testid="atlas-part-question" className="ta-parts-text">');
const oldRow = '.ta-parts-row { display: flex; align-items: baseline; gap: var(--space-3); }';
assert.equal(beforeCss.split(oldRow).length, 2);
const css = beforeCss.replace(oldRow,
  '.ta-parts-row { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; align-items: baseline; gap: var(--space-3); }') + `
/* Same responsive row repair as the release, expressed through approved tokens. */
@media (max-width: 639px) {
  .ta-parts-row { grid-template-columns: minmax(0, 1fr) auto; row-gap: var(--space-1); }
  .ta-parts-ref { min-width: 0; }
  .ta-parts-text { grid-column: 1 / -1; grid-row: 2; }
  .ta-parts-marks { grid-column: 2; grid-row: 1; }
}
`;
await writeFile(resolve(approved, componentPath), component);
await writeFile(resolve(approved, cssPath), css);
const changedTracked = git(approved, 'diff', '--name-only').split('\n').filter(Boolean).sort();
const expectedTracked = [...subjects.map(subject => `data/atlasModel/${subject}.json`), componentPath, cssPath].sort();
assert.deepEqual(changedTracked, expectedTracked, 'Only five exact models and the bounded row adaptation change tracked design files');
const report = {
  at: new Date().toISOString(), sourceHead: git(source, 'rev-parse', 'HEAD'), approvedDesign: designCommit,
  cardTrees, copied, unchangedModelResolver: hash(await readFile(resolve(approved, modelPath))),
  changedTracked, componentBefore: hash(beforeComponent), componentAfter: hash(component),
  cssBefore: hash(beforeCss), cssAfter: hash(css),
  adaptation: 'One test selector and equivalent responsive grid; all design typography, colors, spacing tokens, in-place links, artwork, shell and Mark Bank frame retained.',
  neverMergeDesign: true, visualAccepted: false,
};
await mkdir(dirname(resolve(outputPath)), { recursive: true });
await writeFile(outputPath, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ approvedDesign: designCommit, sourceHead: report.sourceHead, subjects: subjects.length, changedTracked }));
