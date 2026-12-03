import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import SessionScreen, { marksClaimed, reportableTotal, type SessionResponse } from '../components/MarkBank/SessionScreen';
import { emptyWaysInWork } from '../components/MarkBank/WaysInPanel';
import { isPointCard } from '../types/markBank';
import inputs from '../scripts/markbank/authoring/reviews/classical-2010-ordinary-guidance-20261202/inputs.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = (id: string) => {
  const found = CARDS.find(c => c.id === id);
  if (!found || !isPointCard(found)) throw new Error(`Missing accepted task ${id}`);
  return found;
};
const referenceIds = inputs.ids.filter(id => !['clas-2010-ol-t9ib', 'clas-2010-ol-t10ivb-chariot', 'clas-2010-ol-t10ivb-horseback', 'clas-2010-ol-t10iiic'].includes(id));
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
const normalize = (text: string) => text.replace(/\s+/g, ' ').trim();

describe('2010 Ordinary own-question guidance preserves its published assessment scope', () => {
  it.each(referenceIds)('%s presents all own reference guidance with no priced claims', async id => {
    const c = card(id), grade = vi.fn();
    expect(c.answerPresentation).toBe('reference');
    if (id === 'clas-2010-ol-t9iiib') expect(c.rows[0].verbatim).toContain('trade.\n\nAt the other extreme');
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
      studyReview={{ banner: null, topicTitle: () => 'Philosophy and Roman context', onCue: vi.fn(), onResponse: vi.fn(), responses: { [id]: saved } }} />);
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

  it('keeps the explicit single point and correctly associated two figure answers', () => {
    const myth = card('clas-2010-ol-t9ib');
    expect(marksClaimed(myth, { answer: 'yes' })).toBe(10);
    const chariot = card('clas-2010-ol-t10ivb-chariot'), horseback = card('clas-2010-ol-t10ivb-horseback');
    expect(chariot.questionText).toBe('Identify the central figure in the chariot');
    expect(horseback.questionText).toBe('Identify the man on horseback near the tree.');
    expect(chariot.rows[0].verbatim).toBe('Darius.');
    expect(horseback.rows[0].verbatim).toBe('Alexander');
    expect(marksClaimed(chariot, { [chariot.rows[0].id]: 'yes' })).toBe(5);
    expect(marksClaimed(horseback, { [horseback.rows[0].id]: 'yes' })).toBe(5);
    expect(chariot.rows.some(row => /Alexander/.test(row.verbatim))).toBe(false);
    expect(horseback.rows.some(row => /Darius/.test(row.verbatim))).toBe(false);
  });

  it('retains three comparison responses at9,17,25 without supplying invented examples', async () => {
    const c = card('clas-2010-ol-t10iiic'), grade = vi.fn(), row = c.rows[0];
    expect(row.group!.options).toEqual([]);
    expect(row.group!.unlistedAnswersOnly).toBe(true);
    expect(row.group!.perOptionSteps).toEqual([9, 8, 8]);
    for (let mask = 0; mask < 8; mask++) {
      const picks = [-1, -2, -3].filter((_, i) => mask & (1 << i));
      expect(marksClaimed(c, {}, { differences: picks })).toBe([0, 9, 17, 25][picks.length]);
      expect(marksClaimed(c, {}, { differences: [...picks].reverse() })).toBe([0, 9, 17, 25][picks.length]);
    }
    expect(marksClaimed(c, {}, { differences: [-1, -1, 0, 999, -4, 1.5, NaN] })).toBe(9);
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={grade} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal();
    await waitFor(() => expect(screen.getByText('25 marks. (9,8,8) Three significant differences required.')).toBeVisible());
    expect(screen.getAllByRole('button', { name: /^Other valid answer/ })).toHaveLength(3);
    expect(c.rows).toHaveLength(1);
    expect(row.contextNote).toBe('NB Answers may contain valid points other than those listed.');
    expect(screen.getByText(row.contextNote!)).toBeVisible();
    expect(screen.queryByRole('button', { name: /NB Answers may contain/ })).not.toBeInTheDocument();
    expect(screen.queryByRole('checkbox', { name: /NB Answers may contain/ })).not.toBeInTheDocument();
    expect(screen.queryByText(/^0 marks$/)).not.toBeInTheDocument();
    for (const [index, total] of [9, 17, 25].entries()) {
      fireEvent.click(screen.getByRole('button', { name: `Other valid answer ${index + 1}` }));
      expect(screen.getByText(new RegExp(`You claimed ${total} of 25 marks`))).toBeInTheDocument();
    }
    fireEvent.click(screen.getByRole('button', { name: 'Other valid answer 2' }));
    expect(screen.getByText(/You claimed 17 of 25 marks/)).toBeInTheDocument();
    expect(grade).not.toHaveBeenCalled();
  });
});
