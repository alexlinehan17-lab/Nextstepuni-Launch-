import assert from 'node:assert/strict';
import { applyOwnQuestionPractice } from './apply-own-question-practice.mjs';
import { assertClassicalHeadingScope } from './approved-source-scope.mjs';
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
const sourceHead = git(source, 'rev-parse', 'HEAD');
assert.equal(git(approved, 'rev-parse', 'HEAD'), designCommit);
assert.equal(git(approved, 'status', '--porcelain'), '');

// Freeze the design, not its historical card data. Reviewed repairs can change
// complete objects without changing the deck's count (Agricultural Science506).
// Copy the selected current runtime modules with their models below; the next
// loader capture must still prove complete object/order/route parity.
const cardTrees = {}, approvedCardTrees = {};
for (const subject of subjects) {
  const path = `components/MarkBank/cards/${subject}`;
  cardTrees[subject] = git(source, 'rev-parse', `${sourceHead}:${path}`);
  approvedCardTrees[subject] = git(approved, 'rev-parse', `HEAD:${path}`);
}
const selectedCardFiles = git(source, 'ls-tree', '-r', '--name-only', sourceHead, '--',
  ...subjects.map(subject => `components/MarkBank/cards/${subject}`)).split('\n').filter(Boolean);
const modelPath = 'components/PaperTrail/atlasModel.ts';
assert.deepEqual(await readFile(resolve(source, modelPath)), await readFile(resolve(approved, modelPath)));

// The pinned design predates the reviewed Classical additions. Transplant
// exact generated outputs and their existing assets; never synthesize cards
// or edit generated counts. Only the reviewed subjects are accepted below.
const classicalFiles = git(source, 'ls-tree', '-r', '--name-only', 'HEAD', '--',
  'components/MarkBank/cards/classical-studies', 'public/exam-figures/classical-studies').split('\n').filter(Boolean);
const registryPath = 'data/examTopics/registry.ts';
const headingsPath = 'data/atlasModel/headings.json';
// The lazy model stores topic indices into the eager heading manifest. Both
// that manifest and the Atlas registry must accompany the exact current data.
assertClassicalHeadingScope(
  await readFile(resolve(approved, registryPath), 'utf8'),
  await readFile(resolve(source, registryPath), 'utf8'),
  JSON.parse(await readFile(resolve(approved, headingsPath), 'utf8')),
  JSON.parse(await readFile(resolve(source, headingsPath), 'utf8')),
);
const additionalData = [...selectedCardFiles, ...classicalFiles, 'data/atlasModel/classical-studies.json',
  'components/MarkBank/cards/sizes.json', registryPath, headingsPath];
const trackedData = new Set(git(approved, 'ls-tree', '-r', '--name-only', 'HEAD', '--', ...additionalData).split('\n'));
const expectedDataChanges = additionalData.filter(path => trackedData.has(path)
  && git(approved, 'rev-parse', `HEAD:${path}`) !== git(source, 'rev-parse', `HEAD:${path}`));
const copied = {}, copiedGitBlobs = {};
const copyPaths = [
  ...additionalData,
  ...subjects.map(subject => `data/atlasModel/${subject}.json`),
  'test/fixtures/atlasCoveredParentRows.json',
  'test/fixtures/atlasCoveredParentNavigation.json',
  'scripts/markbank/serving-audit/verify-atlas-parents-browser.mjs',
  'scripts/markbank/serving-audit/verify-own-question-practice-browser.mjs',
  'test/fixtures/atlasOwnQuestionPractice.json',
];
// Reject a dirty generated module instead of attaching a commit's provenance
// to uncommitted bytes. Check the whole input set before altering the overlay.
for (const path of copyPaths) {
  copiedGitBlobs[path] = git(source, 'rev-parse', `${sourceHead}:${path}`);
  assert.equal(git(source, 'hash-object', path), copiedGitBlobs[path], `Source file must match its committed bytes: ${path}`);
}
for (const path of copyPaths) {
  const target = resolve(approved, path);
  await mkdir(dirname(target), { recursive: true });
  await copyFile(resolve(source, path), target);
  assert.equal(git(approved, 'hash-object', path), copiedGitBlobs[path], `Copied file must match the source commit: ${path}`);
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
const component = applyOwnQuestionPractice(beforeComponent.replace(needle, '<span data-testid="atlas-part-question" className="ta-parts-text">'), await readFile(resolve(source, componentPath), 'utf8'));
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
// Preserve the actual linked year when React repeats effect setup. Carry
// only the same bounded behavior repair through the unchanged design frame.
const focusPath = 'components/PaperTrail/ReviseByTopic.tsx';
const beforeFocus = await readFile(resolve(approved, focusPath), 'utf8');
assert.equal(hash(beforeFocus), '0a106e5dfbb23e9f728a25f93615fb03c34ce107cbe115ce60de339a0183ad9c');
const focusBlock = /  \/\/ A new topic starts with fresh level \+ year filters\.[\s\S]*?(?=  \/\/ Reset the topic search)/;
const originalFocus = beforeFocus.match(focusBlock)?.[0];
const repairedFocus = (await readFile(resolve(source, focusPath), 'utf8')).match(focusBlock)?.[0];
assert.ok(originalFocus && repairedFocus && originalFocus !== repairedFocus);
assert.ok(repairedFocus.includes('if (filterScope.current === scope) return;'));
const focus = beforeFocus.replace(originalFocus, repairedFocus);
await writeFile(resolve(approved, focusPath), focus);

const changedTracked = git(approved, 'diff', '--name-only').split('\n').filter(Boolean).sort();
const expectedTracked = [...subjects.map(subject => `data/atlasModel/${subject}.json`), ...expectedDataChanges, componentPath, cssPath, focusPath].sort();
assert.deepEqual(changedTracked, expectedTracked, 'Only exact reviewed data, the bounded Practice/row adaptation and identical focus repair change tracked files');
assert.equal(git(source, 'rev-parse', 'HEAD'), sourceHead, 'Source commit must stay fixed throughout preparation');
const report = {
  at: new Date().toISOString(), sourceHead, approvedDesign: designCommit,
  cardTrees, approvedCardTrees, copied, copiedGitBlobs, exactCurrentClassicalTree: git(source, 'rev-parse', `${sourceHead}:components/MarkBank/cards/classical-studies`), unchangedModelResolver: hash(await readFile(resolve(approved, modelPath))),
  changedTracked, componentBefore: hash(beforeComponent), componentAfter: hash(component),
  cssBefore: hash(beforeCss), cssAfter: hash(css), focusBefore: hash(beforeFocus), focusAfter: hash(focus),
  adaptation: 'One test selector, equivalent responsive grid and identical idempotent topic filter setup and exact own-card Practice action; all design typography, colors, spacing tokens, in-place links, artwork, shell and Mark Bank frame retained.',
  neverMergeDesign: true, visualAccepted: false,
};
await mkdir(dirname(resolve(outputPath)), { recursive: true });
await writeFile(outputPath, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ approvedDesign: designCommit, sourceHead: report.sourceHead, subjects: subjects.length, changedTracked }));
