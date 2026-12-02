import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { committedRoute, marksClaimed } from '../components/MarkBank/SessionScreen';
import { stemKeepsPrintedBreaks } from '../components/MarkBank/stemText';
import type { MarkRow, SecQuestionCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);
// Synthetic award contracts; these do not author an examination question.
const cardFor = (steps: number[], patch: Partial<MarkRow> = {}): SecQuestionCard => ({
  id: 'open-answer-fixture', source: 'sec', kind: 'question', subjectId: 'classical-studies', year: 2026,
  level: 'higher', section: 'A', paperFileid: null, topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture',
  questionRef: 'Synthetic task', questionText: 'Give valid answers.', schemeCitation: 'Test fixture',
  totalMarks: steps.reduce((sum, mark) => sum + mark, 0), tariffModel: { kind: 'fixed' },
  rows: [{ id: 'examples', kind: 'anyN', verbatim: 'Illustrative answers', openList: true, marks: steps.reduce((sum, mark) => sum + mark, 0),
    group: { claimMax: steps.length, perOption: steps[0], perOptionSteps: steps, options: ['Example A', 'Example B', 'Example C', 'Example D'] }, ...patch }],
  qa: { gates: [], humanReviewedBy: 'fixture', humanReviewedAt: '2026-12-02' },
});

describe('open illustrative answer groups', () => {
  it.each([[4, 4], [3, 3, 3], [4, 3, 3], [4]])('preserves the published allocation %j for different unlisted answers', (...steps) => {
    const card = cardFor(steps);
    const other = steps.map((_, index) => -index - 1);
    expect(marksClaimed(card, {}, { examples: other })).toBe(card.totalMarks);
    expect(marksClaimed(card, {}, { examples: [-1, -1, -999, 999, 1.5, NaN] })).toBe(steps[0]);
    expect(marksClaimed(card, {}, { examples: [...other, 0, 1, 2, 3] })).toBe(card.totalMarks);
    expect(marksClaimed(card, {}, { examples: [0, ...other] })).toBe(card.totalMarks);
  });

  it('lets a student mix examples and other answers up to the cap, then remove and replace one', () => {
    const card = cardFor([4, 3, 3]); const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Fixture" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: 'Other valid answer 1' }));
    expect(screen.getByText(/You claimed 4 of 10 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Example A' }));
    expect(screen.getByText(/You claimed 7 of 10 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Other valid answer 2' }));
    expect(screen.getByRole('button', { name: 'Other valid answer 3' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Example B' })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'Example A' }));
    fireEvent.click(screen.getByRole('button', { name: 'Other valid answer 3' }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 10, marksAvailable: 10 });
  });

  it.each([{ openList: false }, { exactTermRequired: true }, { group: { claimMax: 1, perOption: 4, options: ['Example A', 'Example B'], optionMarks: [4, 2] } }])('never infers unlisted awards for a restricted list %j', patch => {
    const card = cardFor([4], patch);
    expect(marksClaimed(card, {}, { examples: [-1] })).toBe(0);
    render(<SessionScreen cards={[card]} subjectLabel="Fixture" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.queryByRole('button', { name: 'Other valid answer 1' })).not.toBeInTheDocument();
  });

  it('applies a published response-language reduction to an unlisted answer once', () => {
    const card = { ...cardFor([4]), answerLanguageRule: { otherLanguageMultiplier: 0.5 as const,
      sourceText: 'Synthetic published half-credit rule.', schemePages: [1] } };
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Fixture" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: 'Other valid answer 1' }));
    fireEvent.click(screen.getByRole('checkbox', { name: /Other valid answer 1/ }));
    expect(screen.getByText(/You claimed 2 of 4 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Shaky' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'shaky', marksClaimed: 2, marksAvailable: 4 });
  });

  it('commits an alternative route when its only selected answer is unlisted', () => {
    const card = cardFor([4], { route: 'A' });
    card.rows.push({ ...card.rows[0], id: 'second', route: 'B' });
    expect(committedRoute(card, {}, { examples: [-1] })).toBe('A');
    expect(marksClaimed(card, {}, { examples: [-1], second: [0] })).toBe(4);
  });

  it.each([[9, 8, 8], [10, 10]])('supports open analytical response slots at %j with source-authorized partial marks', (...maximums) => {
    const card = cardFor(maximums);
    card.rows = maximums.map((marks, index) => ({ id: `reason-${index}`, kind: 'criterion', marks,
      verbatim: `Response ${index + 1}`, permittedMarks: Array.from({ length: marks + 1 }, (_, credit) => credit),
      contextNote: 'Synthetic full-range guidance; illustrative examples do not define the response.' }));
    const claims = Object.fromEntries(maximums.map((marks, index) => [`reason-${index}`, marks - 1]));
    expect(marksClaimed(card, claims)).toBe(card.totalMarks - maximums.length);
    expect(marksClaimed(card, Object.fromEntries(maximums.map((marks, index) => [`reason-${index}`, marks])))).toBe(card.totalMarks);
    expect(marksClaimed(card, { 'reason-0': 0 })).toBe(0);
  });

  it('keeps restored Classical headings and paragraphs in the rendered stem', () => {
    const card = { ...cardFor([4]), stem: 'Read Text A.\n\nText A\nFirst paragraph.\n\nSecond paragraph.' };
    render(<SessionScreen cards={[card]} subjectLabel="Fixture" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    const paragraph = [...document.querySelectorAll('p')].find(element => element.textContent?.startsWith('Read Text A.'));
    expect(paragraph?.textContent).toBe(card.stem);
    expect(stemKeepsPrintedBreaks('classical-studies')).toBe(true);
    expect(stemKeepsPrintedBreaks('biology')).toBe(false);
  });
});
