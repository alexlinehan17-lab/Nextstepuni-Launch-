import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as higher } from '../components/MarkBank/cards/french/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/french/ordinary';
import { FRENCH_CLOZE_CARDS as gaps } from '../components/MarkBank/cards/french/cloze';
import { isPointCard, tariffReconciles } from '../types/markBank';
import { frenchMarks } from '../components/MarkBank/frenchRubric';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import evidence from '../scripts/markbank/audit-20261130/french-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: { p: number; r?: number[] }[] }) =>
  <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(() => { cleanup(); vi.mocked(vaultPdf).mockClear(); });
const card = (id: string) => {
  const c = [...higher, ...ordinary].find(c => c.id === id);
  if (!c) throw new Error(`Missing French card ${id}`);
  return c;
};
const show = (id: string, onGrade = vi.fn()) => render(<SessionScreen cards={[card(id)]} subjectLabel="French" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
const reveal = () => fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
const letters = evidence.cards.filter(c => c.collection === 'legacy');

describe('French original-source audit', () => {
  it.each(evidence.cards)('$cardId retains identity, topic, whole-task marks and a reconciled tariff', item => {
    const c = card(item.cardId);
    expect([c.id, c.questionRef, c.topicId, c.totalMarks]).toEqual([item.before.id, item.before.questionRef, item.before.topicId, item.before.totalMarks]);
    expect(tariffReconciles(c)).toBe(true);
  });

  it.each(letters)('$cardId scores ten independent gaps, including the published transcription deduction', item => {
    const c = card(item.cardId);
    if (!isPointCard(c)) throw new Error('Expected whole-letter point card');
    expect(c.rows).toHaveLength(10);
    expect(c.taskGroups?.map(g => g.sourceCardId)).toEqual(gaps.filter(g => g.year === c.year).map(g => g.id));
    expect(marksClaimed(c, { 'gap-1': 3, 'gap-2': 2, 'gap-3': 1 })).toBe(5);
    expect(marksClaimed(c, Object.fromEntries(c.rows.map(r => [r.id, 3])))).toBe(30);
    expect(marksClaimed(c, Object.fromEntries(c.rows.map(r => [r.id, 2])))).toBe(20);
    expect(marksClaimed(c, { 'r-1': 'yes' }, { 'r-1': [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] })).toBe(0);
    expect(c.questionText).toBe(item.before.questionText);
  });

  it.each(letters)('$cardId displays its complete printed letter and word bank before revealing answers', async item => {
    const c = card(item.cardId), crop = item.crops[0];
    const grade = vi.fn();
    show(c.id, grade);
    const area = screen.getByRole('region', { name: `${c.sourceMaterial!.title} — original print` });
    expect(await within(area).findByTestId('original-region')).toHaveTextContent(JSON.stringify([{ p: 12, r: crop.region }]));
    expect(screen.queryByTestId('mark-bank-question-text')).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /^Award/ })).not.toBeInTheDocument();
    expect(crop.sourceText.match(/_{3,}/g)).toHaveLength(10);
    reveal();
    expect(screen.getAllByRole('button', { name: /^Award 2 marks/ })).toHaveLength(10);
    expect(screen.queryByRole('button', { name: /^Award 1 marks/ })).not.toBeInTheDocument();
    if (!isPointCard(c)) throw new Error('Expected whole-letter point card');
    fireEvent.click(screen.getByRole('button', { name: `Award 2 marks for ${c.rows[1].verbatim}` }));
    expect(screen.getByRole('button', { name: `Award 2 marks for ${c.rows[1].verbatim}` })).toHaveAttribute('aria-pressed', 'true');
    expect(vi.mocked(vaultPdf).mock.calls.every(([url]) => !decodeURIComponent(String(url)).includes('/scheme/'))).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(grade).toHaveBeenCalledWith(expect.objectContaining({ cardId: c.id, marksClaimed: 2, marksAvailable: 30 }));
  });

  it.each(evidence.cards.filter(c => c.collection === 'writing' && c.crops.length))('$cardId opens only its own complete task, preserving the word count', async item => {
    const c = card(item.cardId), crop = item.crops[0];
    show(c.id);
    expect(await screen.findByTestId('original-region')).toHaveTextContent(JSON.stringify([{ p: crop.pdfPage, r: crop.region }]));
    expect(crop.sourceText.replace(/\s+/g, ' ')).toContain('(75 mots environ)');
    expect(crop.sourceText).not.toMatch(/Question\s+[246]/);
    fireEvent.click(screen.getByRole('button', { name: 'Enlarge printed pages' }));
    expect(within(screen.getByRole('dialog')).queryByRole('button', { name: 'Next page' })).not.toBeInTheDocument();
  });

  it('shows the five message descriptions and 3+2 guidance once, with three independent chosen-point controls', () => {
    const c = card('fr-2025-ol-writing-b2a');
    show(c.id);
    expect(screen.queryByLabelText('Accepted answers and partial credit')).not.toBeInTheDocument();
    reveal();
    const guide = screen.getByLabelText('Accepted answers and partial credit');
    expect(within(guide).getByText('Com5 You will meet her / at the library.')).toBeInTheDocument();
    expect(screen.getAllByText('Two parts required for 5 marks (3 + 2)')).toHaveLength(1);
    expect(screen.getAllByText('Com1 You went for a walk / this morning.')).toHaveLength(1);
    expect(within(guide).queryByRole('button')).not.toBeInTheDocument();
    for (const ordinal of ['first', 'second', 'third']) {
      fireEvent.click(screen.getByRole('button', { name: `Set Communication · ${ordinal} point you chose to 5 marks` }));
    }
    expect(screen.getAllByText('15 / 30').length).toBeGreaterThan(0);
    expect(screen.getByLabelText('Language mark')).toBeInTheDocument();
  });

  it('identifies gap 5 before reveal, retains the complete letter reader and preserves 0/2/3 scoring', async () => {
    const c = gaps.find(c => c.id === 'fr-2010-ol-cloze-b1a-gap-5')!;
    show(c.id);
    expect(screen.getByText(/Practise: Gap \[5\] only/)).toBeInTheDocument();
    expect(screen.getByTestId('mark-bank-question-text')).toHaveTextContent('à faire ________ [5] les soirs.');
    expect(screen.queryByText('5. tous')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /Read Original letter/i }));
    expect(await within(screen.getByRole('dialog')).findByTestId('original-region')).toHaveTextContent('"p":10');
    expect(frenchMarks(c, { 'french:row:r1': 2 })).toBe(2);
    expect(frenchMarks(c, { 'french:row:r1': 1 })).toBe(0);
  });
});
