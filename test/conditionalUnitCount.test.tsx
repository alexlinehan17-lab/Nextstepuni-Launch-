import React from 'react';
import { cleanup, fireEvent, render, screen, within, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, numericPlacementComplete, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { tariffReconciles, type SecQuestionCard } from '../types/markBank';
import { changeConditionalRequirement, conditionalMarksFault, conditionalRequirementId } from '../utils/markBankConditionalMarks.mjs';
import proposals from './fixtures/classicalConditionalHigher2023.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);
const base = CARDS.find(card => card.kind === 'question' && card.year === 2023)!;
const cards = proposals.map(proposal => ({ ...base, ...proposal, kind: 'question' })) as unknown as SecQuestionCard[];
const conditional = cards.filter(card => card.conditionalMarks);
const award = (criterion: number, marks: number) => fireEvent.click(within(screen.getByRole('region', {
  name: `Marking criterion ${criterion}`,
})).getByRole('button', { name: new RegExp(`^Award ${marks} marks for `) }));
const confirmed = (card: SecQuestionCard) => Object.fromEntries(card.conditionalMarks!.requirements.map(r => [conditionalRequirementId(r.id), 'yes' as const]));

describe('Higher full-question condition counts credited units, not their aggregate', () => {
  it.each(conditional)('$id keeps all original scalar rows and requires at most three positive awards', card => {
    expect(tariffReconciles(card)).toBe(true);
    expect(conditionalMarksFault(card)).toBeNull();
    expect(card.rows.map(r => r.marks)).toEqual([15, 15, 15, 15, 20]);
    expect(card.rows.every(r => !r.parts)).toBe(true);
    expect(numericPlacementComplete(card, { p1: 3, p2: 3, p3: 3, p4: 3, quality: 10 })).toBe(false);
    // No silent best-three choice or clamping: all ambiguous unit awards are rejected.
    expect(marksClaimed(card, { p1: 3, p2: 3, p3: 3, p4: 3, quality: 10 })).toBe(10);
    const all = selectAllClaims(card).claims;
    expect(numericPlacementComplete(card, all)).toBe(false);
    expect(marksClaimed(card, all)).toBe(0);
    for (const omitted of ['p1', 'p2', 'p3', 'p4']) {
      const claims = { p1: 15, p2: 15, p3: 15, p4: 15, quality: 10, [omitted]: 0 };
      expect(numericPlacementComplete(card, claims)).toBe(true);
      expect(marksClaimed(card, claims)).toBe(55);
      expect(numericPlacementComplete(card, { ...claims, quality: 11 })).toBe(false);
    }
    const zero = { p1: 0, p2: 0, p3: 0, p4: 0, quality: 0 };
    expect(numericPlacementComplete(card, zero)).toBe(true);
    expect(numericPlacementComplete(card, {})).toBe(false);
    expect(marksClaimed(card, zero)).toBe(0);
    expect(numericPlacementComplete(card, { ...zero, p2: 1 })).toBe(false);
    expect(numericPlacementComplete(card, { ...zero, p2: 2 })).toBe(false);
    expect(marksClaimed(card, { ...confirmed(card), ...all })).toBe(80);
    expect(numericPlacementComplete(card, { ...confirmed(card), ...all })).toBe(true);
    const one = { [conditionalRequirementId(card.conditionalMarks!.requirements[0].id)]: 'yes' as const };
    expect(numericPlacementComplete(card, { ...one, p1: 3, p2: 3, p3: 3, p4: 3, quality: 10 })).toBe(false);
  });

  it.each(conditional)('$id clears every affected award when either requirement changes', card => {
    for (const r of card.conditionalMarks!.requirements) {
      const prior = { ...confirmed(card), p1: 15, p2: 15, p3: 15, p4: 15, quality: 20, unrelated: 1 };
      const changed = changeConditionalRequirement(card, prior, r.id, false);
      for (const row of card.rows) expect(changed).not.toHaveProperty(row.id!);
      expect(changed.unrelated).toBe(1);
      const restored = changeConditionalRequirement(card, { ...changed, p1: 15, p2: 0, p3: 15, p4: 15, quality: 10 }, r.id, true);
      for (const row of card.rows) expect(restored).not.toHaveProperty(row.id!);
      expect(numericPlacementComplete(card, restored)).toBe(false);
      expect(prior.p4).toBe(15);
    }
  });

  it('leaves the unconditional Q12 full 80 assessment and choices unchanged', () => {
    const card = cards[0];
    expect(card.conditionalMarks).toBeUndefined();
    expect(marksClaimed(card, selectAllClaims(card).claims)).toBe(80);
    expect(numericPlacementComplete(card, selectAllClaims(card).claims)).toBe(true);
    expect(card.questionText).toContain('any of the four Strands');
  });

  it('uses the two actual Q13 requirements without invented part labels', () => {
    const card = conditional[0];
    expect(card.conditionalMarks!.requirements[0].label).toContain('Temple of Vesta and the Erechtheion');
    expect(card.conditionalMarks!.requirements[1].label).toContain('architectural features of each temple');
    expect(card.conditionalMarks!.requirements.some(r => /part \([ab]\)/.test(r.label))).toBe(false);
    expect(card.rows[0].contextNote).toContain('Source numbering note');
  });

  it.each([
    ['fractional count', (c: SecQuestionCard) => { c.conditionalMarks!.unitGroups![0].maximumPositiveWithoutAll = 2.5; }],
    ['zero count', (c: SecQuestionCard) => { c.conditionalMarks!.unitGroups![0].maximumPositiveWithoutAll = 0; }],
    ['unrestricted count', (c: SecQuestionCard) => { c.conditionalMarks!.unitGroups![0].maximumPositiveWithoutAll = 4; }],
    ['duplicate unit', (c: SecQuestionCard) => { c.conditionalMarks!.unitGroups![0].rowIds[3] = 'p1'; }],
    ['missing unit', (c: SecQuestionCard) => { c.conditionalMarks!.unitGroups![0].rowIds[3] = 'absent'; }],
    ['overlap with quality limit', (c: SecQuestionCard) => { c.conditionalMarks!.unitGroups![0].rowIds[3] = 'quality'; }],
    ['no zero award', (c: SecQuestionCard) => { c.rows[0].permittedMarks = c.rows[0].permittedMarks!.filter(n => n !== 0); }],
    ['no full award', (c: SecQuestionCard) => { c.rows[0].permittedMarks = c.rows[0].permittedMarks!.filter(n => n !== 15); }],
    ['missing guidance', (c: SecQuestionCard) => { c.conditionalMarks!.unitGroups![0].guidanceWithoutAll = ''; }],
    ['empty groups', (c: SecQuestionCard) => { c.conditionalMarks!.unitGroups = []; }],
    ['overlapping groups', (c: SecQuestionCard) => { c.conditionalMarks!.unitGroups!.push(structuredClone(c.conditionalMarks!.unitGroups![0])); }],
  ] as const)('rejects malformed authored unit condition: %s', (_name, mutate) => {
    const card = structuredClone(conditional[0]);
    mutate(card);
    expect(conditionalMarksFault(card)).not.toBeNull();
    expect(tariffReconciles(card)).toBe(false);
  });

  it.each([false, true])('normal/Study study=%s accepts any three units and explains how to change the selection', async study => {
    const card = conditional[1], onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade}
      onFinish={vi.fn()} onExit={vi.fn()} studyReview={study ? {
        banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: vi.fn(),
      } : undefined} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByRole('button', { name: 'Select full marks' })).toBeDisabled();
    award(1, 15); award(3, 15); award(4, 15);
    const second = within(screen.getByRole('region', { name: 'Marking criterion 2' }));
    expect(second.queryByRole('button', { name: /^Award 3 marks for / })).not.toBeInTheDocument();
    await waitFor(() => expect(screen.getByText(/Set another credited unit to 0 before awarding marks here/)).toBeVisible());
    award(2, 0); award(5, 10);
    // Reassign a credited unit without automatic choice or clamping.
    award(1, 0); award(2, 15);
    expect(within(screen.getByRole('region', { name: 'Marking criterion 1' })).queryByRole('button', { name: /^Award 3 marks for / })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Shaky' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'shaky', marksClaimed: 55, marksAvailable: 80 });
  });

  it('embedded assessment clears all five awards at both transitions and distinguishes explicit zero', () => {
    const card = conditional[2], onAssessment = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={vi.fn()}
      onFinish={vi.fn()} onExit={vi.fn()} embedded={{ onAssessment }} />);
    award(1, 15); award(2, 15); award(3, 15); award(4, 0); award(5, 10);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 55, marksAvailable: 80, assessmentPending: false }));
    const checks = within(screen.getByRole('region', { name: 'Conditions for the published marks' })).getAllByRole('checkbox');
    fireEvent.click(checks[0]); fireEvent.click(checks[1]);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 0, marksAvailable: 0, assessmentPending: true }));
    fireEvent.click(screen.getByRole('button', { name: 'Select full marks' }));
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 80, marksAvailable: 80, assessmentPending: false }));
    fireEvent.click(checks[1]);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 0, marksAvailable: 0, assessmentPending: true }));
    for (let i = 1; i <= 5; i++) award(i, 0);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ grade: 'missed', marksClaimed: 0, marksAvailable: 80, assessmentPending: false }));
  });
});
