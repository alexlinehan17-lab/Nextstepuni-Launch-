import { readFileSync } from 'node:fs';
import { expect } from 'vitest';

type ReviewRow = Record<string, unknown>;
interface Placement { answer: string | [number, number]; note?: string }
const corrections = JSON.parse(readFileSync(
  `${__dirname}/../../scripts/markbank/card-corrections.json`, 'utf8',
)).lcvp as Record<string, { set?: { rows?: ReviewRow[] } }>;
const { reviews } = JSON.parse(readFileSync(
  `${__dirname}/../../scripts/markbank/printed-answers/lcvp.json`, 'utf8',
)) as { reviews: Record<string, { rows: Record<string, Placement> }> };

const words = (value: string) => value.replace(/[\s|➢•]/gu, '');
const controls = (list: ReviewRow[]) => list.map(row => Object.fromEntries(
  Object.entries(row).filter(([key]) => key !== 'contextNote' && key !== 'printedAnswer'),
));

// The earlier reviews keep answers in the marking notes. Check every answer
// against the reviewed row, allowing line breaks and printed list markers.
export function reviewedLcvpRows(source: { id: string; rows: ReviewRow[] }) {
  const rows = corrections[source.id]?.set?.rows ?? source.rows;
  const placements = reviews[source.id]?.rows;
  const expected = rows.map(row => {
    const change = placements?.[String(row.id)];
    if (!change) return row;
    const { contextNote, ...original } = row;
    const text = String(contextNote);
    const { answer, note } = change;
    const printedAnswer = typeof answer === 'string' ? answer : text.slice(...answer);
    expect(words(printedAnswer), source.id).not.toBe('');
    expect(words(text), source.id).toContain(words(printedAnswer));
    return { ...original, printedAnswer, ...(note ? { contextNote: note } : {}) };
  });
  expect(controls(expected), source.id).toEqual(controls(source.rows));
  return expected;
}
