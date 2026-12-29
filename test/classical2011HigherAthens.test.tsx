import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import SessionScreen, { marksClaimed, numericPlacementComplete, reportableTotal, type SessionResponse } from '../components/MarkBank/SessionScreen';
import { emptyWaysInWork } from '../components/MarkBank/WaysInPanel';
import { tariffReconciles } from '../types/markBank';
import { askRecord, askInTopic, asksForQuestion, atlasLinkForCard, loadAtlasModel, markBankLinkForCards } from '../components/PaperTrail/atlasModel';
import proposals from '../scripts/markbank/authoring/reviews/classical-2011-higher-athens-20261203/cards.json';
import filings from '../scripts/markbank/authoring/reviews/classical-2011-higher-athens-20261203/filings.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const find = (part: string) => {
  const c = CARDS.find(card => card.id === (part.startsWith('clas-') ? part : `clas-2011-hl-${part}`));
  if (!c || c.kind !== 'question') throw new Error(`Missing 2011 Athens task ${part}`);
  return c;
};
const reveal = () => fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
const norm = (value: string) => value.replace(/\s+/g, ' ').trim();
const choose = (index: number, marks: number) => {
  const label = ['Line-up', 'Progress', 'Conclusion'][index];
  fireEvent.click(within(screen.getByRole('group', { name: `Marks for ${label}` }))
    .getByRole('button', { name: `Award ${marks} marks for ${label}` }));
};

