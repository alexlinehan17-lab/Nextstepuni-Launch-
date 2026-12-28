import { readFileSync } from 'node:fs';
import { expect } from 'vitest';

type ReviewRow = Record<string, unknown>;
const corrections = JSON.parse(readFileSync(
  `${__dirname}/../../scripts/markbank/card-corrections.json`, 'utf8',
)).lcvp as Record<string, { set?: { rows?: ReviewRow[] } }>;

// Historical source audits retain the authored version. Moving shared examples
// above the response controls must leave the controls and prices unchanged.
export function reviewedLcvpRows(source: { id: string; rows: ReviewRow[] }) {
  const rows = corrections[source.id]?.set?.rows;
  if (!rows) return source.rows;
  const controls = (list: ReviewRow[]) => list.map(row => Object.fromEntries(
    Object.entries(row).filter(([key]) => key !== 'contextNote' && key !== 'printedAnswer'),
  ));
  expect(controls(rows), source.id).toEqual(controls(source.rows));
  return rows;
}
