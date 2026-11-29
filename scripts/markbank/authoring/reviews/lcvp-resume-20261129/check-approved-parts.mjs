// Read-only predicate diagnosis. Does not execute the generator or edit shared code.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { comparableScheme, claimMatches } from '../../../schemeText.mjs';

const root = path.dirname(fileURLToPath(import.meta.url));
const input = path.join(root, 'approved-inputs');
const read = relative => JSON.parse(fs.readFileSync(path.join(input, relative), 'utf8'));
const sha = value => createHash('sha256').update(value).digest('hex');
const builder = fs.readFileSync('scripts/markbank/build-deck.mjs', 'utf8');
const start = builder.indexOf('  if (c.rows.some(row => row.parts && (');
const end = builder.indexOf("  if (t.kind === 'orderedSplit'", start);
if (start < 0 || end < start) throw Error('Parts predicate not found');
const predicate = builder.slice(start, end);
if ((predicate.match(/row\.parts\.length < 2/g) ?? []).length !== 1) throw Error('Parts rule changed; re-read before proceeding');
const current = new Function('c', predicate + '\nreturn null;');
const proposed = new Function('c', predicate.replace('row.parts.length < 2', 'row.parts.length < 1') + '\nreturn null;');
const cards = read('effective-approved-cards.json');
const results = cards.map(c => ({
  id: c.id,
  totalMarks: c.totalMarks,
  currentPartsFault: current(c),
  proposedMinimumOnePartsFault: proposed(c),
  singletonRows: c.rows.filter(r => r.parts?.length === 1).map(r => ({
    id: r.id, partId: r.parts[0].id,
    rowLabel: r.verbatim, partLabel: r.parts[0].verbatim,
    rowMarks: r.marks, partMarks: r.parts[0].marks,
    permittedMarks: r.permittedMarks,
    partPermittedMarks: r.parts[0].permittedMarks,
  })),
}));
const drafts = read('original-builder-diagnosis/proposed-source-labels-4-cards.json');
const sourceClaims = c => {
  const scheme = comparableScheme(fs.readFileSync(`examiner-reports/lcvp/schemes/${c.year}-cl.md`, 'utf8'));
  return c.rows.filter(r => !r.unprinted).map(r => ({
    id: r.id,
    claim: String(r.verbatim).split(/\s[—-]\s/).pop(),
    matches: claimMatches(scheme, String(r.verbatim).split(/\s[—-]\s/).pop()),
  }));
};
const labels = drafts.map(c => {
  const approved = cards.find(a => a.id === c.id);
  if (!approved) throw Error(`No approved input for ${c.id}`);
  return { id: c.id, approvedClaims: sourceClaims(approved), draftClaims: sourceClaims(c) };
});
const report = {
  checkedAt: new Date().toISOString(),
  branchHead: execFileSync('git', ['rev-parse', 'HEAD'], { encoding: 'utf8' }).trim(),
  observedMain: execFileSync('git', ['rev-parse', 'origin/main'], { encoding: 'utf8' }).trim(),
  builderSha256: sha(builder), predicateSha256: sha(predicate),
  typesSha256: sha(fs.readFileSync('types/markBank.ts')),
  scope: 'Current small pure predicate and source-label matching only. No full generator or browser run; no application or shared-code changes.',
  checkedApprovedAsks: cards.length,
  currentInvalidPartsCards: results.filter(r => r.currentPartsFault).length,
  singletonRows: results.reduce((n, r) => n + r.singletonRows.length, 0),
  proposedMinimumOneInvalidPartsCards: results.filter(r => r.proposedMinimumOnePartsFault).length,
  results: results.filter(r => r.currentPartsFault || r.singletonRows.length),
  sourceLabelDraftChecks: labels,
  proposedRuleApplied: false,
  sourceLabelDraftsApplied: false,
  limitations: [
    'Allowing one part requires coordinator ownership, regression checks and current UI review.',
    'Flattening a part changes control labels and claim keys; it is not a neutral data repair.',
    'Live answer-row wording fixes follow the 20 November standing ruling and need the coordinator list review, not another Alex permission request.',
    'The preserved four-card drafts are not the effective approved payloads.',
  ],
};
fs.writeFileSync(path.join(input, 'current-parts-diagnosis.json'), JSON.stringify(report, null, 2) + '\n');
fs.writeFileSync(path.join(input, 'current-parts-predicate.txt'), predicate);
console.log(JSON.stringify({
  approvedAsksChecked: cards.length,
  invalidPartsCards: report.currentInvalidPartsCards,
  singletonRows: report.singletonRows,
  proposedMinimumOneInvalidPartsCards: report.proposedMinimumOneInvalidPartsCards,
  originalLabelFailures: labels.filter(r => r.approvedClaims.some(c => !c.matches)).map(r => r.id),
  draftLabelFailures: labels.filter(r => r.draftClaims.some(c => !c.matches)).map(r => r.id),
}));
