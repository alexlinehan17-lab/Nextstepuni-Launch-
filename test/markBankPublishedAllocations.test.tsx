import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, partClaimId } from '../components/MarkBank/SessionScreen';
import { tariffReconciles, type MarkRow, type SecQuestionCard } from '../types/markBank';
import { isPublishedAllocationRow, publishedAllocationLabel } from '../utils/markBankPublishedAllocations.mjs';
import { comparableScheme, claimMatches } from '../scripts/markbank/schemeText.mjs';
vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);
const range = (max: number) => Array.from({ length: max + 1 }, (_, index) => index);
// Reviewed SEC2010 Higher, Topic1(ii)(a): a complete account covering allfive
// events, including the original combined-treatment and unequal-detail rules.
const guidance = "35 marks.  (12,12,11) \n \n \nThe events in which Alcibiades played an important role are: \n \n His determined support for the Sicilian expedition and for his own \nleadership of it.  This brought him into conflict with Nicias \n The mutilation of the Hermae and the suspicion that fell upon him \n\n His defection to Sparta after a short spell in command in Sicily \n The help he gave the Spartans \n His role in the events leading up to and during the Oligarchic Coup \n \nCandidates should cover all of these though not necessarily at equal length or in \nequal detail.  Nor need they be given completely separate treatment as the second, \nthird and fourth items flow one from the other.  Only a general knowledge of the \nOligarchic Coup is required. \n \n";
const row: MarkRow = { id: 'account', kind: 'criterion', marks: 35, verbatim: guidance,
  permittedMarks: range(35), publishedAllocations: true,
  parts: [12, 12, 11].map((marks, index) => ({ id: `allocation-${index + 1}`, verbatim: String(marks), marks, permittedMarks: range(marks) })) };
const card: SecQuestionCard = { id: 'complete-account-contract', source: 'sec', kind: 'question',
  subjectId: 'classical-studies', year: 2010, level: 'higher', section: 'A', paperFileid: null,
  topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture', questionRef: 'Topic1(ii)(a)',
  questionText: "Give an account of the part played by Alcibiades, the Athenian statesman and general, in the Peloponnesian War.", schemeCitation: 'SEC2010 Higher scheme, Topic1(ii)(a)',
  totalMarks: 35, tariffModel: { kind: 'fixed' }, rows: [row],
  qa: { gates: [], humanReviewedBy: 'reviewed source contract fixture', humanReviewedAt: '2026-12-02' } };
const claims = (values: number[]) => Object.fromEntries(values.map((value, i) => [partClaimId(row.id, row.parts![i].id), value]));
const reveal = () => {
  const onGrade = vi.fn();
  render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
  fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
  return onGrade;
};
const allocation = (index: number) => screen.getByRole('group', { name: new RegExp(`^Marks for ${publishedAllocationLabel(index)} ·`) });
const choose = (index: number, marks: number) => fireEvent.click(within(allocation(index)).getByRole('button', { name: new RegExp(`^Award ${marks} marks for `) }));

