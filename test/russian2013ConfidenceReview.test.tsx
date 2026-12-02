import { readFileSync } from 'node:fs';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, showsRowMarks } from '../components/MarkBank/SessionScreen';
import { REVIEWED_CARDS } from '../components/MarkBank/cards/russian/reviewed';
import { isRubricCard } from '../types/markBank';
// Large review JSON is read at run time, not imported, so the test typecheck stays within its heap.
const sources = JSON.parse(readFileSync(`${__dirname}/../scripts/markbank/authoring/russian-reviewed-sources.json`, 'utf8'));

const sourceCard = () => {
  const card = REVIEWED_CARDS.find(card => card.id === 'ru-2013-hl-ca1');
  if (!card || isRubricCard(card)) throw new Error('Missing approved cultural task');
  return card;
};
afterEach(cleanup);

describe('Russian 2013 cultural source conflict', () => {
  it('retains the complete original choice and source conflict with the approved eight-mark criterion', () => {
    const card = sourceCard();
    expect(card.questionText).toContain('Select two');
    expect(card.questionText).toContain('give two details');
    for (const option of ['церковь', 'Третьяковская галерея', 'Санкт-Петербург']) expect(card.questionText).toContain(option);
    expect(card.tariffModel).toEqual({ kind: 'fixed' });
    expect(card.totalMarks).toBe(8);
    expect(card.rows).toHaveLength(1);
    expect(card.rows[0]).toMatchObject({ kind: 'criterion', unprinted: true, marks: 8,
      verbatim: 'The scheme prints no answer for this part.', permittedMarks: [0, 1, 2, 3, 4, 5, 6, 7, 8] });
    expect(card.rows[0].contextNote).toContain('Assign 1 mark for each relevant detail 2 х 2 = 4');
    expect(card.rows[0].contextNote).toContain('the conflict remains unresolved in the source');
    expect(card.rows[0].contextNote).toContain('without inferring marks per detail');
    expect(card.answerLanguageRule).toBeUndefined();
    expect(showsRowMarks(card)).toBe(true);
    expect(marksClaimed(card, {}, {})).toBe(0);
    expect(marksClaimed(card, { 'published-guidance': 'yes' }, {})).toBe(8);
    expect(marksClaimed(card, { 'published-guidance': 5 }, {})).toBe(5);
    expect(marksClaimed(card, { 'published-guidance': 8 }, {})).toBe(8);
    expect(marksClaimed(card, { 'published-guidance': 9 }, {})).toBe(0);
  });

  it('binds the original cultural identity to its own question and scheme page', () => {
    const card = sourceCard();
    expect(card.questionRef).toBe('2013 HL Section CA1');
    expect(card.sourceMaterial?.pages).toEqual([5]);
    expect(sources.find(record => record.id === card.id)).toMatchObject({
      questionRef: '2013 HL Section CA1', questionPages: [5], paperPages: [5], schemePages: [5], component: '000',
    });
  });

  it('shows the conflict and Irish allowance while recording a whole-response score out of eight', async () => {
    const onGrade = vi.fn();
    render(<SessionScreen cards={[sourceCard()]} subjectLabel="Russian" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    await waitFor(() => expect(screen.getByText(/Source discrepancy: the original question paper prints 8 marks/)).toBeVisible());
    expect(screen.getByText(/The English paper column allows English or Russian; the Irish column and the scheme also allow Irish/)).toBeVisible();
    expect(screen.getAllByText(/Assign 1 mark for each relevant detail/)[0]).toBeVisible();
    expect(screen.getByText('The scheme prints no answer for this part.')).toBeVisible();
    expect(screen.getAllByRole('button', { name: /^Award \d+ marks for The scheme prints no answer for this part\.$/ })).toHaveLength(9);
    expect(screen.queryByRole('checkbox', { name: /another language/ })).not.toBeInTheDocument();
    const five = screen.getByRole('button', { name: 'Award 5 marks for The scheme prints no answer for this part.' });
    fireEvent.click(five);
    expect(five).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledWith(expect.objectContaining({ cardId: 'ru-2013-hl-ca1', grade: 'got', marksClaimed: 5, marksAvailable: 8 }));
  });
});
