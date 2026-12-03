import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, numericPlacementComplete, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import { tariffReconciles, type SecQuestionCard } from '../types/markBank';
import { changeConditionalRequirement, conditionalMarksFault, conditionalRequirementId } from '../utils/markBankConditionalMarks.mjs';
import proposal from './fixtures/classicalConditionalAssessment2024.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);

// Own 2024 paper/scheme; only conditional metadata is added to the accepted proposal.
const base = CARDS.find(card => card.kind === 'question' && card.year === 2024)!;
const card = { ...base, ...proposal, kind: 'question' } as unknown as SecQuestionCard;
const both = { [conditionalRequirementId('part-a')]: 'yes', [conditionalRequirementId('part-b')]: 'yes' } as const;
const award = (criterion: number, marks: number) => fireEvent.click(within(screen.getByRole('region', {
  name: `Marking criterion ${criterion}`,
})).getByRole('button', { name: new RegExp(`^Award ${marks} marks for `) }));

describe('2024 Ordinary Q13 uses its own Low Quality band', () => {
  it('retains the complete task, original bands and published 50 marks', () => {
    expect(tariffReconciles(card)).toBe(true);
    expect(conditionalMarksFault(card)).toBeNull();
    expect(card.totalMarks).toBe(50);
    expect(card.rows.map(row => row.marks)).toEqual([30, 20]);
    expect(card.rows[0].contextNote).toContain('1-7 marks for a basic point');
    expect(card.rows[1].contextNote).toContain('1-14 marks: Low Quality');
    expect(card.rows[1].contextNote).toContain('15-20 marks: Good Quality');
    expect(card.conditionalMarks!.requirements.map(item => item.label)).toEqual([
      'My answer addresses part (a): Describe two responsibilities that women had in ancient Greek or Roman funerary practices.',
      'My answer addresses part (b): Explain the importance of funerary practices in ancient Greece or Rome.',
    ]);
    expect(card.conditionalMarks!.sourceText).toContain('not counted twice');
  });

  it.each([{}, { [conditionalRequirementId('part-a')]: 'yes' as const }, { [conditionalRequirementId('part-b')]: 'yes' as const }])(
    'allows deliberate 15+14, rejects stale higher awards and distinguishes blank from zero: %j', claims => {
      expect(numericPlacementComplete(card, claims)).toBe(false);
      expect(numericPlacementComplete(card, { ...claims, development: 15, quality: 14 })).toBe(true);
      expect(marksClaimed(card, { ...claims, development: 15, quality: 14 })).toBe(29);
      expect(numericPlacementComplete(card, { ...claims, development: 15, quality: 15 })).toBe(false);
      expect(numericPlacementComplete(card, { ...claims, development: 16, quality: 14 })).toBe(false);
      expect(marksClaimed(card, { ...claims, development: 30, quality: 20 })).toBe(0);
      const all = selectAllClaims(card);
      expect(numericPlacementComplete(card, { ...claims, ...all.claims })).toBe(false);
      expect(numericPlacementComplete(card, { ...claims, development: 0, quality: 0 })).toBe(true);
      expect(marksClaimed(card, { ...claims, development: 0, quality: 0 })).toBe(0);
    },
  );

  it.each(['part-a', 'part-b'])('requires fresh awards when %s changes in either direction', id => {
    expect(marksClaimed(card, { ...both, development: 30, quality: 20 })).toBe(50);
    const changed = changeConditionalRequirement(card, { ...both, development: 30, quality: 20 }, id, false);
    expect(changed).not.toHaveProperty('development');
    expect(changed).not.toHaveProperty('quality');
    expect(numericPlacementComplete(card, changed)).toBe(false);
    const restored = changeConditionalRequirement(card, { ...changed, development: 15, quality: 14 }, id, true);
    expect(restored).not.toHaveProperty('development');
    expect(restored).not.toHaveProperty('quality');
  });

  it.each([false, true])('normal/Study study=%s saves 29 against the original 50', study => {
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade}
      onFinish={vi.fn()} onExit={vi.fn()}
      studyReview={study ? { banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: vi.fn() } : undefined} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByRole('button', { name: 'Select full marks' })).toBeDisabled();
    expect(screen.queryByRole('button', { name: /^Award 15 marks for Overall/ })).not.toBeInTheDocument();
    award(1, 15); award(2, 14);
    fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Shaky' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'shaky', marksClaimed: 29, marksAvailable: 50 });
  });

  it('embedded assessment clears 29 and 50 when a requirement changes, with no autoaward', () => {
    const onAssessment = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={vi.fn()}
      onFinish={vi.fn()} onExit={vi.fn()} embedded={{ onAssessment }} />);
    const checks = within(screen.getByRole('region', { name: 'Conditions for the published marks' })).getAllByRole('checkbox');
    award(1, 15); award(2, 14);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 29, marksAvailable: 50, assessmentPending: false }));
    fireEvent.click(checks[0]); fireEvent.click(checks[1]);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 0, marksAvailable: 0, assessmentPending: true }));
    fireEvent.click(screen.getByRole('button', { name: 'Select full marks' }));
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 50, marksAvailable: 50, assessmentPending: false }));
    fireEvent.click(checks[1]);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 0, marksAvailable: 0, assessmentPending: true }));
    award(1, 0); award(2, 0);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ grade: 'missed', marksClaimed: 0, marksAvailable: 50, assessmentPending: false }));
  });
});
