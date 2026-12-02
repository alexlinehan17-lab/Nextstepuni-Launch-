import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import SessionScreen from '../components/MarkBank/SessionScreen';
import MathematicsScalePanel, { mathematicsScaleMarks, type MathematicsScaleCard } from '../components/MarkBank/MathematicsScalePanel';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/maths/ordinary';
import { CARDS as FOUNDATION } from '../components/MarkBank/cards/maths/foundation';
import review from '../scripts/markbank/authoring/reviews/maths-boundaries-20261201/review.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const cards = [...ORDINARY, ...FOUNDATION];
const byId = (id: string) => {
  const card = cards.find(c => c.id === id);
  if (!card || card.kind !== 'question' || !card.mathematicsScale) throw new Error(`Missing reviewed Maths task: ${id}`);
  return card as typeof card & MathematicsScaleCard;
};

describe('Maths own-question source boundaries', () => {
  it.each(review.records)('$cardId opens task-only solution/credit regions followed by complete general rules', async record => {
    const card = byId(record.cardId);
    const scale = card.mathematicsScale;
    expect(scale.schemeRegions).toEqual(record.fields.schemeRegions);
    expect(scale.generalNotesPages).toEqual(record.fields.generalNotesPages);
    const original = record.accepted.review[0];
    expect(card.totalMarks).toBe(original.totalMarks);
    expect(scale.marks).toEqual(original.permittedMarks);
    for (const mark of scale.marks!) expect(mathematicsScaleMarks(card, mark)).toBe(mark);
    expect(mathematicsScaleMarks(card, card.totalMarks + 1)).toBe(0);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Mathematics" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /Open worked solution/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /Open worked solution/ }));
    const dialog = screen.getByRole('dialog');
    for (const [index, page] of [...scale.schemePages, ...scale.generalNotesPages].entries()) {
      if (index) fireEvent.click(within(dialog).getByRole('button', { name: 'Next source page' }));
      const expected = scale.schemePages.includes(page)
        ? record.fields.schemeRegions.filter(region => region.p === page)
        : [{ p: page, r: [0, 0, 1, 1] }];
      const pageRegion = within(dialog).getByRole('region', { name: `Source page ${index + 1} of ${scale.schemePages.length + scale.generalNotesPages.length}` });
      expect(await within(pageRegion).findByTestId('original-region')).toHaveTextContent(JSON.stringify(expected));
      expect(within(dialog).getByRole('button', { name: `Go to source page ${index + 1}` })).toHaveAttribute('aria-current', 'page');
    }
    expect(within(dialog).getByRole('button', { name: 'Next source page' })).toBeDisabled();
    expect(onGrade).not.toHaveBeenCalled();
  });

  it.each(review.records.filter(record => record.questionPanels.length))('$cardId question reader preserves required context and excludes sibling asks', async record => {
    const card = byId(record.cardId);
    expect(card.sourceMaterial?.regions).toEqual(record.fields.sourceRegions);
    render(<SessionScreen cards={[card]} subjectLabel="Mathematics" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Open question pages/ }));
    expect(await within(screen.getByRole('dialog')).findByTestId('original-region')).toHaveTextContent(JSON.stringify(record.fields.sourceRegions));
  });

  it('uses the inspected Q5(c) figure and retains the complete Foundation task and measurement requirement', () => {
    const figure = byId(review.questionCrop.cardId).questionFigure!;
    expect(figure.candId).toBe(review.questionCrop.key);
    expect(createHash('sha256').update(readFileSync(resolve('public', figure.src.slice(1)))).digest('hex')).toBe(review.questionCrop.imageSha256);
    const foundation = byId('maths-2012-fl-p1-project-q6');
    expect(foundation.sourceMaterial?.pages).toEqual([8, 9]);
    expect(foundation.sourceMaterial?.measurementRequired).toBe(true);
    expect(foundation.mathematicsScale.marks).toEqual([0, 15, 19, 22, 25]);
    expect(byId('maths-2012-ol-p1-project-q7-f').sourceMaterial?.measurementRequired).toBe(true);
  });

  it('honours inspected regions in the older step-mark reader as well', async () => {
    const card = byId('maths-2012-ol-p1-project-q5-c');
    const steps: MathematicsScaleCard = { ...card, mathematicsScale: {
      fullCreditMinusOne: false, schemeFileid: card.mathematicsScale.schemeFileid,
      schemePages: [11], schemeRegions: [{ p: 11, r: [0.1, 0.3, 0.9, 0.9] }], generalNotesPages: [24],
      methods: [{ id: 'algebra', label: 'Algebra', components: [{ id: 'solve', label: 'Solve', maximum: 5, attempt: 1 }] }],
    } };
    render(<MathematicsScalePanel card={steps} onSelect={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /Open worked solution/ }));
    const first = within(screen.getByRole('dialog')).getByRole('region', { name: 'Source page 1 of 2' });
    expect(await within(first).findByTestId('original-region')).toHaveTextContent(JSON.stringify(steps.mathematicsScale.schemeRegions));
  });
});
