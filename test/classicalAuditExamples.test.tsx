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

test('the storytelling task assesses one referenced technique from each text with published partial credit', () => {
  const card = find('clas-2023-hl-q10b');
  expect(card.stem).toContain('Can there be so much anger in the hearts of the heavenly gods?');
  expect(card.stem).toMatch(/Context from part \(a\):\nthe feature of epic poetry found in both Text A and Text B\.$/);
  expect(card.stem).not.toContain('Name the feature');
  expect(card.questionText).toMatch(/Refer to one example from each text\.$/);
  expect(card.rows[0].contextNote).toContain('Two techniques to be referenced, one from each text: 1-3 marks each.');
  expect(card.rows[0].contextNote).toContain('correct term for storytelling technique is not required for full marks.');
  expect(tariffReconciles(card)).toBe(true);
  for (let a = 0; a <= 3; a++) for (let b = 0; b <= 3; b++) {
    expect(marksClaimed(card, { 'r-1:a': a, 'r-1:b': b })).toBe(a + b);
  }
  expect(marksClaimed(card, { 'r-1': 'yes' })).toBe(0);
  expect(marksClaimed(card, { 'r-1:a': 6, 'r-1:b': 3 })).toBe(3);
  const onGrade = vi.fn();
  render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
  fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
  const a = screen.getByRole('group', { name: /^Marks for Text A:/ });
  const b = screen.getByRole('group', { name: /^Marks for Text B:/ });
  expect(within(a).getAllByRole('button')).toHaveLength(4);
  expect(within(b).getAllByRole('button')).toHaveLength(4);
  fireEvent.click(within(a).getByRole('button', { name: /^Award 1 marks/ }));
  fireEvent.click(within(b).getByRole('button', { name: /^Award 3 marks/ }));
  expect(screen.getByText(/You claimed 4 of 6 marks/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
  expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ marksClaimed: 4, marksAvailable: 6 }));
});

test('the Pompey task includes the missing battle context and keeps the analytical answer whole', () => {
  const card = find('clas-2022-ol-t3ivb');
  expect(card.stem).toBe('Context from part (a):\nthe Battle of Pharsalus in 48 BC in which the army of Julius Caesar defeated the army of Pompey.');
  expect(card.stem).not.toContain('Give an account');
  expect(card.rows).toHaveLength(1);
  expect(card.rows[0].verbatim).toMatch(/^Plutarch paints a picture/);
  expect(card.rows[0].verbatim).toMatch(/His leadership was weak and lacking in conviction\.$/);
  expect(card.rows[0].contextNote).toContain('One point. (10.) (10 marks)');
  expect(card.rows[0].contextNote).toContain('full range of marks available');
  expect(tariffReconciles(card)).toBe(true);
  for (let mark = 0; mark <= 10; mark++) expect(marksClaimed(card, { 'r-1': mark })).toBe(mark);
  expect(marksClaimed(card, { 'r-1': 11, 'r-2': 'yes', 'r-3': 'yes', 'r-4': 'yes' })).toBe(0);
  expect(card.sourceMaterial?.sourceFileid).toBe('LC008GLP000EV');
  expect(card.sourceMaterial?.pages).toEqual([3]);
});

test('complete inspected photograph regions exclude neighbouring questions and footer furniture', () => {
  for (const suffix of ['a', 'b', 'c', 'd']) {
    const card = find(`clas-2021-ol-t8ii${suffix}`);
    expect(card.sourceMaterial?.sourceFileid).toBe('LC008GLP004EV');
    expect(card.sourceMaterial?.pages).toEqual([1]);
    expect(card.sourceMaterial?.regions).toEqual([[0.09, 0.575, 0.79, 0.885]]);
  }
  const painting = find('clas-2022-hl-t10ivc');
  expect(painting.questionText).toBe('In your opinion, is Wheeler justified in calling this painting a masterpiece? Give reasons for your answer.');
  expect(painting.sourceMaterial?.sourceFileid).toBe('LC008ALP004EV');
  expect(painting.sourceMaterial?.regions).toEqual([[0.09, 0.09, 0.90, 0.42]]);
  expect(painting.totalMarks).toBe(25);
});

test('the authoring repair preserves identities and refuses source or scoring drift', () => {
  const output = execFileSync('python3', ['-c', `
import copy, json, sys
sys.path.insert(0, 'scripts/markbank/authoring')
from cl_audit_corrections import apply_audit_corrections, REVIEW
rows = json.loads(REVIEW.read_text())['cards']
before = [dict(r['before'], coversAsks=1) for r in rows]
after = [dict(r['after'], coversAsks=1) for r in rows]
assert apply_audit_corrections(before) == after
assert apply_audit_corrections(after) == after
assert before == [dict(r['before'], coversAsks=1) for r in rows]
bad = copy.deepcopy(before)
bad[0]['totalMarks'] = 999
for cards in (before[1:], before + [before[0]], bad):
    try:
        apply_audit_corrections(cards)
    except ValueError:
        continue
    raise AssertionError('Unreviewed input accepted')
print('passed')
`], { encoding: 'utf8' });
  expect(output.trim()).toBe('passed');
});
