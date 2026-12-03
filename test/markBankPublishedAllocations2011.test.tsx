import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, numericPlacementComplete, partClaimId } from '../components/MarkBank/SessionScreen';
import { tariffReconciles, type MarkRow, type SecQuestionCard } from '../types/markBank';
import { isPublishedAllocationRow, publishedAllocationInstruction, publishedAllocationLabel } from '../utils/markBankPublishedAllocations.mjs';
import sourceFixtures from './fixtures/classicalPublishedAllocations2011.json';

afterEach(cleanup);
type RowClaim = Parameters<typeof marksClaimed>[1][string];
const cards = sourceFixtures.map(source => ({ ...source, source: 'sec', kind: 'question',
  paperFileid: source.sourceMaterial.sourceFileid, specVersion: 'reviewed-source-fixture',
  schemeCitation: 'SEC 2011 Higher Classical Studies, Topic 1',
  qa: { gates: [], humanReviewedBy: 'source contract fixture', humanReviewedAt: '2026-12-03' },
})) as unknown as SecQuestionCard[];
const claims = (card: SecQuestionCard, values: RowClaim[]) => Object.fromEntries(values.map((value, i) =>
  [partClaimId(card.rows[0].id, card.rows[0].parts![i].id), value]));
const allocation = (index: number) => screen.getByRole('group', { name: new RegExp(`^Marks for ${publishedAllocationLabel(index)} ·`) });
const choose = (index: number, marks: number) => fireEvent.click(within(allocation(index)).getByRole('button', { name: new RegExp(`^Award ${marks} marks for `) }));

describe.each(cards)('$id published allocations from its own 2011 scheme', card => {
  const row = card.rows[0], maxima = row.parts!.map(part => part.marks);
  it('accepts the exact unparenthesized source and retains every contribution', () => {
    expect(isPublishedAllocationRow(row)).toBe(true);
    expect(tariffReconciles(card)).toBe(true);
    expect(row.verbatim.split('\n')[0]).not.toContain('(');
    expect(maxima.reduce((sum, mark) => sum + mark, 0)).toBe(card.totalMarks);
    expect(publishedAllocationInstruction(row)).toContain(maxima.join(' + '));
    expect(publishedAllocationInstruction(row)).not.toMatch(/Cover all required events|combined treatment/);
    expect(publishedAllocationLabel(maxima.length - 1)).toMatch(/^(?:Second|Third|Fourth) published allocation$/);
  });
  it('rejects a matching sequence in prose, a wrong total, and one or five allocations', () => {
    const patches = [
      { verbatim: `General guidance\n${row.verbatim}` },
      { verbatim: row.verbatim.replace(String(card.totalMarks), String(card.totalMarks + 1)) },
      { verbatim: row.verbatim.replace(maxima.join(', '), `(${maxima.join(', ')}`) },
      ...[1, 5].map(count => ({ parts: Array.from({ length: count }, (_, i) => ({
        id: `allocation-${i + 1}`, marks: 1, verbatim: '1', permittedMarks: [0, 1],
      })), marks: count, permittedMarks: Array.from({ length: count + 1 }, (_, i) => i),
      verbatim: `${count} marks ${Array(count).fill(1).join(',')}.` })),
    ].filter(patch => patch.verbatim !== row.verbatim);
    for (const patch of patches) {
      const changed = { ...row, ...patch } as MarkRow;
      expect(isPublishedAllocationRow(changed)).toBe(false);
      expect(tariffReconciles({ ...card, rows: [changed] })).toBe(false);
    }
  });
  it('scores every valid placement and rejects invalid values or obsolete row claims', () => {
    maxima.forEach((maximum, index) => {
      for (let mark = 0; mark <= maximum; mark++) {
        const values = maxima.map(() => 0); values[index] = mark;
        expect(marksClaimed(card, claims(card, values), {})).toBe(mark);
        expect(numericPlacementComplete(card, claims(card, values))).toBe(true);
      }
    });
    expect(marksClaimed(card, { [row.id]: 'yes', 'response:old': 50 }, {})).toBe(0);
    for (const invalid of [NaN, Infinity, -1, 0.5, card.totalMarks + 1, true, false, 'obsolete']) {
      const bad = claims(card, maxima.map(() => invalid) as RowClaim[]);
      expect(marksClaimed(card, bad, {})).toBe(0);
      expect(numericPlacementComplete(card, bad)).toBe(false);
    }
  });
  it.each([false, true])('preserves pending, zero, partial and full submission, study=%s', study => {
    const placements = [[], [maxima[0]], maxima.map(() => 0), maxima.map(mark => Math.floor(mark / 2)), maxima];
    for (const values of placements) {
      const onGrade = vi.fn(), onFinish = vi.fn();
      render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()}
        studyReview={study ? { banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: vi.fn() } : undefined} />);
      fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
      expect(screen.getByText(row.verbatim, { exact: true, normalizer: value => value })).toBeInTheDocument();
      expect(screen.getByText(publishedAllocationInstruction(row))).toBeInTheDocument();
      expect(screen.queryByText(/Cover all required events/)).not.toBeInTheDocument();
      expect(screen.getAllByRole('group', { name: /^Marks for .* published allocation ·/ })).toHaveLength(maxima.length);
      values.forEach((value, i) => choose(i, value));
      const available = values.length === maxima.length ? card.totalMarks : 0;
      const scored = available ? values.reduce((sum, mark) => sum + mark, 0) : 0;
      if (available) expect(screen.getByText(new RegExp(study ? `${scored} / ${available} self-assessed marks` : `You claimed ${scored} of ${available} marks`))).toBeInTheDocument();
      if (study && !available) expect(screen.getByText('Assessment not finished. You can continue without assessed marks.')).toBeInTheDocument();
      expect(onGrade).not.toHaveBeenCalled();
      fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
      const grade = study ? !available ? 'shaky' : scored === available ? 'got' : scored === 0 ? 'missed' : 'shaky' : 'got';
      const result = { cardId: card.id, grade, marksClaimed: scored, marksAvailable: available };
      expect(onGrade).toHaveBeenCalledExactlyOnceWith(result);
      expect(onFinish).toHaveBeenCalledExactlyOnceWith([result]);
      cleanup();
    }
  });
  it('requires every allocation in embedded assessment, including the fourth when printed', () => {
    const onAssessment = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} embedded={{ onAssessment }} />);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 0, touched: false, assessmentPending: true });
    maxima.slice(0, -1).forEach((value, index) => choose(index, value));
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 0, touched: true, assessmentPending: true });
    choose(maxima.length - 1, maxima.at(-1)!);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: card.totalMarks, marksAvailable: card.totalMarks, assessmentPending: false });
    maxima.forEach((_, index) => choose(index, 0));
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: card.totalMarks, assessmentPending: false });
  });
});
