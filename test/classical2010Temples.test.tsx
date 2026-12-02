import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { CARDS } from '../components/MarkBank/cards/classical-studies/higher';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { isPointCard, tariffReconciles } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = (part: string) => {
  const found = CARDS.find(c => c.id === `clas-2010-hl-${part}`);
  if (!found || !isPointCard(found)) throw new Error(`Missing card ${part}`);
  return found;
};

describe('2010 Higher temple tasks preserve their own source and awards', () => {
  it('keeps independently priced purpose/location answers apart', () => {
    const purpose = card('t8iiib-purpose'), location = card('t8iiib-location');
    expect(purpose.questionText).not.toContain('located');
    expect(location.questionText).not.toContain('purpose');
    expect(purpose.rows[0].verbatim).toBe('Acted as a pillar (column)');
    expect(location.rows[0].verbatim).toBe('in the Erectheion.');
    for (const c of [purpose, location]) {
      expect(c.stem).toBe('Photograph C on Paper X.');
      expect(marksClaimed(c, {})).toBe(0);
      expect(marksClaimed(c, { response: 'yes' })).toBe(5);
      expect(c.sourceMaterial!.regions).toHaveLength(1);
      expect(c.additionalSourceMaterials!.at(-1)!.regions).toHaveLength(2);
    }
  });

  it('caps different architectural features at the published three or four awards', () => {
    for (const [part, limit] of [['t8iiic', 3], ['t8iva', 4]] as const) {
      const c = card(part), row = c.rows[0];
      expect(row.openList).toBe(true);
      const options = row.group!.options;
      for (let mask = 0; mask < 1 << options.length; mask++) {
        const picked = options.map((_, i) => i).filter(i => mask & (1 << i));
        expect(marksClaimed(c, {}, { features: picked })).toBe(Math.min(picked.length, limit) * 5);
      }
      expect(marksClaimed(c, {}, { features: [0, 0, 0] })).toBe(5);
      expect(marksClaimed(c, {}, { features: [999] })).toBe(0);
      expect(marksClaimed(c, {}, { features: [-1, -2] })).toBe(10);
    }
    expect(card('t8iva').rows[0].group!.options.filter(x => /\b(?:cella|naos)\b/.test(x))).toEqual(['a cella (naos)', 'two rows of columns inside the cella']);
  });

  it('permits only the printed partial/full period awards', () => {
    const c = card('t8ivc');
    for (const value of [0, 3, 5]) expect(marksClaimed(c, { response: value })).toBe(value);
    for (const value of [-1, 1, 2, 4, 6]) expect(marksClaimed(c, { response: value })).toBe(0);
    expect(c.rows[0].contextNote).toContain('3 marks = Classical');
  });

  it.each(['t8iiia', 't8iiib-purpose', 't8iiib-location', 't8iiic', 't8iva', 't8ivc'])('%s opens only its original guidance after reveal', async part => {
    const c = card(part), source = c.additionalSourceMaterials!.at(-1)!;
    expect(tariffReconciles(c)).toBe(true);
    expect(source.documentKind).toBe('scheme');
    expect(source.sourceFileid).toBe('LC008ALP000EV');
    const onGrade = vi.fn();
    render(<SessionScreen cards={[c]} subjectLabel="Classical Studies" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getByTestId('original-region').textContent).toBe(JSON.stringify(source.regions)));
    expect(onGrade).not.toHaveBeenCalled();
  });
});
