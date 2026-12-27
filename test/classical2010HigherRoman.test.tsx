import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import SessionScreen, { marksClaimed, reportableTotal, type SessionResponse } from '../components/MarkBank/SessionScreen';
import { emptyWaysInWork } from '../components/MarkBank/WaysInPanel';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { askRecord, askInTopic, asksForQuestion, atlasLinkForCard, loadAtlasModel, markBankLinkForCards, modelHeadingGroups } from '../components/PaperTrail/atlasModel';
import inputs from '../scripts/markbank/authoring/reviews/classical-2010-higher-roman-20261202/inputs.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = (part: string) => {
  const id = part.startsWith('clas-') ? part : `clas-2010-hl-${part}`;
  const c = CARDS.find(c => c.id === id);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing accepted Roman question task ${id}`);
  return c;
};
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
const referenceIds = ['t10iiic', 't10iiid', 't10ivd'];
const normal = (text: string) => text.replace(/\s+/g, ' ').trim();

describe('2010 Higher Roman own tasks keep their source contracts and explicit headings', () => {
  it.each(inputs.ids)('%s opens only its own original scheme after reveal', async id => {
    const c = card(id), source = c.additionalSourceMaterials!.find(s => s.documentKind === 'scheme')!;
    expect(tariffReconciles(c)).toBe(true);
    expect(c.questionFigure!.includesPrompt).toBe(false);
    expect(c.questionFigure!.attribution).toContain('M. Wheeler, Thames and Hudson.');
    const grade = vi.fn();
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={grade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    reveal();
    expect(screen.queryByText(/Source-only concrete draft|SCORING PROPOSAL ONLY|independent runtime contract/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').map(e => e.textContent))
      .toEqual(source.pages.map(page => JSON.stringify(source.regions!.filter(region => !Array.isArray(region) && region.p === page)))));
    expect(grade).not.toHaveBeenCalled();
  });

  it.each(inputs.filings)('$id uses the same explicit heading in both directions', async filing => {
    await loadAtlasModel('classical-studies');
    const c = card(filing.id), ask = askRecord(c.id)!;
    expect(askInTopic(ask, filing.topicId)).toBe(true);
    const heading = /-t10ii[abc]$/.test(c.id) ? 'classical-studies-temples' : 'former-classical-studies-j';
    expect(ask.topics.map(t => t.id)).toEqual([heading]);
    expect(ask.year).toBe(2010); expect(ask.level).toBe('higher'); expect(ask.n).toBe('10');
    const outward = atlasLinkForCard(c.id, c.questionRef)!;
    expect(outward.heading.id).toBe(heading);
    const query = new URL(outward.href, 'https://example.test').searchParams;
    expect(query.get('topic')).toBe(heading); expect(query.get('q')).toBe('10');
    const scoped = asksForQuestion(ask.atlasSubjectId, ask.year, ask.level, ask.fileid, ask.n)
      .filter(record => record.topics.some(t => t.id === heading));
    expect(scoped.map(record => record.cardId)).toContain(c.id);
    const back = new URL(markBankLinkForCards(scoped.map(record => record.cardId)), 'https://example.test').searchParams;
    expect(back.get('cards')!.split(',')).toContain(c.id);
    expect(back.get('mbsubject')).toBe('classical-studies'); expect(back.get('mblevel')).toBe('higher');
    expect(modelHeadingGroups('classical-studies', 'higher').flatMap(g => g.topics).map(t => t.id)).toContain(heading);
  });

  it('keeps the five required identifications in one matching task at three marks each', () => {
    const c = card('t10ia');
    expect(c.totalMarks).toBe(15);
    expect(c.rows.map(r => [r.id, r.marks])).toEqual(['b','c','d','e','f'].map(letter => [`feature-${letter}`, 3]));
    expect(c.rows.every(r => r.kind === 'point' && !r.group)).toBe(true);
    for (let mask = 0; mask < 32; mask++) {
      const claimed = c.rows.filter((_, i) => mask & (1 << i));
      expect(marksClaimed(c, Object.fromEntries(claimed.map(r => [r.id, 'yes' as const])))).toBe(claimed.length * 3);
    }
  });

  it.each([
    ['t10ib', [8, 7]], ['t10ic', [7, 7, 6]], ['t10iib', [5, 5, 5]], ['t10iic', [8, 8, 7, 7]], ['t10ivb', [10, 10, 10]],
  ] as const)('%s retains published response steps and rejects stale or duplicate choices', (part, steps) => {
    const c = card(part), row = c.rows[0], group = row.group!;
    expect(row.openList).toBe(true); expect(group.claimMax).toBe(steps.length);
    expect(group.perOptionSteps ?? Array(group.claimMax).fill(group.perOption)).toEqual(steps);
    expect(group.perOption).toBe(steps[0]);
    const pool = [...group.options.map((_, i) => i), ...steps.map((_, i) => -i - 1)];
    for (let mask = 0; mask < 2 ** pool.length; mask++) {
      const picks = pool.filter((_, i) => mask & (1 << i));
      const expected = steps.slice(0, Math.min(picks.length, steps.length)).reduce((n: number, x) => n + x, 0);
      expect(marksClaimed(c, {}, { [row.id]: picks })).toBe(expected);
      expect(marksClaimed(c, {}, { [row.id]: [...picks].reverse() })).toBe(expected);
    }
    expect(marksClaimed(c, {}, { [row.id]: [-1, -1, 999, -99, 1.5, NaN] })).toBe(steps[0]);
  });

  it('shows complete Pantheon conditional prose with neutral response claims and no forced stance', async () => {
    const c = card('t10iic'), row = c.rows[0], grade = vi.fn();
    expect(row.group!.responseSlotsOnly).toBe(true); expect(row.group!.options).toEqual([]);
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={grade} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal();
    await waitFor(() => expect(screen.getByText(row.verbatim, { exact: true })).toBeVisible());
    expect(screen.getByText(row.contextNote!, { exact: true })).toBeVisible();
    expect(screen.getAllByRole('button', { name: /^Valid point \d$/ })).toHaveLength(4);
    expect(screen.queryByRole('button', { name: /^Agree$|^Disagree$|^the dome|^the niches|^the floor|NB|N\.B\./ })).not.toBeInTheDocument();
    for (const [i, total] of [8, 16, 23, 30].entries()) {
      fireEvent.click(screen.getByRole('button', { name: `Valid point ${i + 1}` }));
      expect(screen.getByText(new RegExp(`You claimed ${total} of 30 marks`))).toBeInTheDocument();
      expect(screen.getByText(row.verbatim, { exact: true })).toBeVisible();
    }
    fireEvent.click(screen.getByRole('button', { name: 'Valid point 2' }));
    expect(screen.getByText(/You claimed 23 of 30 marks/)).toBeInTheDocument();
    expect(grade).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(grade).toHaveBeenCalledWith(expect.objectContaining({ cardId: c.id, marksClaimed: 23, marksAvailable: 30 }));
  });

  it.each(referenceIds)('%s retains complete whole guidance without pricing its prose', async id => {
    const c = card(id), grade = vi.fn();
    expect(c.answerPresentation).toBe('reference'); expect(reportableTotal(c)).toBe(0);
    expect(marksClaimed(c, Object.fromEntries(c.rows.map(row => [row.id, 'yes' as const])))).toBe(0);
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={grade} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal(); const guidance = screen.getByLabelText('Published answer guidance');
    await waitFor(() => expect(guidance).toBeVisible());
    for (const row of c.rows) expect(normal(guidance.textContent ?? '')).toContain(normal(row.verbatim));
    expect(within(guidance).queryAllByRole('button')).toHaveLength(0);
    expect(within(guidance).queryAllByRole('checkbox')).toHaveLength(0);
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(grade).toHaveBeenCalledWith(expect.objectContaining({ cardId: c.id, marksClaimed: 0, marksAvailable: 0 }));
  });

  it.each(referenceIds)('%s ignores old ticks when resuming a reference response', id => {
    const c = card(id), finish = vi.fn();
    const saved: SessionResponse = { claims: Object.fromEntries(c.rows.map(r => [r.id, 'yes' as const])), picks: {}, rubricScores: {}, draft: 'My response', requirementChecks: {}, answerVariantId: null, waysInWork: emptyWaysInWork() };
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={finish} onExit={vi.fn()}
      studyReview={{ banner: null, topicTitle: () => 'Art and material culture', onCue: vi.fn(), onResponse: vi.fn(), responses: { [c.id]: saved } }} />);
    reveal(); fireEvent.click(screen.getByRole('button', { name: 'See review summary' }));
    expect(finish).toHaveBeenCalledWith([expect.objectContaining({ cardId: c.id, marksClaimed: 0, marksAvailable: 0 })]);
  });
});
