import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { committedRoute, marksClaimed, numericPlacementComplete, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import acceptedClassical from './fixtures/numericAssessmentClassical2023.json';
import { tariffReconciles, type MarkRow, type SecQuestionCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);

// Exact accepted authored repair from Classical's source-reviewed 28-card packet.
// Kept as a fixture until that independent subject release reaches main.
const liveClassical = CARDS.find(c => c.id === 'clas-2023-hl-q10b');
if (!liveClassical || liveClassical.kind !== 'question') throw new Error('Missing Classical question fixture');
// JSON imports widen the reviewed four-coordinate region tuples to number[].
const classical = { ...liveClassical, ...acceptedClassical } as unknown as SecQuestionCard;
if (!tariffReconciles(classical)) throw new Error('Classical fixture does not reconcile with its published tariff');
const scalar: MarkRow = { id: 'quality', kind: 'criterion', verbatim: 'Response quality', marks: 4, permittedMarks: [0, 2, 4] };
const synthetic = (rows: MarkRow[], totalMarks = 4): SecQuestionCard => ({
  ...classical, id: 'numeric-completeness-fixture', questionText: 'Synthetic response.',
  stem: undefined, sourceMaterial: undefined, rows, totalMarks,
});
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
const awardComponents = (awards: number[]) => {
  const groups = screen.getAllByRole('group', { name: /^Marks for / });
  for (const [index, mark] of awards.entries()) {
    fireEvent.click(within(groups[index]).getByRole('button', { name: new RegExp(`^Award ${mark} marks for `) }));
  }
};

describe('numeric assessment completeness in normal and Study sessions', () => {
  it.each([
    { key: 'untouched', awards: [] as number[], got: 0, available: 0 },
    { key: 'only-first-component', awards: [1], got: 0, available: 0 },
    { key: 'both-deliberate-zero', awards: [0, 0], got: 0, available: 6 },
    { key: 'both-assessed-partial', awards: [1, 2], got: 3, available: 6 },
  ].flatMap(c => [false, true].map(study => ({ ...c, study }))))('$key study=$study does not invent unassessed marks', ({ awards, got, available, study }) => {
    const card = classical;
    const onGrade = vi.fn();
    const onFinish = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade}
      onFinish={onFinish} onExit={vi.fn()}
      studyReview={study ? { banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: vi.fn() } : undefined} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const groups = screen.getAllByRole('group', { name: /^Marks for / });
    expect(groups).toHaveLength(2);
    for (const [index, mark] of awards.entries()) {
      fireEvent.click(within(groups[index]).getByRole('button', { name: new RegExp(`^Award ${mark} marks for `) }));
    }
    fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
    const grade = study ? available === 0 ? 'shaky' : got === 0 ? 'missed' : 'shaky' : 'got';
    const result = { cardId: card.id, grade, marksClaimed: got, marksAvailable: available };
    expect(onGrade).toHaveBeenCalledExactlyOnceWith(result);
    expect(onFinish).toHaveBeenCalledExactlyOnceWith([result]);
  });
});

