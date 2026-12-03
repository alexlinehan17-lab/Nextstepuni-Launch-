import React from 'react';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { expect, test, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as HIGHER } from '../components/MarkBank/cards/classical-studies/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/classical-studies/ordinary';
import { isPointCard, tariffReconciles } from '../types/markBank';
vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
const find = (id: string) => {
  const card = [...HIGHER, ...ORDINARY].find(c => c.id === `clas-${id}`)!;
  if (!isPointCard(card)) throw new Error(id);
  expect(tariffReconciles(card)).toBe(true);
  return card;
};

test('optional sketch guidance is not an extra answer, while the period retains its published date', () => {
  const card = find('2021-ol-t8iib');
  expect(card.rows).toHaveLength(1);
  expect(card.rows[0].contextNote).toBe('(Sketch can be used here.)');
  expect(marksClaimed(card, { pediment: 'yes' })).toBe(10);
  expect(marksClaimed(card, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(0);
  expect(find('2021-ol-t8iic').rows[0].verbatim).toContain('C.660-580 BC.');
});

test.each([['2023-hl-q9a', 2], ['2025-hl-q3a', 1]] as const)('%s prices the two names independently', (id, marks) => {
  const card = find(id);
  expect(card.rows.map(r => r.marks)).toEqual([marks, marks]);
  expect(marksClaimed(card, { speaker: 'yes' })).toBe(marks);
  expect(marksClaimed(card, { addressee: 'yes' })).toBe(marks);
  expect(marksClaimed(card, { speaker: 'yes', addressee: 'yes' })).toBe(2 * marks);
  expect(marksClaimed(card, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(0);
});

test('2023 invocation accepts the explicitly printed alternative and retains only two marks', () => {
  const card = find('2023-hl-q10a');
  expect(card.rows[0].accepts).toEqual(['in medias res']);
  expect(card.rows[0].contextNote).toContain('also accepted for full marks');
  expect(card.rows).toHaveLength(1);
  expect(marksClaimed(card, { 'r-1': 'yes' })).toBe(2);
});

test('2023 Ordinary emotion and both required phrases carry the published 4+3+3', () => {
  const card = find('2023-ol-q9a');
  expect(card.totalMarks).toBe(10);
  expect(card.rows[1].parts!.map(p => p.permittedMarks)).toEqual([[0, 3], [0, 3]]);
  for (const emotion of [false, true]) for (const a of [0, 3]) for (const b of [0, 3]) {
    expect(marksClaimed(card, { ...(emotion ? { emotion: 'yes' as const } : {}), 'phrases:text-a': a, 'phrases:text-b': b })).toBe((emotion ? 4 : 0) + a + b);
  }
  expect(marksClaimed(card, { 'r-1': 'yes', 'phrases:text-a': 1, 'phrases:text-b': 2 })).toBe(0);
});

test('2023 Ordinary hero opinion and explanation can earn partial credit independently', () => {
  const card = find('2023-ol-q9c');
  expect(card.totalMarks).toBe(13);
  for (let explanation = 0; explanation <= 12; explanation++) {
    expect(marksClaimed(card, { explanation })).toBe(explanation);
    expect(marksClaimed(card, { opinion: 'yes', explanation })).toBe(explanation + 1);
  }
  expect(card.rows[1].contextNote).toContain('Partial: 7-10');
});

test.each([
  ['2025-hl-q4b', [0, 4, 6, 8]],
  ['2025-hl-q6b', [0, 1, 4, 6, 8]],
  ['2025-hl-q11aii', [0, 1, 5, 10, 15]],
  ['2025-ol-q10d', [0, 5, 10]],
] as const)('%s keeps precisely the published sparse awards', (id, allowed) => {
  const card = find(id), row = card.rows[0];
  expect(row.permittedMarks).toEqual(allowed);
  for (let mark = 0; mark <= card.totalMarks + 1; mark++) {
    expect(marksClaimed(card, { [row.id]: mark })).toBe((allowed as readonly number[]).includes(mark) ? mark : 0);
  }
  expect(marksClaimed(card, { 'r-1': 'yes', 'r-2': 'yes' })).toBe(0);
  // Existing bulk selection represents full credit with "yes" on the NEW key.
  // Only the discarded fragment keys must be ignored.
  expect(marksClaimed(card, { [row.id]: 'yes', 'r-1': 'yes' })).toBe(card.totalMarks);
});

test('2025 characteristics retain two complete 1–5 ranges rather than ten all-or-nothing marks', () => {
  const card = find('2025-hl-q8a');
  expect(card.rows[0].parts!.map(p => p.permittedMarks)).toEqual([[0,1,2,3,4,5], [0,1,2,3,4,5]]);
  for (let a = 0; a <= 5; a++) for (let b = 0; b <= 5; b++) {
    expect(marksClaimed(card, { 'characteristics:characteristic-1': a, 'characteristics:characteristic-2': b })).toBe(a + b);
  }
});

test('complete bands replace fragment ticks and exclude neighbouring section text', () => {
  const epic = find('2023-hl-q10c');
  expect(epic.rows).toHaveLength(1);
  expect(epic.rows[0].contextNote).toContain('11-12: Full explanation.');
  expect(epic.rows[0].contextNote).toContain('5-7: A reference to a relevant event');
  expect(JSON.stringify(epic.rows)).not.toContain('SECTION B');
  expect(marksClaimed(epic, { 'epic-explanation': 7, 'r-5': 'yes' })).toBe(7);
  const horace = find('2025-hl-q11ai');
  const guide = horace.rows[0].contextNote!;
  for (const band of ['22-25 Excellent/ Comprehensive', '19-21 Very Good / Full', '13-18 Good / Partial', '7-12 Basic', '1-6 Very Basic']) expect(guide).toContain(band);
  expect(guide).toContain('Two valid phrases/ sentences identified, excellent analysis');
  expect(guide).toContain('One valid phrase/ sentence identified, no analysis');
  expect(marksClaimed(horace, { 'horace-descriptors': 18, 'r-1': 'yes' })).toBe(18);
  expect(find('2025-hl-q6a').rows[0].contextNote).toContain('Or attempt at discussion, some development, supported by both');
  expect(JSON.stringify(find('2024-ol-q7b').rows)).not.toContain('"verbatim":"Aeneid)"');
});

test('yes/no-only modern entertainment earns one mark through the actual control', () => {
  const onGrade = vi.fn();
  render(<SessionScreen cards={[find('2025-hl-q6b')]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
  fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
  const group = screen.getByRole('group', { name: 'Marks for One developed point for full marks.' });
  expect(within(group).getAllByRole('button')).toHaveLength(5);
  fireEvent.click(within(group).getByRole('button', { name: /^Award 1 mark/ }));
  expect(screen.getByText(/You claimed 1 of 8 marks/)).toBeInTheDocument();
  expect(onGrade).not.toHaveBeenCalled();
});
