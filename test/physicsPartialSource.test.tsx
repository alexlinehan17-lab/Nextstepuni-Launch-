import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS } from '../components/MarkBank/cards/physics/ordinary';
import type { SecQuestionCard } from '../types/markBank';
import evidence from '../scripts/markbank/audit-20261130/physics-2013-own-question-20261202.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = CARDS.find(c => c.id === evidence.cardId) as SecQuestionCard;

describe('Physics 2013 own question and independent partial-credit route', () => {
  it('keeps the original question and common stem, with only its own paper and scheme regions', async () => {
    expect(card.questionText).toBe('What measurements did the student take?');
    expect(card.totalMarks).toBe(12);
    expect(card.sourceMaterial?.regions).toEqual(evidence.binding.regions);
    expect(card.sourceMaterial?.sourceFileid).toBe('LC021GLP000EV');
    expect(card.additionalSourceMaterials?.[0].regions).toEqual(evidence.correction.set.additionalSourceMaterials[0].regions);
    expect(evidence.regions.map(r => r.text).join('\n')).not.toMatch(/\(i\)|\(iii\)|\(iv\)|thermistor/);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Physics" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').at(-1)?.textContent).toBe(JSON.stringify(card.additionalSourceMaterials![0].regions)));
    expect(onGrade).not.toHaveBeenCalled();
  });

  it('awards the published partial six once and never adds separate methods together', () => {
    expect(card.rows.map(r => [r.id, r.marks, r.route])).toEqual([
      ['r1', 6, 'angles'], ['r2', 6, 'angles'], ['r3', 6, 'depths'],
      ['r4', 6, 'depths'], ['r5', 12, 'critical-angle'], ['r6', 6, 'partial'],
    ]);
    expect(card.rows[5].alone).toBe(true);
    for (const [claims, expected] of [
      [{}, 0], [{ r6: 'yes' }, 6], [{ r1: 'yes', r6: 'yes' }, 6],
      [{ r1: 'yes', r3: 'yes' }, 6], [{ r1: 'yes', r2: 'yes', r6: 'yes' }, 12],
      [{ r3: 'yes', r4: 'yes' }, 12], [{ r5: 'yes', r6: 'yes' }, 12],
    ] as const) expect(marksClaimed(card, claims)).toBe(expected);
  });
});
