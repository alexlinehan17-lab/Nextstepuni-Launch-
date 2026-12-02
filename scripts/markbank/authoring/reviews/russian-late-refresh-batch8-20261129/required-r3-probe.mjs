// Run through tools/heavy.sh. A failing result is an outstanding requirement,
// never a successful exception or a whole-subject completion check.
import { buildSync } from 'esbuild';
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { execFileSync } from 'node:child_process';

const root = process.cwd();
const scratch = resolve(root, 'tmp/russian-release');
mkdirSync(scratch, { recursive: true });
const bundle = resolve(scratch, 'required-r3-runtime.cjs');
buildSync({
  stdin: {
    contents: "export { isConfidenceReviewCard, isNoSchemeCard, isUnpricedSectionCard } from './types/markBank'; export { REVIEWED_CARDS } from './components/MarkBank/cards/russian/reviewed';",
    resolveDir: root,
    loader: 'ts',
  },
  bundle: true, platform: 'node', format: 'cjs', outfile: bundle,
});
const { REVIEWED_CARDS, isConfidenceReviewCard, isNoSchemeCard, isUnpricedSectionCard } = createRequire(import.meta.url)(bundle);
const ids = ['ru-2012-hl-c1-2-ii', 'ru-2011-ol-ir1-i'];
const checks = ids.map(id => {
  const card = REVIEWED_CARDS.find(c => c.id === id);
  if (!card) throw new Error(`Missing approved card ${id}`);
  const actual = {
    totalMarks: card.totalMarks,
    confidenceOnly: isConfidenceReviewCard(card),
    noScheme: isNoSchemeCard(card),
    unpricedSection: isUnpricedSectionCard(card),
  };
  return { id, expected: { totalMarks: 6, confidenceOnly: false, noScheme: false, unpricedSection: false },
    actual, passes: actual.totalMarks === 6 && !actual.confidenceOnly && !actual.noScheme && !actual.unpricedSection };
});
const result = {
  at: new Date().toISOString(),
  head: execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(),
  requirement: 'PLAN R3/R4: approved whole-question totals are assessed numerically, without a confidence-only hold.',
  scope: 'Actual shared predicate on two source-approved six-mark cards. Numeric interaction and saving must also be verified after the shared fix.',
  checks,
  passed: checks.every(c => c.passes),
};
writeFileSync(new URL('./required-r3-result.json', import.meta.url), JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result, null, 2));
process.exitCode = result.passed ? 0 : 1;