describe('numeric assessment callbacks', () => {
  it.each([
    { awards: [] as number[], got: 0, available: 0, touched: false, grade: 'shaky' },
    { awards: [1], got: 0, available: 0, touched: true, grade: 'shaky' },
    { awards: [0, 0], got: 0, available: 6, touched: true, grade: 'missed' },
    { awards: [1, 2], got: 3, available: 6, touched: true, grade: 'shaky' },
  ])('embedded awards=$awards report only a complete assessment', ({ awards, got, available, touched, grade }) => {
    const onAssessment = vi.fn();
    render(<SessionScreen cards={[classical]} subjectLabel="Classical Studies" onGrade={vi.fn()}
      onFinish={vi.fn()} onExit={vi.fn()} embedded={{ onAssessment }} />);
    if (awards.length) awardComponents(awards);
    expect(onAssessment).toHaveBeenLastCalledWith({
      cardId: classical.id, grade, marksClaimed: got, marksAvailable: available, touched, assessmentPending: available === 0,
    });
  });

  it.each(['Got it', 'Shaky', 'Missed it'])('an incomplete scalar assessment preserves the manual %s grade', label => {
    const onGrade = vi.fn();
    const card = synthetic([scalar, { ...scalar, id: 'second', verbatim: 'Second response' }], 8);
    render(<SessionScreen cards={[card]} subjectLabel="Mark Bank" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal();
    fireEvent.click(screen.getByRole('button', { name: 'Award 2 marks for Response quality' }));
    expect(screen.getByText(/Your assessment is not finished/)).toBeInTheDocument();
    for (const name of ['Got it', 'Shaky', 'Missed it']) {
      expect(screen.getByRole('button', { name })).not.toHaveAttribute('data-suggested');
    }
    fireEvent.click(screen.getByRole('button', { name: label }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({
      cardId: card.id, grade: label === 'Got it' ? 'got' : label === 'Shaky' ? 'shaky' : 'missed',
      marksClaimed: 0, marksAvailable: 0,
    });
  });
});

describe('published numeric boundaries and alternatives', () => {
  it('requires an explicit published scalar award; zero is a complete assessment', () => {
    const card = synthetic([scalar]);
    expect(numericPlacementComplete(card, {})).toBe(false);
    for (const quality of ['no', 'synonym', 1, NaN, Infinity] as const) {
      expect(numericPlacementComplete(card, { quality })).toBe(false);
    }
    for (const quality of [0, 2, 4, 'yes'] as const) {
      expect(numericPlacementComplete(card, { quality })).toBe(true);
    }
  });

  it('keeps unchecked points and bounded choices scored once all numeric parts are assessed', () => {
    const card = synthetic([
      scalar,
      { id: 'point', kind: 'point', verbatim: 'Named feature', marks: 2 },
      { id: 'choices', kind: 'anyN', verbatim: 'Any two', marks: null,
        group: { claimMax: 2, perOption: 1, options: ['First', 'Second', 'Third'] } },
    ], 8);
    expect(numericPlacementComplete(card, {})).toBe(false);
    expect(numericPlacementComplete(card, { quality: 0 })).toBe(true);
    expect(marksClaimed(card, { quality: 2 }, { choices: [0] })).toBe(3);
    const all = selectAllClaims(card);
    expect(numericPlacementComplete(card, all.claims, all.picks)).toBe(true);
    expect(marksClaimed(card, all.claims, all.picks)).toBe(8);
    expect(numericPlacementComplete(synthetic(card.rows.slice(1)), {})).toBe(true);
  });

  it('requires the question bonus as well as each independent numeric row', () => {
    const card: SecQuestionCard = { ...synthetic([scalar], 6), questionBonus: {
      id: 'bonus', kind: 'criterion', verbatim: 'Overall quality', contextNote: 'Test fixture', marks: 2, permittedMarks: [0, 1, 2],
    } };
    expect(numericPlacementComplete(card, { quality: 4 })).toBe(false);
    expect(numericPlacementComplete(card, { quality: 4, bonus: 0 })).toBe(true);
  });

  it('does not require a disabled dependent control, but requires it when enabled', () => {
    const card = synthetic([
      { id: 'point', kind: 'point', verbatim: 'Named feature', marks: 2 },
      { ...scalar, dependsOn: 'point' },
    ], 6);
    expect(numericPlacementComplete(card, {})).toBe(true);
    expect(numericPlacementComplete(card, { point: 'yes' })).toBe(false);
    expect(numericPlacementComplete(card, { point: 'yes', quality: 0 })).toBe(true);
  });

  it('does not add numeric completeness rules to an unpriced question-total response', () => {
    expect(numericPlacementComplete({ ...synthetic([scalar]), tariffModel: { kind: 'questionTotal' } }, {})).toBe(true);
  });

  it('counts only the chosen numeric route and still accepts a fully assessed zero route', () => {
    const card = synthetic([
      { ...scalar, id: 'a', route: 'a' },
      { ...scalar, id: 'b', route: 'b' },
    ]);
    expect(numericPlacementComplete(card, {})).toBe(false);
    expect(numericPlacementComplete(card, { b: 2 })).toBe(true);
    expect(numericPlacementComplete(card, { b: 0 })).toBe(true);
    expect(marksClaimed(card, { b: 2 })).toBe(2);
    const checkboxAlternative = synthetic([card.rows[0], { id: 'b', route: 'b', kind: 'point', verbatim: 'Complete alternative', marks: 4 }]);
    expect(numericPlacementComplete(checkboxAlternative, { b: 'yes' })).toBe(true);
  });

  it('positive components commit their route; explicit zero releases it even after Select all', () => {
    const row: MarkRow = { ...classical.rows[0], id: 'a', route: 'a' };
    const card = synthetic([row, { ...scalar, id: 'b', route: 'b', verbatim: 'Alternative response', marks: 6, permittedMarks: [0, 3, 6] }], 6);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Mark Bank" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal();
    awardComponents([1]);
    expect(screen.getByRole('button', { name: 'Award 3 marks for Alternative response' })).toBeDisabled();
    awardComponents([0, 0]);
    expect(screen.getByRole('button', { name: 'Award 3 marks for Alternative response' })).toBeEnabled();
    fireEvent.click(screen.getByRole('button', { name: 'Award 3 marks for Alternative response' }));
    fireEvent.click(screen.getByRole('button', { name: 'Shaky' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'shaky', marksClaimed: 3, marksAvailable: 6 });
    const all = selectAllClaims(card, 'a');
    const zeros = { ...all.claims, 'a:a': 0, 'a:b': 0 };
    expect(committedRoute(card, zeros)).toBe(null);
    expect(numericPlacementComplete(card, zeros)).toBe(true);
  });
});
