import React from 'react';
import { execFileSync } from 'node:child_process';
import { fireEvent, render, screen, within } from '@testing-library/react';
import { expect, test, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as HIGHER } from '../components/MarkBank/cards/classical-studies/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/classical-studies/ordinary';
import { isPointCard, tariffReconciles } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));

const find = (id: string) => {
  const card = [...HIGHER, ...ORDINARY].find(candidate => candidate.id === id)!;
  if (!isPointCard(card)) throw new Error(`Expected point card ${id}`);
  return card;
};

test.each([
  ['clas-2022-hl-t10ivc', [9, 8, 8]],
  ['clas-2021-ol-t8iid', [10, 10]],
] as const)('%s prices developed responses, never individual indicative examples', (id, allocations) => {
  const card = find(id);
  expect(card.tariffModel.kind).toBe('fixed');
  expect(tariffReconciles(card)).toBe(true);
  expect(card.rows).toHaveLength(1);
  const parts = card.rows[0].parts!;
  expect(parts.map(part => part.marks)).toEqual(allocations);
  expect(card.rows.every(row => row.kind === 'criterion' && !row.group)).toBe(true);
  expect(card.rows[0].contextNote).toContain('points must be individual and substantial.');
  expect(card.rows[0].contextNote).toContain('but which are equally valid.');
  expect(card.rows[0].contextNote).toContain('full range of marks available');
  for (const row of parts) {
    expect(row.permittedMarks).toEqual(Array.from({ length: row.marks! + 1 }, (_, n) => n));
    for (const mark of row.permittedMarks!) expect(marksClaimed(card, { [`${card.rows[0].id}:${row.id}`]: mark })).toBe(mark);
    for (const invalid of [-1, 0.5, row.marks! + 1, NaN, Infinity]) {
      expect(marksClaimed(card, { [`${card.rows[0].id}:${row.id}`]: invalid })).toBe(0);
    }
  }
  // Exhaust every combination, including multiple partial responses and caps.
  for (let a = 0; a <= allocations[0]; a++) for (let b = 0; b <= allocations[1]; b++) {
    for (let c = 0; c <= (allocations[2] ?? 0); c++) {
      const claims = { [`${card.rows[0].id}:${parts[0].id}`]: a, [`${card.rows[0].id}:${parts[1].id}`]: b,
        ...(parts[2] ? { [`${card.rows[0].id}:${parts[2].id}`]: c } : {}) };
      expect(marksClaimed(card, claims)).toBe(a + b + c);
    }
  }
  expect(marksClaimed(card, Object.fromEntries(Array.from({ length: 9 }, (_, i) => [`r-${i + 1}`, 'yes' as const])))).toBe(0);
});

test('both positions on the painting retain complete guidance, without adjacent tasks', () => {
  const card = find('clas-2022-hl-t10ivc');
  const { printedAnswer, contextNote } = card.rows[0];
  const guidance = [contextNote, printedAnswer].join('\n');
  expect(guidance).toMatch(/^\(9, 8, 8\.\) \(25 marks\)/);
  expect(guidance).not.toContain('Three reasons.');
  expect(printedAnswer).toContain('If candidates agree, they might mention');
  expect(printedAnswer).toContain('If candidates disagree, they might argue');
  expect(printedAnswer).toContain('Either stance is fine if it is argued with evidence of observation of the painting.');
  expect(guidance).not.toContain('The wall painting is the Garden of Livia.');
  expect(guidance).not.toContain('A wall is plastered');
  expect(card.rows.slice(1).every(row => !row.contextNote && !row.printedAnswer)).toBe(true);
  expect(card.sourceMaterial?.regions).toEqual([[0.09, 0.09, 0.9, 0.42]]);
});

test('sculpture guidance remains complete and excludes the adjacent statue', () => {
  const card = find('clas-2021-ol-t8iid');
  expect(card.rows[0].contextNote).toMatch(/^\(10, 10\.\) \(20 marks\)/);
  expect(card.rows[0].contextNote).not.toContain('Two points.');
  expect(card.rows[0].printedAnswer).not.toContain('Two points.');
  expect(card.rows[0].printedAnswer).toContain('The figures of the leopards/panthers are very stylised rather than naturalistic.');
  expect(card.rows[0].contextNote).not.toContain('Either Zeus or Poseidon.');
  expect(card.rows[0].printedAnswer).not.toContain('Either Zeus or Poseidon.');
  expect(card.sourceMaterial?.regions).toEqual([[0.09, 0.575, 0.79, 0.885]]);
});

test('Crito separates its published message and explanation within one complete task', () => {
  const card = find('clas-2024-ol-q8c');
  expect(card.totalMarks).toBe(12);
  expect(card.stem).toBeUndefined();
  expect(card.rows.map(row => row.permittedMarks)).toEqual([[0, 2], Array.from({ length: 11 }, (_, n) => n)]);
  expect(card.rows[1].contextNote).toBe('1-5: very basic/basic (general); 6-10: partial/full (specific points, quality of analysis/ use of examples from text)');
  for (const message of [0, 2]) for (let explanation = 0; explanation <= 10; explanation++) {
    expect(marksClaimed(card, { 'key-message': message, explanation })).toBe(message + explanation);
  }
  expect(marksClaimed(card, { 'key-message': 1, explanation: 11, 'r-1': 'yes' })).toBe(0);
  expect(tariffReconciles(card)).toBe(true);
  const onGrade = vi.fn();
  render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
  fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
  const message = screen.getByRole('group', { name: 'Marks for Key message' });
  const explanation = screen.getByRole('group', { name: 'Marks for Explanation' });
  expect(within(message).getAllByRole('button')).toHaveLength(2);
  expect(within(explanation).getAllByRole('button')).toHaveLength(11);
  fireEvent.click(within(message).getByRole('button', { name: /^Award 2 marks/ }));
  fireEvent.click(within(explanation).getByRole('button', { name: /^Award 6 marks/ }));
  expect(screen.getByText(/You claimed 8 of 12 marks/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ marksClaimed: 8, marksAvailable: 12 }));
});

test('the analytical overlay refuses unrelated or incomplete card drift and retains generator metadata', () => {
  const result = execFileSync('python3', ['-c', `
import copy,json,sys
sys.path.insert(0,'scripts/markbank/authoring')
from cl_analytical_scoring import REVIEW,restore_analytical_scoring
records=json.loads(REVIEW.read_text())['records']
before=[dict(r['before'],coversAsks=1) for r in records]
after=[dict(r['after'],coversAsks=1) for r in records]
assert restore_analytical_scoring(before)==after
assert restore_analytical_scoring(after)==after
bad=copy.deepcopy(before);bad[0]['questionText']='Unreviewed prompt'
score=copy.deepcopy(before);score[1]['totalMarks']=99
for rows in (before[1:],before+[before[0]],bad,score):
 try: restore_analytical_scoring(rows)
 except ValueError: continue
 raise AssertionError('Unreviewed input accepted')
print('passed')
`], { encoding: 'utf8' });
  expect(result.trim()).toBe('passed');
});
