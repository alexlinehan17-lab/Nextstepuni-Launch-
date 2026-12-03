import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS as HIGHER } from '../components/MarkBank/cards/classical-studies/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/classical-studies/ordinary';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { tariffReconciles, type MarkRow } from '../types/markBank';
import proposals from '../scripts/markbank/authoring/reviews/classical-source-approved-next-20261203/cards.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn(() => new Promise(() => {})) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: () => <div /> }));
afterEach(cleanup);
const find = (id: string) => {
  const card = [...HIGHER, ...ORDINARY].find(c => c.id === id);
  if (!card || card.kind !== 'question') throw new Error(`Missing reviewed task ${id}`);
  expect(tariffReconciles(card)).toBe(true);
  return card;
};
const norm = (value: string) => value.replace(/\s+/g, ' ').trim();
const show = (id: string) => {
  const onGrade = vi.fn();
  render(<SessionScreen cards={[find(id)]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
  return onGrade;
};

describe('reviewed Classical Studies 2023–2025 source tasks', () => {
  it.each(proposals)('$id retains its complete own question and reveals every published guide', source => {
    const card = find(source.id);
    expect(card.questionText).toBe(source.questionText);
    expect(card.totalMarks).toBe(source.totalMarks);
    expect(card.rows).toEqual(source.rows);
    expect(card.sourceMaterial).toEqual(source.sourceMaterial);
    expect(card.additionalSourceMaterials).toEqual(source.additionalSourceMaterials);
    show(source.id);
    const sourceRows = source.rows as MarkRow[];
    const distinctiveGuide = sourceRows.find(row => row.contextNote)?.contextNote ?? sourceRows[0].verbatim;
    expect(norm(document.body.textContent ?? '')).not.toContain(norm(distinctiveGuide));
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    for (const row of sourceRows) for (const guide of [row.verbatim, row.contextNote].filter(Boolean)) {
      expect(norm(document.body.textContent ?? '')).toContain(norm(guide!));
    }
  });

  it('scores the repaired 2024 Ordinary power question out of ten while retaining all five choices', () => {
    const card = find('clas-2024-ol-q10a');
    expect(card.totalMarks).toBe(10);
    for (const name of ['Aeneas', 'Odysseus', 'Neoptolemus', 'Jason', 'Creon']) expect(card.questionText).toContain(name);
    expect(card.topicId).toBe('classical-studies-0-0');
    expect(card.additionalTopicIds).toEqual(['classical-studies-1-2']);
    expect(card.rows[0].permittedMarks).toEqual(Array.from({ length: 11 }, (_, i) => i));
    expect(marksClaimed(card, { [card.rows[0].id]: 20 })).toBe(0);
    const onGrade = show(card.id);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /^Award 10 marks for/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 10, marksAvailable: 10 });
  });

  it('keeps the 2023 Ordinary thirty-mark choice separate from the fifty-mark descriptors', () => {
    const card = find('clas-2023-ol-q11b');
    expect(card.totalMarks).toBe(30);
    expect(card.rows.map(row => row.marks)).toEqual([10, 20]);
    expect(marksClaimed(card, Object.fromEntries(card.rows.map(row => [row.id, row.marks])))).toBe(30);
    expect(card.rows.map(row => row.contextNote ?? '').join(' ')).toContain('30');
  });

  it.each(proposals.filter(c => c.level === 'higher'))('$id respects the published development range and fixed eighty marks', source => {
    const card = find(source.id);
    expect(card.totalMarks).toBe(80);
    expect(card.rows.map(row => row.marks)).toEqual([15, 15, 15, 15, 20]);
    for (const row of card.rows.slice(0, 4)) {
      expect(row.permittedMarks).toEqual([0, ...Array.from({ length: 13 }, (_, i) => i + 3)]);
      expect(marksClaimed(card, { [row.id]: 1 })).toBe(0);
      expect(marksClaimed(card, { [row.id]: 2 })).toBe(0);
      expect(marksClaimed(card, { [row.id]: 3 })).toBe(3);
    }
    expect(marksClaimed(card, Object.fromEntries(card.rows.map(row => [row.id, row.marks])))).toBe(80);
    const guide = card.rows.map(row => row.contextNote ?? '').join(' ');
    if (source.year === 2025) {
      expect(guide).toContain('18-20: High Quality');
      expect(guide).toContain('1-12: Low Quality');
      expect(guide).not.toContain('support of their points');
    } else {
      expect(guide).toContain('16-20: High Quality');
      expect(guide).toContain('1-10: Low Quality');
    }
  });
});
