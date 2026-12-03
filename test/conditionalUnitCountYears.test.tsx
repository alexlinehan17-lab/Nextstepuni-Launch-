import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, numericPlacementComplete, selectAllClaims } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { tariffReconciles, type SecQuestionCard } from '../types/markBank';
import { changeConditionalRequirement, conditionalMarksFault, conditionalRequirementId } from '../utils/markBankConditionalMarks.mjs';
import proposals from './fixtures/classicalConditionalHigher2024to2026.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);
const base = CARDS.find(card => card.kind === 'question')!;
const cards = proposals.map(proposal => ({ ...base, ...proposal, kind: 'question' })) as unknown as SecQuestionCard[];
const ownQuality = (card: SecQuestionCard) => card.year === 2025 ? 12 : 10;
const confirm = (card: SecQuestionCard) => Object.fromEntries(card.conditionalMarks!.requirements.map(r => [conditionalRequirementId(r.id), 'yes' as const]));
const award = (criterion: number, marks: number) => fireEvent.click(within(screen.getByRole('region', {
  name: `Marking criterion ${criterion}`,
})).getByRole('button', { name: new RegExp(`^Award ${marks} marks for `) }));

describe('Higher 2024–2026 full-question scoring retains each own source', () => {
  it.each(cards)('$id uses its own quality ceiling and three-unit condition with fixed 80', card => {
    const limit = ownQuality(card);
    expect(tariffReconciles(card)).toBe(true);
    expect(conditionalMarksFault(card)).toBeNull();
    expect(card.rows.map(row => row.marks)).toEqual([15, 15, 15, 15, 20]);
    expect(card.conditionalMarks!.rows[0].maximumWithoutAll).toBe(limit);
    for (const omitted of ['p1', 'p2', 'p3', 'p4']) {
      const claims = { p1: 15, p2: 15, p3: 15, p4: 15, quality: limit, [omitted]: 0 };
      expect(numericPlacementComplete(card, claims)).toBe(true);
      expect(marksClaimed(card, claims)).toBe(45 + limit);
      expect(numericPlacementComplete(card, { ...claims, quality: limit + 1 })).toBe(false);
    }
    const fourSmall = { p1: 3, p2: 3, p3: 3, p4: 3, quality: limit };
    expect(numericPlacementComplete(card, fourSmall)).toBe(false);
    expect(marksClaimed(card, fourSmall)).toBe(limit);
    const all = selectAllClaims(card).claims;
    expect(numericPlacementComplete(card, all)).toBe(false);
    expect(marksClaimed(card, all)).toBe(0);
    expect(numericPlacementComplete(card, { ...confirm(card), ...all })).toBe(true);
    expect(marksClaimed(card, { ...confirm(card), ...all })).toBe(80);
    const zeros = { p1: 0, p2: 0, p3: 0, p4: 0, quality: 0 };
    expect(numericPlacementComplete(card, zeros)).toBe(true);
    expect(numericPlacementComplete(card, {})).toBe(false);
    expect(numericPlacementComplete(card, { ...zeros, p1: 2 })).toBe(false);
  });

  it.each(cards)('$id clears all five awards in either direction and uses its complete part wording', card => {
    const parts = card.questionText!.match(/(?:^|\n)\(a\) (.*?)\n\n\(b\) (.*)$/s)!;
    expect(parts).not.toBeNull();
    for (const [i, requirement] of card.conditionalMarks!.requirements.entries()) {
      expect(requirement.label).toBe(`My answer addresses part (${i === 0 ? 'a' : 'b'}): ${parts[i + 1]}`);
      const complete = { ...confirm(card), p1: 15, p2: 15, p3: 15, p4: 15, quality: 20, unrelated: 1 };
      const incomplete = changeConditionalRequirement(card, complete, requirement.id, false);
      for (const row of card.rows) expect(incomplete).not.toHaveProperty(row.id!);
      expect(incomplete.unrelated).toBe(1);
      const reassessed = { ...incomplete, p1: 15, p2: 15, p3: 15, p4: 0, quality: ownQuality(card) };
      expect(numericPlacementComplete(card, reassessed)).toBe(true);
      const restored = changeConditionalRequirement(card, reassessed, requirement.id, true);
      for (const row of card.rows) expect(restored).not.toHaveProperty(row.id!);
      expect(numericPlacementComplete(card, restored)).toBe(false);
      expect(complete.quality).toBe(20);
    }
  });

  it('retains the source-specific band wording, quotations and choices', () => {
    const [religion, spectacle, civilisation, temple] = cards;
    expect(religion.questionText).toContain('human responsibility, divine will and/or fate');
    expect(spectacle.questionText).toContain('Tacitus, Annals of Imperial Rome');
    expect(spectacle.questionText).toContain('modern Irish society');
    expect(civilisation.questionText).toContain('any of the four strands');
    expect(civilisation.rows[0].contextNote).toContain('13-14 for a well-developed point');
    expect(civilisation.rows[0].contextNote).toContain('3-10 marks for a basic point');
    expect(civilisation.rows[4].contextNote).toContain('18-20: High Quality');
    expect(civilisation.rows[4].contextNote).toContain('1-12: Low Quality');
    expect(civilisation.rows[4].contextNote).toContain('Selects few/no evidence to support their points');
    expect(civilisation.rows[4].contextNote).not.toContain('support of their points');
    expect(temple.questionText).toContain('Parthenon or the Pantheon');
    expect(temple.questionText).toContain('temple described in part (a)');
    expect(temple.rows[4].contextNote).toContain('points are structured and supported');
    expect(temple.rows[4].contextNote).toContain('Selects few/no evidence to support of their points');
    expect(temple.conditionalMarks!.sourceText).toContain('way that it is not counted twice');
  });

  it.each(cards.flatMap(card => [false, true].map(study => ({ card, study }))))('$card.id normal/Study study=$study exposes only the own permitted incomplete marks', ({ card, study }) => {
    const onGrade = vi.fn(), limit = ownQuality(card);
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade}
      onFinish={vi.fn()} onExit={vi.fn()} studyReview={study ? {
        banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: vi.fn(),
      } : undefined} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    expect(screen.getByRole('button', { name: 'Select full marks' })).toBeDisabled();
    const quality = within(screen.getByRole('region', { name: 'Marking criterion 5' }));
    expect(quality.getByRole('button', { name: new RegExp(`^Award ${limit} marks for `) })).toBeInTheDocument();
    expect(quality.queryByRole('button', { name: new RegExp(`^Award ${limit + 1} marks for `) })).not.toBeInTheDocument();
    award(1, 15); award(2, 15); award(3, 15);
    expect(within(screen.getByRole('region', { name: 'Marking criterion 4' })).queryByRole('button', { name: /^Award 3 marks for / })).not.toBeInTheDocument();
    award(4, 0); award(5, limit);
    fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Shaky' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'shaky', marksClaimed: 45 + limit, marksAvailable: 80 });
  });

  it('2025 embedded assessment supports 57, clears on a condition change, then supports full 80', () => {
    const card = cards[2], onAssessment = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={vi.fn()}
      onFinish={vi.fn()} onExit={vi.fn()} embedded={{ onAssessment }} />);
    award(1, 15); award(2, 15); award(3, 15); award(4, 0); award(5, 12);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 57, marksAvailable: 80, assessmentPending: false }));
    const checks = within(screen.getByRole('region', { name: 'Conditions for the published marks' })).getAllByRole('checkbox');
    fireEvent.click(checks[0]); fireEvent.click(checks[1]);
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 0, marksAvailable: 0, assessmentPending: true }));
    fireEvent.click(screen.getByRole('button', { name: 'Select full marks' }));
    expect(onAssessment).toHaveBeenLastCalledWith(expect.objectContaining({ marksClaimed: 80, marksAvailable: 80, assessmentPending: false }));
  });
});
