import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/classical-studies/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/classical-studies/ordinary';
import SessionScreen, { marksClaimed, numericPlacementComplete } from '../components/MarkBank/SessionScreen';
import { tariffReconciles } from '../types/markBank';
import proposals from '../scripts/markbank/authoring/reviews/classical-source-approved-sixteen-20261203/cards.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);
const find = (id: string) => {
  const card = [...HIGHER, ...ORDINARY].find(c => c.id === id);
  if (!card || card.kind !== 'question') throw new Error(`Missing source-reviewed task ${id}`);
  return card;
};
const norm = (value: string) => value.replace(/\s+/g, ' ').trim();
describe('Classical own-year additions and stable-identity Ordinary repairs', () => {
  it.each(proposals.filter(c => c.level === 'ordinary'))('$id retains visible, nonempty original PDF regions', source => {
    const card = find(source.id);
    for (const material of [card.sourceMaterial, ...(card.additionalSourceMaterials ?? [])]) {
      expect(material?.regions?.length).toBeGreaterThan(0);
      for (const region of material!.regions!) {
        const [left, top, right, bottom] = Array.isArray(region) ? region : region.r;
        expect(left).toBeGreaterThanOrEqual(0);
        expect(top).toBeGreaterThanOrEqual(0);
        expect(right).toBeGreaterThan(left);
        expect(bottom).toBeGreaterThan(top);
        expect(right).toBeLessThanOrEqual(1);
        expect(bottom).toBeLessThanOrEqual(1);
      }
    }
  });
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
  it.each(proposals.filter(c => c.level === 'higher'))('$id enforces its own three-unit and quality boundary on the compiled card', source => {
    const card = find(source.id), limit = card.year === 2025 ? 12 : 10;
    expect(numericPlacementComplete(card, { p1: 3, p2: 3, p3: 3, p4: 3, quality: limit })).toBe(false);
    expect(marksClaimed(card, { p1: 3, p2: 3, p3: 3, p4: 3, quality: limit })).toBe(limit);
    for (const omitted of ['p1', 'p2', 'p3', 'p4']) {
      const claims = { p1: 15, p2: 15, p3: 15, p4: 15, [omitted]: 0, quality: limit };
      expect(numericPlacementComplete(card, claims)).toBe(true);
      expect(marksClaimed(card, claims)).toBe(45 + limit);
      expect(numericPlacementComplete(card, { ...claims, quality: limit + 1 })).toBe(false);
    }
    expect(card.totalMarks).toBe(80);
  });
  it.each(proposals.filter(c => c.level === 'ordinary' && c.totalMarks === 30))('$id retains two separately assessed development units and own-year guidance', source => {
    const card = find(source.id);
    expect(card.conditionalMarks).toBeUndefined();
    expect(card.rows.map(row => row.marks)).toEqual([10, 10, 10]);
    expect(marksClaimed(card, { p1: 10, p2: 7, quality: 8 })).toBe(25);
    expect(numericPlacementComplete(card, { p1: 10, p2: 7, quality: 8 })).toBe(true);
    expect(numericPlacementComplete(card, { p1: 8, p2: 7, quality: 8 })).toBe(false);
    expect(card.rows[0].contextNote?.includes('(more generalised)')).toBe(card.year === 2026);
    expect(card.rows[0].contextNote?.includes('11biii')).toBe(card.year === 2025);
  });
  it.each(proposals.filter(c => c.level === 'ordinary' && c.totalMarks === 50))('$id retains flexible development, full50 and only its own combined descriptor table', source => {
    const card = find(source.id);
    expect(card.conditionalMarks).toBeUndefined();
    expect(card.rows.map(row => row.marks)).toEqual([30, 20]);
    expect(numericPlacementComplete(card, { development: 30, quality: 20 })).toBe(true);
    expect(marksClaimed(card, { development: 30, quality: 20 })).toBe(50);
    expect(numericPlacementComplete(card, { development: 0, quality: 0 })).toBe(true);
    expect(numericPlacementComplete(card, {})).toBe(false);
    expect(card.rows[1].contextNote?.includes('Descriptors for overall marks')).toBe(card.year === 2025);
    expect(card.rows[1].contextNote).toContain('1-14 marks: Low Quality');
  });
});
