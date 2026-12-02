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
writeFileSync('reader-ci-inputs/prepared.json', JSON.stringify({ batch: process.env.READER_BATCH, head: batch.head, files }, null, 2));
