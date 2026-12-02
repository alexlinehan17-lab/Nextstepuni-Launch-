import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { marksClaimed, reportableTotal, suggestGrade, type SessionResponse } from '../components/MarkBank/SessionScreen';
import { emptyWaysInWork } from '../components/MarkBank/WaysInPanel';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import { isPointCard, type SecQuestionCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
afterEach(cleanup);
const base = CARDS.find(isPointCard);
if (!base) throw new Error('Expected existing Classical point-card fixture');
// Test-only card: the source-owning lane activates actual reviewed tasks later.
const reference: SecQuestionCard = {
  ...base, kind: 'question', id: 'synthetic-reference-guidance',
  stem: undefined, questionText: 'Explain the difference between high relief and low relief.',
  totalMarks: 15, tariffModel: { kind: 'questionTotal' }, answerPresentation: 'reference',
  sourceMaterial: undefined, additionalSourceMaterials: undefined, questionFigure: undefined,
  figure: undefined, audioMaterial: undefined, videoMaterial: undefined,
  answerLanguageRule: undefined, mathematicsScale: undefined, taskGroups: undefined,
  rows: [{ id: 'guide', kind: 'point', marks: null,
    verbatim: 'Examiners will look for a clear explanation of the difference.\nThey do not have to use the photo in their answer.',
    contextNote: '15 marks.' }],
};
const reveal = () => fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
const saved: SessionResponse = { claims: { guide: 'yes' }, picks: { guide: [0] }, rubricScores: {},
  draft: 'My explanation', requirementChecks: {}, answerVariantId: null, waysInWork: emptyWaysInWork() };

describe('Whole-response guidance remains reference material', () => {
  it('reveals complete guidance without claim controls and preserves the printed total', () => {
    render(<SessionScreen cards={[reference]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByLabelText('Published answer guidance')).not.toBeInTheDocument();
    reveal();
    const guidance = screen.getByLabelText('Published answer guidance');
    expect(guidance).toHaveTextContent('Examiners will look for a clear explanation of the difference.');
    expect(guidance).toHaveTextContent('They do not have to use the photo in their answer.');
    expect(within(guidance).queryAllByRole('button')).toHaveLength(0);
    expect(within(guidance).queryAllByRole('checkbox')).toHaveLength(0);
    expect(screen.getByText(/This question carries 15 marks on the paper/)).toBeInTheDocument();
    expect(screen.queryByText(/Tick each part you completed/)).not.toBeInTheDocument();
    expect(screen.getByText(/Marks are not calculated for this task/)).toBeInTheDocument();
  });

  it('ignores historical guidance ticks and reports confidence separately from earned marks', () => {
    expect(marksClaimed(reference, saved.claims, saved.picks)).toBe(0);
    expect(reportableTotal(reference)).toBe(0);
    expect(suggestGrade(reference, saved.claims, saved.picks)).toBe('shaky');
    const grade = vi.fn();
    render(<SessionScreen cards={[reference]} subjectLabel="Classical Studies" onGrade={grade} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal();
    expect(screen.getByRole('button', { name: 'Got it' })).not.toHaveAttribute('data-suggested');
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(grade).toHaveBeenCalledWith(expect.objectContaining({ cardId: reference.id, grade: 'got', marksClaimed: 0, marksAvailable: 0 }));
  });

  it('keeps restored guidance ticks out of study-review results too', () => {
    const finish = vi.fn();
    render(<SessionScreen cards={[reference]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={finish} onExit={vi.fn()}
      studyReview={{ banner: null, topicTitle: () => 'Fixture', onCue: vi.fn(), onResponse: vi.fn(), responses: { [reference.id]: saved } }} />);
    reveal();
    expect(screen.getByLabelText('Published answer guidance')).toBeInTheDocument();
    expect(screen.queryByText(/0 \/ 15 self-assessed marks/)).not.toBeInTheDocument();
    expect(screen.getByText('Compare your answer with the published guidance. Marks are not calculated for this task.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'See review summary' }));
    expect(finish).toHaveBeenCalledWith([expect.objectContaining({ cardId: reference.id, grade: 'shaky', marksClaimed: 0, marksAvailable: 0 })]);
  });

  it('retains existing required-part controls when the card has not opted into reference guidance', () => {
    render(<SessionScreen cards={[{ ...reference, answerPresentation: undefined }]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal();
    expect(screen.queryByLabelText('Published answer guidance')).not.toBeInTheDocument();
    expect(screen.getByText(/Tick each part you completed/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Examiners will look for a clear explanation/ })).toBeInTheDocument();
  });
});
