import { readFileSync } from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/mandarin-chinese/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/mandarin-chinese/ordinary';
import { marksClaimed } from '../components/MarkBank/SessionScreen';
import { isPointCard } from '../types/markBank';

const card = (id: string) => {
  const found = [...HIGHER, ...ORDINARY].find(c => c.id === id);
  if (!found || !isPointCard(found)) throw new Error(`Missing point card: ${id}`);
  return found;
};

describe('Mandarin published reading awards', () => {
  it('keeps the existing 245 cards in their released order after source repairs', () => {
    const root = path.resolve(__dirname, '../scripts/markbank/authoring');
    const ids: string[] = JSON.parse(readFileSync(path.join(root, 'man_specs/released-order.json'), 'utf8'));
    const authored: { id: string }[] = JSON.parse(readFileSync(path.join(root, '../authored/mandarin-chinese.json'), 'utf8'));
    const known = new Set(ids);
    expect(ids).toHaveLength(245);
    expect(authored.filter(c => known.has(c.id)).map(c => c.id)).toEqual(ids);
  });

  it('scores the zoo activity menu independently of the day and Chinese location', () => {
    const c = card('man-2023-hl-a-2-b');
    expect(c.rows.map(r => r.verbatim)).toEqual(['Wednesday', 'The answers the scheme accepts', '游乐场']);
    expect(c.rows[0].contextNote).not.toContain('Answer any three');
    expect(c.rows[1].contextNote).toContain('(Answer any three, 2 marks each)');
    expect(marksClaimed(c, { 'r-1': 'yes', 'r-3': 'yes' })).toBe(4);
    expect(marksClaimed(c, {}, { 'r-2': [0, 1] })).toBe(4);
    expect(marksClaimed(c, { 'r-1': 'yes', 'r-3': 'yes' }, { 'r-2': [0, 1, 2, 3] })).toBe(10);
  });

  it('awards each distinct body part once and caps the answer at three', () => {
    const c = card('man-2024-hl-a-2-c');
    expect(c.rows[0].group?.options).toEqual(['eyes', 'ears', 'hands', 'feet (paws)']);
    expect(marksClaimed(c, {}, { 'r-1': [0] })).toBe(1);
    expect(marksClaimed(c, {}, { 'r-1': [0, 0, 1] })).toBe(2);
    expect(marksClaimed(c, {}, { 'r-1': [0, 1, 2, 3] })).toBe(3);
  });

  it('allows the published one-mark partial award on each zoo price', () => {
    const c = card('man-2023-hl-a-2-c');
    expect(marksClaimed(c, { 'r-1': 1, 'r-2': 2, 'r-3': 1 })).toBe(4);
    expect(marksClaimed(c, { 'r-1': 3, 'r-2': -1, 'r-3': 0.5 })).toBe(0);
    expect(marksClaimed(c, { 'r-1': 2, 'r-2': 2, 'r-3': 2 })).toBe(6);
  });

  it('awards all four character structures separately', () => {
    const c = card('man-2023-ol-a-3-f');
    expect(c.totalMarks).toBe(4);
    expect(c.rows.map(r => r.verbatim)).toEqual([
      'Half enclosed structure', 'Single structure', 'Left‐to‐right structure', 'Top‐bottom structure',
    ]);
    for (const row of c.rows) expect(marksClaimed(c, { [row.id]: 'yes' })).toBe(1);
    expect(marksClaimed(c, Object.fromEntries(c.rows.map(r => [r.id, 'yes' as const])))).toBe(4);
  });

  it.each([2023, 2024, 2025, 2026])('gives each printed matching word one mark in %i', year => {
    const c = card(`man-${year}-ol-a-1`);
    expect(c.rows).toHaveLength(8);
    expect(c.taskGroups?.map(g => g.marks)).toEqual(Array(8).fill(1));
    for (const row of c.rows) expect(marksClaimed(c, { [row.id]: 'yes' })).toBe(1);
    expect(marksClaimed(c, Object.fromEntries(c.rows.map(r => [r.id, 'yes' as const])))).toBe(8);
  });
});
