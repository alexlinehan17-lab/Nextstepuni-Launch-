import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import SessionScreen, { marksClaimed, reportableTotal, type SessionResponse } from '../components/MarkBank/SessionScreen';
import { emptyWaysInWork } from '../components/MarkBank/WaysInPanel';
import { isPointCard } from '../types/markBank';
import inputs from '../scripts/markbank/authoring/reviews/classical-2010-higher-plato-20261202/inputs.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = (id: string) => {
  const found = CARDS.find(c => c.id === id);
  if (!found || !isPointCard(found)) throw new Error(`Missing accepted task ${id}`);
  return found;
};
const referenceIds = inputs.ids;
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
const normalize = (text: string) => text.replace(/\s+/g, ' ').trim();

describe('2010 Higher Plato preserves whole source guidance and the own-question boundary', () => {
  it.each(referenceIds)('%s presents all own reference guidance with no priced claims', async id => {
    const c = card(id), grade = vi.fn();
    expect(c.answerPresentation).toBe('reference');
    expect(c.rows.every(row => row.marks === null)).toBe(true);
    expect(marksClaimed(c, Object.fromEntries(c.rows.map(row => [row.id, 'yes' as const])))).toBe(0);
    expect(reportableTotal(c)).toBe(0);
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={grade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByLabelText('Published answer guidance')).not.toBeInTheDocument();
    reveal();
    const guidance = screen.getByLabelText('Published answer guidance');
    await waitFor(() => expect(guidance).toBeVisible());
    for (const row of c.rows) expect(normalize(guidance.textContent ?? '')).toContain(normalize(row.verbatim));
    expect(within(guidance).queryAllByRole('button')).toHaveLength(0);
    expect(within(guidance).queryAllByRole('checkbox')).toHaveLength(0);
    expect(screen.getByText(new RegExp(`This question carries ${c.totalMarks} marks on the paper`))).toBeInTheDocument();
    expect(screen.getByText(/Marks are not calculated for this task/)).toBeInTheDocument();
    expect(screen.queryByText(/Source-only draft|runtime\/independent|contract3091d0f/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(grade).toHaveBeenCalledWith(expect.objectContaining({ cardId: id, grade: 'got', marksClaimed: 0, marksAvailable: 0 }));
  });

  it.each(referenceIds)('%s excludes stale ticks from study-review marks', id => {
    const c = card(id), finish = vi.fn();
    const saved: SessionResponse = { claims: Object.fromEntries(c.rows.map(row => [row.id, 'yes' as const])), picks: {}, rubricScores: {}, draft: 'My explanation', requirementChecks: {}, answerVariantId: null, waysInWork: emptyWaysInWork() };
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={finish} onExit={vi.fn()}
      studyReview={{ banner: null, topicTitle: () => 'Philosophy', onCue: vi.fn(), onResponse: vi.fn(), responses: { [id]: saved } }} />);
    reveal();
    expect(screen.getByText('Compare your answer with the published guidance. Marks are not calculated for this task.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'See review summary' }));
    expect(finish).toHaveBeenCalledWith([expect.objectContaining({ cardId: id, marksClaimed: 0, marksAvailable: 0 })]);
  });

  it.each(inputs.ids)('%s reveals only its own original scheme regions', async id => {
    const c = card(id), source = c.additionalSourceMaterials!.find(s => s.documentKind === 'scheme')!;
    expect(source).toBeDefined();
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    reveal();
    fireEvent.click(screen.getByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').map(e => e.textContent))
      .toEqual(source.pages.map(page => JSON.stringify(source.regions!.filter(region => !Array.isArray(region) && region.p === page)))));
  });

  it('preserves the two original paragraph breaks in complete unpriced guidance', () => {
    expect(card('clas-2010-hl-t9ia').rows[0].verbatim).toContain('\n\nSocrates does allow');
    expect(card('clas-2010-hl-t9iv').rows[0].verbatim).toContain('\n\nOn the other hand');
  });
});
