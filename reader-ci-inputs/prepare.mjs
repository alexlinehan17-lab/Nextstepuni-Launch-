import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import assert from 'node:assert/strict';
import { dirname } from 'node:path';
const manifest = JSON.parse(readFileSync('reader-ci-inputs/manifest.json', 'utf8'));
const batch = manifest.batches[process.env.READER_BATCH];
assert.ok(batch?.head && batch.cases.length && batch.ready, 'Only final generated inputs may be reviewed');
execFileSync('git', ['fetch', '--no-tags', '--depth=1', 'origin', batch.head], { stdio: 'inherit' });
const paths = [...new Set(batch.cases.map(item => item.subjectId))].flatMap(subject => [`components/MarkBank/cards/${subject}/`, `public/exam-figures/${subject}/`]);
if (process.env.READER_BATCH === 'maths') paths.push('components/MarkBank/MathematicsScalePanel.tsx', 'types/markBank.ts');
const files = execFileSync('git', ['ls-tree', '-r', '--name-only', batch.head, '--', ...paths], { encoding: 'utf8' }).trim().split('\n');
assert.ok(files.length);
for (const path of files) {
  const data = execFileSync('git', ['show', `${batch.head}:${path}`], { maxBuffer: 64 * 1024 * 1024 });
  mkdirSync(dirname(path), { recursive: true }); writeFileSync(path, data);
}
if (process.env.READER_BATCH === 'applied') {
  const path = 'components/MarkBank/AppliedMathematicsRubricPanel.tsx';
  const source = execFileSync('git', ['show', `${batch.head}:${path}`], { encoding: 'utf8' });
  const frame = readFileSync(path, 'utf8')
    .replace("import { MarkTick } from './ClaimRows';\n", '')
    .replace(' className="mb-mark-btn"', '')
    .replace('{hasCredit && credit === mark && <MarkTick />}', '');
  assert.equal(frame, source, 'Approved Applied frame must differ only in its existing button class/tick');
}
if (batch.sharedStatePatch) {
  const path = 'components/MarkBank/SessionScreen.tsx';
  const source = execFileSync('git', ['show', `${batch.head}:${path}`], { encoding: 'utf8' });
  const frame = readFileSync(path, 'utf8');
  for (const snippet of [
    "const raw = partClaims?.[part.id];",
    "const selected = raw === 'yes' ? part.marks : typeof raw === 'number' && part.permittedMarks.includes(raw) ? raw : undefined;",
    "const selected = claim === 'yes' ? row.marks ?? 0 : typeof claim === 'number' && row.permittedMarks.includes(claim) ? claim : undefined;",
    "return raw === 'yes' || (typeof raw === 'number' && part.permittedMarks.includes(raw));",
    '`${row.marks}m available`',
  ]) {
    assert.ok(source.replace(/\s+/g, ' ').includes(snippet), `Release lacks audited selection logic: ${snippet}`);
    assert.ok(frame.replace(/\s+/g, ' ').includes(snippet), `Approved frame lacks audited selection logic: ${snippet}`);
  }
}
writeFileSync('reader-ci-inputs/prepared.json', JSON.stringify({ batch: process.env.READER_BATCH, head: batch.head, files, sharedStatePatch: batch.sharedStatePatch }, null, 2));
