import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as higher } from '../components/MarkBank/cards/dcg/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/dcg/ordinary';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import evidence from '../scripts/markbank/audit-20261130/dcg-original-solutions.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region, rotation }: { region: { p: number }[]; rotation?: number }) =>
  <div data-testid="original-drawing" data-rotation={rotation}>{JSON.stringify(region)}</div> }));
afterEach(() => { cleanup(); vi.mocked(vaultPdf).mockClear(); });
const card = (id: string) => {
  const c = [...higher, ...ordinary].find(c => c.id === id);
  if (!c || c.kind !== 'question') throw new Error(`Missing DCG question card ${id}`);
  return c;
};
const show = (id: string) => render(<SessionScreen cards={[card(id)]} subjectLabel="Design and Communication Graphics" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

describe('DCG official completed drawings', () => {
  it('keeps every card’s typed assessed task beside its complete shared question figure', () => {
    const cards = [...higher, ...ordinary];
    expect(cards).toHaveLength(1284);
    for (const c of cards) {
      if (c.kind !== 'question') throw new Error(`Unexpected DCG kind: ${c.id}`);
      if (c.questionFigure) expect(c.questionFigure.includesPrompt, c.id).toBe(false);
      else {
        expect(c.sourceMaterial?.kind, c.id).toBe('source-question');
        expect(c.sourceMaterial?.displayInline, c.id).toBe(true);
        expect(c.sourceMaterial?.regions?.length, c.id).toBeGreaterThan(0);
      }
      expect(c.questionText.trim(), c.id).not.toBe('');
    }
  });
  it.each(evidence.cards)('$cardId preserves its original question, figure, marking steps and saved claims', item => {
    const c = card(item.cardId);
    expect([c.questionText, c.stem, c.questionRef, c.totalMarks, c.tariffModel]).toEqual([item.before.questionText, item.before.stem, item.before.questionRef, item.before.totalMarks, item.before.tariffModel]);
    expect(c.rows).toEqual(item.before.rows);
    expect(c.questionFigure?.candId).toBe(item.before.questionFigureKey);
    expect(marksClaimed(c, { [c.rows[0].id!]: 'yes' })).toBe(c.rows[0].marks);
    expect(marksClaimed(c, Object.fromEntries(c.rows.map(r => [r.id, 'yes'])))).toBe(c.totalMarks);
  });

  it.each(evidence.cards)('$cardId reveals the original drawing on PDF page 18 with the correct scheme route and orientation', async item => {
    const c = card(item.cardId), source = c.additionalSourceMaterials![0];
    show(c.id);
    expect(screen.getByTestId('mark-bank-question-text')).toHaveTextContent(c.questionText);
    expect(screen.queryByRole('region', { name: `${source.title} — original print` })).not.toBeInTheDocument();
    expect(vi.mocked(vaultPdf).mock.calls.every(([url]) => !decodeURIComponent(String(url)).includes('/scheme/'))).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const area = screen.getByRole('region', { name: `${source.title} — original print` });
    const drawing = await within(area).findByTestId('original-drawing');
    expect(drawing).toHaveTextContent('[{"p":18}]');
    expect(drawing).toHaveAttribute('data-rotation', String(c.year === 2010 ? 90 : 0));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`papers/lc/design-and-communication-graphics/${c.year}/scheme/${source.sourceFileid}.pdf`))).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Enlarge printed pages' }));
    expect(within(screen.getByRole('dialog')).getByTestId('original-drawing')).toHaveTextContent('[{"p":18}]');
    expect(within(screen.getByRole('dialog')).queryByRole('button', { name: 'Next page' })).not.toBeInTheDocument();
  });

  it('keeps the original 2010 contour map in its Section A booklet before revealing the solution', async () => {
    show('dcg-2010-ol-c1c');
    fireEvent.click(screen.getByRole('button', { name: /Read Contour Map/i }));
    const map = await within(screen.getByRole('dialog')).findByTestId('original-drawing');
    expect(map).toHaveTextContent('[{"p":3}]');
    expect(map).toHaveAttribute('data-rotation', '270');
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('/2010/paper/LC562GLP014EV.pdf'))).toBe(true);
    expect(vi.mocked(vaultPdf).mock.calls.every(([url]) => !decodeURIComponent(String(url)).includes('/scheme/'))).toBe(true);
  });
});
