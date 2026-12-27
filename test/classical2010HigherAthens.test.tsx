import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import SessionScreen, { marksClaimed, reportableTotal, type SessionResponse } from '../components/MarkBank/SessionScreen';
import { emptyWaysInWork } from '../components/MarkBank/WaysInPanel';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { askRecord, askInTopic, asksForQuestion, atlasLinkForCard, loadAtlasModel, markBankLinkForCards, modelHeadingGroups } from '../components/PaperTrail/atlasModel';
import inputs from '../scripts/markbank/authoring/reviews/classical-2010-higher-athens-20261202/inputs.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = (part: string) => {
  const id = part.startsWith('clas-') ? part : `clas-2010-hl-${part}`;
  const c = CARDS.find(c => c.id === id);
  if (!c || !isPointCard(c) || c.kind !== 'question') throw new Error(`Missing accepted Athens task ${id}`);
  return c;
};
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
const referenceIds = ['t1i', 't1iiia', 't1iiib', 't1iv'];
const normal = (text: string) => text.replace(/\s+/g, ' ').trim();
const chooseAllocation = (index: number, marks: number) => {
  const label = ['First', 'Second', 'Third'][index] + ' published allocation';
  const group = screen.getByRole('group', { name: new RegExp(`^Marks for ${label} ·`) });
  fireEvent.click(within(group).getByRole('button', { name: new RegExp(`^Award ${marks} marks for `) }));
};

describe('2010 Higher Athens keeps each own task and its complete published guidance', () => {
  it.each(inputs.ids)('%s reveals only its own original scheme', async id => {
    const c = card(id), source = c.additionalSourceMaterials!.find(s => s.documentKind === 'scheme')!;
    expect(tariffReconciles(c)).toBe(true);
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    reveal();
    expect(screen.queryByText(/Source-only concrete draft|Runtime acceptance awaits/)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').map(e => e.textContent))
      .toEqual(source.pages.map(page => JSON.stringify(source.regions!.filter(region => !Array.isArray(region) && region.p === page)))));
  });

  it.each(inputs.filings)('$id uses the same explicit heading in both directions', async filing => {
    await loadAtlasModel('classical-studies');
    const c = card(filing.id), ask = askRecord(c.id)!;
    expect(askInTopic(ask, filing.heading)).toBe(true);
    const heading = 'former-classical-studies-a';
    expect(ask.topics.map(t => t.id)).toEqual([heading]);
    expect(ask.year).toBe(2010); expect(ask.level).toBe('higher'); expect(ask.n).toBe('1');
    const outward = atlasLinkForCard(c.id, c.questionRef)!;
    expect(outward.heading.id).toBe(heading);
    expect(new URL(outward.href, 'https://example.test').searchParams.get('topic')).toBe(heading);
    const scoped = asksForQuestion(ask.atlasSubjectId, ask.year, ask.level, ask.fileid, ask.n)
      .filter(record => record.topics.some(t => t.id === heading));
    expect(scoped.map(record => record.cardId)).toContain(c.id);
    const back = new URL(markBankLinkForCards(scoped.map(record => record.cardId)), 'https://example.test').searchParams;
    expect(back.get('cards')!.split(',')).toContain(c.id);
    expect(modelHeadingGroups('classical-studies', 'higher').flatMap(g => g.topics).map(t => t.id)).toContain(heading);
  });

  it.each(referenceIds)('%s keeps all guidance unpriced and submits no numeric mark', async id => {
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

  it.each(referenceIds)('%s ignores old ticks in the actual study submission', id => {
    const c = card(id), finish = vi.fn();
    const saved: SessionResponse = { claims: Object.fromEntries(c.rows.map(row => [row.id, 'yes' as const])), picks: {}, rubricScores: {}, draft: 'My explanation', requirementChecks: {}, answerVariantId: null, waysInWork: emptyWaysInWork() };
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={finish} onExit={vi.fn()}
      studyReview={{ banner: null, topicTitle: () => 'Power and Identity', onCue: vi.fn(), onResponse: vi.fn(), responses: { [c.id]: saved } }} />);
    reveal();
    expect(screen.getByText('Compare your answer with the published guidance. Marks are not calculated for this task.')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'See review summary' }));
    expect(finish).toHaveBeenCalledWith([expect.objectContaining({ cardId: c.id, marksClaimed: 0, marksAvailable: 0 })]);
  });

  it('retains all six democracy bullets and complete historiography paragraphs', () => {
    expect(card('t1i').rows[0].verbatim.match(/•/g)).toHaveLength(6);
    expect(card('t1i').rows[0].verbatim).toContain('Finally, the Assembly was torn apart');
    expect(card('t1iv').questionText).toContain('\n\nIn your view,');
    expect(card('t1iv').additionalSourceMaterials![0].pages.length).toBeGreaterThan(1);
  });

  it('allows supported reasons from either stance at8/7 without pricing sentences', async () => {
    const c = card('t1iib'), grade = vi.fn();
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={grade} onFinish={vi.fn()} onExit={vi.fn()} />);
    reveal();
    await waitFor(() => expect(screen.getByText(c.rows[0].verbatim, { exact: true, normalizer: value => value })).toBeVisible());
    expect(c.stem).toMatch(/Alcibiades,/);
    expect(screen.getAllByRole('button', { name: /^Valid point \d$/ })).toHaveLength(2);
    fireEvent.click(screen.getByRole('button', { name: 'Valid point 1' }));
    expect(screen.getByText(/You claimed 8 of 15 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Valid point 2' }));
    expect(screen.getByText(/You claimed 15 of 15 marks/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Valid point 1' }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(grade).toHaveBeenCalledWith(expect.objectContaining({ cardId: c.id, marksClaimed: 8, marksAvailable: 15 }));
  });

  it.each([false, true])('distinguishes unfinished and completed allocations in real submission, study=%s', study => {
    const c = card('t1iia');
    expect(c.rows[0].verbatim.match(/•/g)).toHaveLength(5);
    expect(c.rows[0].verbatim).toContain('Candidates should cover all of these though not necessarily at equal length');
    for (const [values, available, scored] of [
      [[], 0, 0], [[0], 0, 0], [[6], 0, 0], [[0, 0, 0], 35, 0], [[6, 8, 7], 35, 21], [[12, 12, 11], 35, 35],
    ] as [number[], number, number][]) {
      const onGrade = vi.fn(), onFinish = vi.fn();
      render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()}
        studyReview={study ? { banner: null, topicTitle: () => 'Power and Identity', onCue: vi.fn(), onResponse: vi.fn() } : undefined} />);
      reveal();
      expect(screen.getByText(c.rows[0].verbatim, { exact: true, normalizer: value => value })).toBeInTheDocument();
      values.forEach((value, index) => chooseAllocation(index, value));
      fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
      const grade = study ? available === 0 ? 'shaky' : scored === 35 ? 'got' : scored === 0 ? 'missed' : 'shaky' : 'got';
      expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: c.id, grade, marksClaimed: scored, marksAvailable: available });
      expect(onFinish).toHaveBeenCalledExactlyOnceWith([expect.objectContaining({ cardId: c.id, marksClaimed: scored, marksAvailable: available })]);
      cleanup();
    }
  });

  it('keeps an embedded account unassessed until allthree explicit allocations', () => {
    const c = card('t1iia'), onAssessment = vi.fn();
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} embedded={{ onAssessment }} />);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 0, touched: false });
    chooseAllocation(0, 6);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 0, touched: true, assessmentPending: true });
    chooseAllocation(1, 8); chooseAllocation(2, 7);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 21, marksAvailable: 35, touched: true });
  });
});