describe('2011 Higher Athens named account and whole-response guidance', () => {
  it.each(proposals)('$id keeps the exact source task, guidance and source readers', async source => {
    const c = find(source.id);
    expect(tariffReconciles(c)).toBe(true);
    for (const [key, value] of Object.entries(source)) {
      if (key === 'coversAsks') expect(c).not.toHaveProperty(key);
      else if (key === 'rows' && source.id === 'clas-2011-hl-t1iia') {
        // The reviewed note encloses the two answer paragraphs between the tariff and the caveat.
        const [lineUp, ...rest] = source.rows;
        if (!('contextNote' in lineUp) || !lineUp.contextNote) throw new Error('Missing reviewed line-up note');
        const paragraphs = lineUp.contextNote.split('\n\n');
        expect(paragraphs).toHaveLength(4);
        const [tariff, account, tactics, caveat] = paragraphs;
        expect(c.rows).toEqual([{
          ...lineUp, printedAnswer: [account, tactics].join('\n\n'), contextNote: [tariff, caveat].join('\n'),
        }, ...rest]);
      } else expect(c).toHaveProperty(key, value);
    }
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect((screen.getByTestId('mark-bank-question-text').textContent ?? '').replace(/\s+/g, ''))
      .toBe(source.questionText.replace(/\s+/g, ''));
    expect(screen.queryByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    reveal();
    for (const row of c.rows) for (const text of [row.verbatim, row.printedAnswer, row.contextNote].filter(Boolean)) {
      expect(norm(document.body.textContent ?? '')).toContain(norm(text!));
    }
    fireEvent.click(screen.getByRole('button', { name: /(?:Read|Open) ORIGINAL MARKING GUIDANCE/ }));
    const scheme = c.additionalSourceMaterials!.find(s => s.documentKind === 'scheme')!;
    await waitFor(() => expect(screen.getAllByTestId('original-region').map(e => e.textContent))
      .toEqual(scheme.pages.map(page => JSON.stringify(scheme.regions!.filter(region => !Array.isArray(region) && region.p === page)))));
  });

  it.each(filings)('$id reaches its own Atlas and Practice links in both directions', async filing => {
    await loadAtlasModel('classical-studies');
    const c = find(filing.id), ask = askRecord(c.id)!;
    for (const previous of filing.headings) expect(askInTopic(ask, previous)).toBe(true);
    const headings = ['former-classical-studies-a'];
    expect(ask.topics.map(topic => topic.id)).toEqual(headings);
    expect(ask.year).toBe(2011); expect(ask.level).toBe('higher'); expect(ask.n).toBe('1');
    const link = atlasLinkForCard(c.id, c.questionRef)!;
    expect(link.heading.id).toBe(headings[0]);
    const sameQuestion = asksForQuestion(ask.atlasSubjectId, ask.year, ask.level, ask.fileid, ask.n)
      .filter(record => record.topics.some(topic => headings.includes(topic.id)));
    expect(sameQuestion.map(record => record.cardId)).toContain(c.id);
    expect(new URL(markBankLinkForCards(sameQuestion.map(record => record.cardId)), 'https://example.test')
      .searchParams.get('cards')!.split(',')).toContain(c.id);
  });

  it('keeps Mantinea as one40-mark account with its complete two-page continuation', () => {
    const c = find('t1iia');
    expect(c.rows.map(row => [row.verbatim, row.marks])).toEqual([['Line-up', 10], ['Progress', 20], ['Conclusion', 10]]);
    expect(c.additionalSourceMaterials![0].pages).toEqual([3, 4]);
    expect(c.rows[0].printedAnswer).toContain('Aristocles');
    expect(c.rows[0].printedAnswer).toContain('Hipponoidas');
    expect(c.rows[0].contextNote).toContain('N.B Candidates may make valid points other than those listed in these notes');
    expect(numericPlacementComplete(c, { 'line-up': 10, progress: 20, conclusion: 11 })).toBe(false);
    expect(numericPlacementComplete(c, { 'line-up': 10, progress: 20, conclusion: -1 })).toBe(false);
    expect(numericPlacementComplete(c, { 'line-up': 10, progress: 20, conclusion: 0.5 })).toBe(false);
  });

  it.each([false, true])('submits pending, explicitzero, partial and full Mantinea assessments, study=%s', study => {
    const c = find('t1iia');
    for (const [values, available, scored] of [
      [[], 0, 0], [[0], 0, 0], [[6, 12], 0, 0], [[0, 0, 0], 40, 0], [[6, 12, 7], 40, 25], [[10, 20, 10], 40, 40],
    ] as [number[], number, number][]) {
      const onGrade = vi.fn(), onFinish = vi.fn();
      render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()}
        studyReview={study ? { banner: null, topicTitle: () => 'Power and Identity', onCue: vi.fn(), onResponse: vi.fn() } : undefined} />);
      reveal(); values.forEach((value, index) => choose(index, value));
      fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
      expect(onGrade).toHaveBeenCalledExactlyOnceWith(expect.objectContaining({ cardId: c.id, marksClaimed: scored, marksAvailable: available }));
      expect(onFinish).toHaveBeenCalledExactlyOnceWith([expect.objectContaining({ cardId: c.id, marksClaimed: scored, marksAvailable: available })]);
      cleanup();
    }
  });

  it('keeps embedded Mantinea pending until every named criterion has an explicit placement', () => {
    const c = find('t1iia'), onAssessment = vi.fn();
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} embedded={{ onAssessment }} />);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 0, touched: false });
    choose(0, 0); choose(1, 0);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 0, touched: true, assessmentPending: true });
    choose(2, 0);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 0, marksAvailable: 40, touched: true });
    choose(0, 10); choose(1, 20); choose(2, 10);
    expect(onAssessment.mock.lastCall![0]).toMatchObject({ marksClaimed: 40, marksAvailable: 40, touched: true });
  });

  it.each([false, true])('keeps King Agis guidance unpriced despite old saved ticks, study=%s', async study => {
    const c = find('t1iib'), onGrade = vi.fn(), onFinish = vi.fn();
    expect(c.totalMarks).toBe(10); expect(c.tariffModel.kind).toBe('questionTotal');
    expect(c.answerPresentation).toBe('reference'); expect(reportableTotal(c)).toBe(0);
    const claims = Object.fromEntries(c.rows.map(row => [row.id, 'yes' as const]));
    expect(marksClaimed(c, claims)).toBe(0);
    const saved: SessionResponse = { claims, picks: {}, rubricScores: {}, draft: 'My response', requirementChecks: {}, answerVariantId: null, waysInWork: emptyWaysInWork() };
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={onFinish} onExit={vi.fn()}
      studyReview={study ? { banner: null, topicTitle: () => 'Power and Identity', onCue: vi.fn(), onResponse: vi.fn(), responses: { [c.id]: saved } } : undefined} />);
    reveal(); const guidance = screen.getByLabelText('Published answer guidance');
    await waitFor(() => expect(guidance).toBeVisible());
    for (const row of c.rows) expect(norm(guidance.textContent ?? '')).toContain(norm(row.verbatim));
    expect(within(guidance).queryAllByRole('button')).toHaveLength(0);
    expect(within(guidance).queryAllByRole('checkbox')).toHaveLength(0);
    fireEvent.click(screen.getByRole('button', { name: study ? 'See review summary' : 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith(expect.objectContaining({ cardId: c.id, marksClaimed: 0, marksAvailable: 0 }));
    expect(onFinish).toHaveBeenCalledExactlyOnceWith([expect.objectContaining({ cardId: c.id, marksClaimed: 0, marksAvailable: 0 })]);
  });
});
