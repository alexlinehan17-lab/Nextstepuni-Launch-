import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { resolve, join } from 'node:path';

// Run only in the disposable compiler worktree, never against authored production inputs.
const compiler = resolve(process.argv[2]);
assert.equal(compiler, '/Users/alexlinehan/Nextstepuni-MarkBank-Conditional-Compiler-20261203');
const input = join(compiler, 'scripts/markbank/authored/classical-studies.json');
const original = readFileSync(input);
const cards = JSON.parse(original);
assert.equal(cards.length, 696);
const target = cards.find(card => card.conditionalMarks?.unitGroups);
assert.ok(target);
copyFileSync('utils/markBankConditionalMarks.mjs', join(compiler, 'utils/markBankConditionalMarks.mjs'));
copyFileSync('scripts/markbank/build-deck.mjs', join(compiler, 'scripts/markbank/build-deck.mjs'));
const results = [];
const experiments = [
  ['unpublished-source', card => { card.conditionalMarks.sourceText = 'This deliberately invented condition is absent from the source.'; }, /conditional marks: published condition is not found/],
  ['invalid-unit-count', card => { card.conditionalMarks.unitGroups[0].maximumPositiveWithoutAll = 4; }, /lower positive unit count/],
  ['duplicate-unit', card => { card.conditionalMarks.unitGroups[0].rowIds[3] = 'p1'; }, /distinct scalar criteria/],
];
function build(label) {
  const result = spawnSync(process.execPath, ['scripts/markbank/build-deck.mjs', 'scripts/markbank/authored/classical-studies.json'], {
    cwd: compiler, encoding: 'utf8', maxBuffer: 8 * 1024 * 1024, stdio: ['ignore', 'pipe', 'pipe'],
  });
  const output = (result.stdout || '') + (result.stderr || '');
  const log = `/tmp/markbank-conditional-unit-count-compiler-${label}-20261203.log`;
  writeFileSync(log, output);
  assert.equal(result.status, 0, output);
  return { output, log };
}
try {
  for (const [label, mutate, reason] of experiments) {
    const changed = structuredClone(cards);
    mutate(changed.find(card => card.id === target.id));
    writeFileSync(input, JSON.stringify(changed, null, 2) + '\n');
    const { output, log } = build(label);
    assert.match(output, /built 695 cards, dropped 1/);
    assert.match(output, reason);
    const generated = readFileSync(join(compiler, 'components/MarkBank/cards/classical-studies/higher.ts'), 'utf8');
    assert.ok(!generated.includes(`id: "${target.id}"`));
    results.push({ label, rejectedCard: target.id, built: 695, dropped: 1, log });
  }
} finally {
  writeFileSync(input, original);
  const { output, log } = build('restored-valid');
  assert.match(output, /built 696 cards, dropped 0/);
  results.push({ label: 'restored-valid', built: 696, dropped: 0, log });
}
const hash = path => createHash('sha256').update(readFileSync(path)).digest('hex');
const receipt = { at: new Date().toISOString(), scope: 'Disposable compiler experiment, not production authoring',
  helperSha256: hash('utils/markBankConditionalMarks.mjs'), builderSha256: hash('scripts/markbank/build-deck.mjs'), results };
writeFileSync('scripts/markbank/audit-20261130/conditional-unit-count-20261203/compiler-rejections.json', JSON.stringify(receipt, null, 2) + '\n');
console.log(JSON.stringify(receipt));
