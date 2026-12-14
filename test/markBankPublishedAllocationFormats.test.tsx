import React from 'react';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, partClaimId } from '../components/MarkBank/SessionScreen';
import { tariffReconciles, type MarkRow, type SecQuestionCard } from '../types/markBank';
import { isPublishedAllocationRow, publishedAllocationLabel } from '../utils/markBankPublishedAllocations.mjs';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);

const range = (maximum: number) => Array.from({ length: maximum + 1 }, (_, index) => index);
// Transcribed from the rendered SEC schemes, preserving the closing full stop
// inside the split and the total printed to its right. These are source-format
// fixtures, not authored questions or approval of the lane's draft cards.
const sources = [
  { file: '2019/LC008GLP000EV.pdf', page: 5, marks: 35, split: [12, 12, 11],
    line: 'Three points. (12, 12, 11.) (35 marks)' },
  { file: '2020/LC008ALP000EV.pdf', page: 7, marks: 50, split: [10, 10, 10, 10, 10],
    line: 'A range of similarities and/or differences. (10, 10, 10, 10, 10.) (50)' },
  { file: '2020/LC008ALP000EV.pdf', page: 7, marks: 30, split: [10, 10, 10],
    line: 'Three developed points. (10, 10, 10.) (30)' },
];
const makeRow = (source = sources[1]): MarkRow => ({
  id: 'guidance', kind: 'criterion', marks: source.marks, verbatim: source.line,
  permittedMarks: range(source.marks), publishedAllocations: true,
  parts: source.split.map((marks, index) => ({
    id: `allocation-${index + 1}`, marks, verbatim: String(marks), permittedMarks: range(marks),
  })),
});
const row = makeRow();
const card: SecQuestionCard = {
  id: 'published-allocation-format-fixture', kind: 'question', source: 'sec',
  subjectId: 'classical-studies', level: 'higher', year: 2020, section: 'A', paperFileid: null,
  topicId: 'fixture', conceptId: 'fixture', specVersion: 'fixture', questionRef: 'Compatibility fixture',
  questionText: 'Published allocation control compatibility fixture.',
  schemeCitation: 'SEC 2020 Higher Classical Studies marking scheme, page 7; format fixture only.',
  totalMarks: 50, tariffModel: { kind: 'fixed' }, rows: [row],
  qa: { gates: [], humanReviewedBy: 'source-format review', humanReviewedAt: '2026-12-14' },
};

describe('later schemes put the published split after their guidance', () => {
  it.each(sources)('recognises the printed allocation line in $file, page $page', source => {
    const sourceRow = makeRow(source);
    expect(isPublishedAllocationRow(sourceRow)).toBe(true);
    expect(isPublishedAllocationRow({ ...sourceRow, verbatim: `The complete answer precedes its marking direction.\n\n${source.line}\n` })).toBe(true);
    expect(tariffReconciles({ ...card, totalMarks: source.marks, rows: [sourceRow] })).toBe(true);
  });

  it.each([
    'Three points. (12, 12, 11.) (36 marks)',
    'Three points. (12, 12, 11.)',
    'Three points. (12, 11, 12.) (35 marks)',
    'Three points. (12, 12, 11.) (35 marks) plus a bonus',
    'Three points. (12, 12, 11.) (35 marks)\nThis number sequence is in the body.',
    'There were 3 events. (12, 12, 11.) (35 marks)',
  ])('does not infer a contract from a conflicting or incomplete source: %s', verbatim => {
    expect(isPublishedAllocationRow({ ...makeRow(sources[0]), verbatim })).toBe(false);
  });

  it('still requires explicit review, separate allocation ids and complete permitted marks', () => {
    for (const patch of [
      { publishedAllocations: undefined }, { kind: 'point' as const }, { marks: 49 },
      { permittedMarks: [0, 50] },
      { parts: row.parts!.map(part => ({ ...part, id: 'same' })) },
      { parts: row.parts!.map(part => ({ ...part, permittedMarks: [0, 10] })) },
      { parts: row.parts!.map(part => ({ ...part, verbatim: 'One example' })) },
    ]) expect(isPublishedAllocationRow({ ...row, ...patch })).toBe(false);
    const six = { ...row, marks: 60, permittedMarks: range(60),
      verbatim: 'Six points. (10, 10, 10, 10, 10, 10.) (60)',
      parts: [...row.parts!, { ...row.parts![0], id: 'allocation-6' }] };
    expect(isPublishedAllocationRow(six)).toBe(false);
  });
});

describe('the existing score control supports the fifth published allocation', () => {
  it.each([[], [0, 0, 0, 0, 0], [1, 2, 3, 4, 5], [10, 10, 10, 10, 10]].map(values => ({ values })))(
    'preserves explicit assessment and the complete total: $values', ({ values }) => {
      const onGrade = vi.fn();
      render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
      fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
      expect(screen.getByText(row.verbatim, { exact: true })).toBeInTheDocument();
      for (let index = 0; index < 5; index++) {
        const group = screen.getByRole('group', { name: new RegExp(`^Marks for ${publishedAllocationLabel(index)} ·`) });
        expect(within(group).getAllByRole('button')).toHaveLength(11);
        if (values.length) fireEvent.click(within(group).getByRole('button', { name: new RegExp(`^Award ${values[index]} marks for `) }));
      }
      const sum = values.reduce((total, value) => total + value, 0);
      const claims = Object.fromEntries(values.map((value, index) => [partClaimId(row.id, row.parts![index].id), value]));
      expect(marksClaimed(card, claims, {})).toBe(sum);
      fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
      expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: sum, marksAvailable: values.length ? 50 : 0 });
    },
  );
});
