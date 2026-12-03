import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/classical-studies/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/classical-studies/ordinary';
import SessionScreen, { marksClaimed, numericPlacementComplete } from '../components/MarkBank/SessionScreen';
import { tariffReconciles } from '../types/markBank';
import proposals from '../scripts/markbank/authoring/reviews/classical-source-approved-followup-20261203/cards.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);
const find = (id: string) => {
  const card = [...HIGHER, ...ORDINARY].find(c => c.id === id);
  if (!card || card.kind !== 'question') throw new Error(`Missing source-reviewed task ${id}`);
  return card;
};
const norm = (value: string) => value.replace(/\s+/g, ' ').trim();
describe('Classical follow-up original tasks and published condition boundaries', () => {
  it.each(proposals)('$id compiles complete source wording and reveals every own marking paragraph', source => {
    const card = find(source.id);
    expect(tariffReconciles(card)).toBe(true);
    for (const [key, value] of Object.entries(source)) {
      if (key === 'coversAsks') expect(card).not.toHaveProperty('coversAsks');
      else expect(card).toHaveProperty(key, value);
    }
    render(<SessionScreen cards={[card]} subjectLabel="Classical Studies" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    // jsdom textContent omits layout spacing between the separate printed part-label blocks.
    // Exact source bytes are checked above; the browser review checks rendered innerText and layout.
    expect((screen.getByTestId('mark-bank-question-text').textContent ?? '').replace(/\s+/g, ''))
      .toBe(source.questionText.replace(/\s+/g, ''));
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    for (const row of card.rows) for (const text of [row.verbatim, row.contextNote].filter(Boolean)) {
      expect(norm(document.body.textContent ?? '')).toContain(norm(text!));
    }
  });
  it.each(['clas-2023-hl-q13', 'clas-2023-hl-q14', 'clas-2023-hl-q16'])('%s enforces the published positive-unit limit on the actual compiled card', id => {
    const card = find(id);
    const fourLow = { p1: 3, p2: 3, p3: 3, p4: 3, quality: 10 };
    expect(numericPlacementComplete(card, fourLow)).toBe(false);
    expect(marksClaimed(card, fourLow)).toBe(10);
    expect(numericPlacementComplete(card, { p1: 15, p2: 0, p3: 15, p4: 15, quality: 10 })).toBe(true);
    expect(marksClaimed(card, { p1: 15, p2: 0, p3: 15, p4: 15, quality: 10 })).toBe(55);
    expect(numericPlacementComplete(card, { p1: 15, p2: 0, p3: 15, p4: 15, quality: 11 })).toBe(false);
    expect(card.totalMarks).toBe(80);
  });
  it('retains the 2024 Ordinary published low-quality ceiling of14 and fixed50', () => {
    const card = find('clas-2024-ol-q13');
    expect(numericPlacementComplete(card, { development: 15, quality: 14 })).toBe(true);
    expect(marksClaimed(card, { development: 15, quality: 14 })).toBe(29);
    expect(numericPlacementComplete(card, { development: 15, quality: 15 })).toBe(false);
    expect(card.totalMarks).toBe(50);
  });
  it.each(proposals.filter(c => c.year === 2026))('$id keeps its own unconditional80 and permitted unit bands', source => {
    const card = find(source.id);
    expect(card.conditionalMarks).toBeUndefined();
    expect(marksClaimed(card, { p1: 15, p2: 15, p3: 15, p4: 15, quality: 20 })).toBe(80);
    expect(numericPlacementComplete(card, { p1: 1, p2: 15, p3: 15, p4: 15, quality: 20 })).toBe(false);
    expect(card.rows.map(r => r.contextNote ?? '').join(' ')).toContain('1-10: Low Quality');
  });
});
