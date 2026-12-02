import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/ordinary';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { isPointCard, tariffReconciles } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = (part: string) => {
  const found = CARDS.find(c => c.id === `clas-2010-ol-${part}`);
  if (!found || !isPointCard(found)) throw new Error(`Missing card ${part}`);
  return found;
};
const parts = ['t8ia-identify', 't8ia-location', 't8ib', 't8ic', 't8id', 't8iiia', 't8iiic', 't8iiid'];

describe('2010 Ordinary temple tasks keep their own sources and published awards', () => {
  it('keeps naming and locating the temple separate at five marks each', () => {
    const identity = card('t8ia-identify'), location = card('t8ia-location');
    expect(identity.questionText).toBe('Identify the temple shown in Photograph A on Paper X');
    expect(location.questionText).toBe('and say where it is located.');
    expect(location.stem).toBe('the temple shown in Photograph A on Paper X');
    expect(identity.rows[0].verbatim).toBe('The Parthenon');
    expect(location.rows[0].verbatim).toBe('Acropolis (5) or Athens (5).');
    for (const c of [identity, location]) {
      expect(marksClaimed(c, {})).toBe(0);
      expect(marksClaimed(c, { answer: 'yes' })).toBe(5);
      expect(c.additionalSourceMaterials!.at(-1)!.regions).toHaveLength(3);
    }
  });

  it('awards the first valid architectural feature seven, then six each, in any order', () => {
    const c = card('t8ic'), group = c.rows[0].group!;
    expect(group.perOptionSteps).toEqual([7, 6, 6, 6]);
    expect(c.rows[0].openList).toBe(true);
    for (let mask = 0; mask < 1 << group.options.length; mask++) {
      const picked = group.options.map((_, i) => i).filter(i => mask & (1 << i));
      const expected = [0, 7, 13, 19, 25][Math.min(4, picked.length)];
      expect(marksClaimed(c, {}, { features: picked })).toBe(expected);
      expect(marksClaimed(c, {}, { features: [...picked].reverse() })).toBe(expected);
    }
    expect(marksClaimed(c, {}, { features: [-1, -2, -3, -4] })).toBe(25);
    expect(marksClaimed(c, {}, { features: [9, -1, 0, -2] })).toBe(25);
    expect(marksClaimed(c, {}, { features: [9, 9, 9] })).toBe(7);
    expect(marksClaimed(c, {}, { features: [999] })).toBe(0);
    expect(group.options).toContain('styobate');
  });

  it('accepts a valid unlisted Ionic feature and caps movement at two points', () => {
    const ionic = card('t8id'), movement = card('t8iiic');
    expect(ionic.rows[0].openList).toBe(true);
    expect(movement.rows[0].openList).toBe(true);
    expect(marksClaimed(ionic, {}, { features: [-1] })).toBe(10);
    expect(marksClaimed(ionic, {}, { features: [0, -1] })).toBe(10);
    expect(marksClaimed(movement, {}, { features: [0] })).toBe(10);
    expect(marksClaimed(movement, {}, { features: [0, -1] })).toBe(20);
    expect(marksClaimed(movement, {}, { features: [0, 1, 2, -1] })).toBe(20);
    expect(marksClaimed(movement, {}, { features: [0, 0, 999] })).toBe(10);
    expect(marksClaimed(movement, {}, { features: [] })).toBe(0);
  });

  it.each(parts)('%s reveals only its own guidance and the applicable general instruction', async part => {
    const c = card(part), source = c.additionalSourceMaterials!.at(-1)!;
    expect(tariffReconciles(c)).toBe(true);
    expect(source.documentKind).toBe('scheme');
    expect(source.pages).toEqual([15, 3]);
    expect(source.sourceFileid).toBe('LC008GLP000EV');
    expect(c.additionalSourceMaterials![0].attribution).toContain('G. Richter, Phaidon Press.');
    const onGrade = vi.fn();
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').map(e => e.textContent))
      .toEqual(source.pages.map(page => JSON.stringify(source.regions!.filter(region => !Array.isArray(region) && region.p === page)))));
    expect(onGrade).not.toHaveBeenCalled();
  });
});
