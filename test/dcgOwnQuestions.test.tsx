import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as higher } from '../components/MarkBank/cards/dcg/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/dcg/ordinary';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import type { SecQuestionCard } from '../types/markBank';
import evidence from '../scripts/markbank/audit-20261130/dcg-own-questions-20261202.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(() => { cleanup(); vi.mocked(vaultPdf).mockClear(); });
const cards = [...higher, ...ordinary];
const getCard = (id: string) => {
  const card = cards.find(c => c.id === id);
  if (!card || card.kind !== 'question') throw new Error(`Missing DCG question: ${id}`);
  return card as SecQuestionCard;
};

describe('DCG own questions, necessary geometry and original awards', () => {
  it.each(evidence.cards)('$cardId retains all wording, saved claims and published allocations', item => {
    const card = getCard(item.cardId), old = item.authoredBefore;
    expect([card.id, card.conceptId, card.topicId, card.questionRef, card.questionText, card.stem, card.rows, card.totalMarks, card.tariffModel])
      .toEqual([old.id, old.conceptId, old.topicId, old.questionRef, old.questionText, old.stem, old.rows, old.totalMarks, old.tariffModel]);
    expect(card.questionFigure).toBeUndefined();
    expect(card.sourceMaterial?.regions).toEqual(item.correction.set.sourceMaterial.regions);
    expect(card.sourceMaterial?.transcripts?.[String(old.year === 2017 ? 9 : old.year === 2018 ? 2 : 6)]).toContain(old.questionText);
    expect(marksClaimed(card, {})).toBe(0);
    expect(marksClaimed(card, { [card.rows[0].id!]: 'yes' })).toBe(card.rows[0].marks);
    const full = Object.fromEntries(card.rows.map(row => [row.id!, row.kind === 'criterion' ? row.marks : 'yes' as const]));
    expect(marksClaimed(card, full)).toBe(card.totalMarks);
  });

  it.each(evidence.cards)('$cardId shows its own readable task and keeps every scheme source behind reveal', async item => {
    const card = getCard(item.cardId), onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Design and Communication Graphics" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    const question = screen.getByRole('region', { name: `${card.sourceMaterial!.title} — original print` });
    await waitFor(() => expect(question.textContent).toContain(card.questionText));
    if (card.year === 2017) expect(screen.getByText(/LCD Mount Bracket only — 3 marks\. Use the printed assembly and dimensions as context\./)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    expect(screen.queryByRole('region', { name: `${card.additionalSourceMaterials![1].title} — original print` })).not.toBeInTheDocument();
    expect(vi.mocked(vaultPdf).mock.calls.every(([url]) => !decodeURIComponent(String(url)).includes('/scheme/'))).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const solution = screen.getByRole('region', { name: `${card.additionalSourceMaterials![1].title} — original print` });
    await waitFor(() => expect(within(solution).getByTestId('original-region').textContent).toBe(JSON.stringify(card.additionalSourceMaterials![1].regions)));
    expect(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).toBeInTheDocument();
    expect(onGrade).not.toHaveBeenCalled();
  });

  it('excludes the adjacent asks, preserves the complete parts table and keeps the original one-mark curve allowance', () => {
    for (const item of evidence.cards) {
      const questionText = item.regions.filter(r => r.kind === 'paper').map(r => r.text).join('\n');
      expect(questionText).not.toMatch(/maximum rotation angle|Draw the true shape|Draw the given elevation|Project the end view|Complete the end view by extending/);
    }
    const bracket = evidence.cards.find(c => c.cardId === 'dcg-2017-hl-c5a-7')!;
    expect(bracket.regions.find(r => r.name === '2017-parts-table')!.text).toContain('LCD Mount Pin');
    const curve = getCard('dcg-2024-hl-c2d');
    expect(curve.rows.at(-1)?.permittedMarks).toEqual([0, 1, 3]);
    expect(marksClaimed(curve, { [curve.rows.at(-1)!.id!]: 1 })).toBe(1);
  });

  it('does not award whole-question presentation marks to the 2018 end-view task or restore its old claim', () => {
    const card = getCard('dcg-2018-ol-a4a');
    expect(card.totalMarks).toBe(15);
    expect(card.rows.map(row => row.marks)).toEqual([8, 3, 2, 2]);
    expect(card.rows.some(row => row.verbatim === 'Presentation')).toBe(false);
    expect(marksClaimed(card, { 'dcg-2018-ol-a4a-r5': 'yes' })).toBe(0);
  });
});