describe('complete account with published allocations', () => {
  it('retains the complete original guidance and the three printed maxima', () => {
    expect(isPublishedAllocationRow(row)).toBe(true);
    expect(tariffReconciles(card)).toBe(true);
    expect(claimMatches(comparableScheme(guidance), row.verbatim)).toBe(true);
    expect(claimMatches(comparableScheme(guidance), `${row.verbatim} An invented event condition.`)).toBe(false);
    expect(row.parts!.map(part => part.verbatim)).toEqual(['12', '12', '11']);
  });
  it.each([
    { kind: 'point' }, { marks: 36 }, { parts: undefined }, { permittedMarks: [0, 35] },
    { group: { claimMax: 3, perOption: 12, options: [] } }, { openList: true },
    { exactTermRequired: true }, { route: 'A' }, { ask: true }, { unprinted: true },
    { accepts: ['Any three events'] }, { verbatim: guidance.replace('(12,12,11)', '(12,11,12)') },
    { parts: row.parts!.map((part, i) => i === 0 ? { ...part, verbatim: 'Sicilian expedition' } : part) },
    { parts: row.parts!.map((part, i) => i === 0 ? { ...part, permittedMarks: [0, 12] } : part) },
    { parts: row.parts!.map(part => ({ ...part, id: 'duplicate' })) },
  ])('rejects a malformed or mixed contract: %j', patch => {
    const changed = { ...row, ...patch } as MarkRow;
    expect(isPublishedAllocationRow(changed)).toBe(false);
    expect(tariffReconciles({ ...card, rows: [changed] })).toBe(false);
  });
  it('sums only valid explicit placements without event prices or an omission gate', () => {
    for (const [values, total] of [[[0, 0, 0], 0], [[6, 8, 7], 21], [[12, 12, 11], 35]] as const) {
      expect(marksClaimed(card, claims([...values]), {})).toBe(total);
    }
    expect(marksClaimed(card, {}, {})).toBe(0);
    expect(marksClaimed(card, { ...claims([13, -1, 1.5]), account: 'yes', 'account:old': 35 }, {})).toBe(0);
    expect(marksClaimed(card, { ...claims([NaN, 8, 7]), 'account:allocation-4': 11 }, {})).toBe(15);
  });
  it('shows allfiveevents and fullqualification before neutral controls; untouched is not zero', () => {
    const onGrade = reveal();
    expect(screen.getByText(guidance, { exact: true, normalizer: value => value })).toBeInTheDocument();
    expect(screen.getByText(/Assess the complete account against the guidance above/)).toHaveTextContent('12 + 12 + 11');
    expect(screen.getByText(/Cover all required events/)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^(?:Valid point|Sicilian expedition|Oligarchic Coup)/ })).not.toBeInTheDocument();
    for (let i = 0; i < 3; i++) {
      expect(within(allocation(i)).getAllByRole('button').every(button => button.getAttribute('aria-pressed') === 'false')).toBe(true);
    }
    expect(screen.getByText(/No marks selected yet/)).toBeInTheDocument();
    choose(0, 0);
    expect(within(allocation(0)).getByRole('button', { name: /^Award 0 marks/ })).toHaveAttribute('aria-pressed', 'true');
    expect(within(allocation(1)).getByRole('button', { name: /^Award 0 marks/ })).toHaveAttribute('aria-pressed', 'false');
    expect(screen.getByText(/Your complete-account assessment is not finished/)).toBeInTheDocument();
    expect(screen.queryByText(/You claimed 0 of 35 marks/)).not.toBeInTheDocument();
    choose(1, 0); choose(2, 0);
    expect(screen.getByText(/You claimed 0 of 35 marks/)).toBeInTheDocument();
    expect(onGrade).not.toHaveBeenCalled();
  });
  it('records partial and full explicit self-assessment with the original total', () => {
    const onGrade = reveal();
    choose(0, 6); choose(1, 8); choose(2, 7);
    expect(screen.getByText(/You claimed 21 of 35 marks/)).toBeInTheDocument();
    choose(0, 12); choose(1, 12); choose(2, 11);
    expect(screen.getByText(/You claimed 35 of 35 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 35, marksAvailable: 35 });
  });
  it.each([false, true])('preserves an unassessed result until complete, study=%s', study => {
    for (const [values, available, scored] of [
      [[], 0, 0], [[0], 0, 0], [[6], 0, 0], [[0, 0, 0], 35, 0], [[6, 8, 7], 35, 21], [[12, 12, 11], 35, 35],
    ] as [number[], number, number][]) {
      const onGrade = vi.fn(), onFinish = vi.fn();
      render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()}
        studyReview={study ? { banner: null, topicTitle: () => 'Classical Studies', onCue: vi.fn(), onResponse: vi.fn() } : undefined} />);
      fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
      values.forEach((value, index) => choose(index, value));
      if (study && available === 0) expect(screen.getByText('Assessment not finished. You can continue without assessed marks.')).toBeInTheDocument();
      fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
      const grade = study ? available === 0 ? 'shaky' : scored === 35 ? 'got' : scored === 0 ? 'missed' : 'shaky' : 'got';
      const result = { cardId: card.id, grade, marksClaimed: scored, marksAvailable: available };
      expect(onGrade).toHaveBeenCalledExactlyOnceWith(result);
      expect(onFinish).toHaveBeenCalledExactlyOnceWith([result]);
      cleanup();
    }
  });

  it('reports an embedded numeric assessment only when every allocation is placed', () => {
    const onAssessment = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} embedded={{ onAssessment }} />);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 0, touched: false, assessmentPending: true });
    choose(0, 6);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 0, touched: true, assessmentPending: true });
    choose(1, 8); choose(2, 7);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 21, marksAvailable: 35, touched: true });
  });

});
