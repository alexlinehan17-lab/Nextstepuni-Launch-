import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import SessionScreen, { claimableTotal, marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as higher } from '../components/MarkBank/cards/engineering/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/engineering/ordinary';
import { isPointCard } from '../types/markBank';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: { p: number; r?: [number, number, number, number] }[] }) =>
  <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const card = (id: string) => {
  const found = [...higher, ...ordinary].find(c => c.id === id);
  if (!found || !isPointCard(found)) throw new Error(`Missing point card ${id}`);
  return found;
};
const show = (id: string) => render(<SessionScreen cards={[card(id)]} subjectLabel="Engineering" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
const reveal = () => fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));

describe('Engineering original source and scoring audit', () => {
  it.each([['i', 10], ['ii', 4], ['iii', 4]] as const)('shows the complete original stress/strain data for part %s', async (part, total) => {
    const id = `eng-2022-hl-q3-b-${part}`;
    const c = card(id);
    expect(c.totalMarks).toBe(total);
    expect(c.kind === 'question' ? c.questionFigure : undefined).toBeUndefined();
    expect(c.sourceMaterial).toMatchObject({ kind: 'source-question', displayInline: true, pages: [5] });
    const r = c.sourceMaterial!.regions![0];
    if (Array.isArray(r)) throw new Error('Expected a page-specific source region');
    expect(r.p).toBe(5);
    expect(r.r[0]).toBeCloseTo(50 / 595.219970703125, 7);
    expect(r.r[1]).toBeCloseTo(275 / 842, 7);
    expect(r.r[2]).toBeCloseTo(565 / 595.219970703125, 7);
    expect(r.r[3]).toBeCloseTo(560 / 842, 7);
    show(id);
    expect(await screen.findByTestId('original-region')).toBeInTheDocument();
    expect(screen.getByText(`Practise: ${c.questionRef} only.`)).toBeInTheDocument();
    expect(screen.queryByTestId('mark-bank-question-text')).not.toBeInTheDocument();
  });

  it('keeps the modulus answers separately priced and the worked graph behind reveal', () => {
    const c = card('eng-2022-hl-q3-b-iii');
    expect(c.rows.map(r => [r.id, r.verbatim, r.marks])).toEqual([
      ['r-1', 'Young’s Modulus of elasticity for metal A = 260 kN/mm²', 2],
      ['r-2', 'Young’s Modulus of elasticity for metal B = 60 kN/mm²', 2],
    ]);
    show('eng-2022-hl-q3-b-i');
    const graph = card('eng-2022-hl-q3-b-i').figure!;
    expect(screen.queryByAltText(graph.alt)).not.toBeInTheDocument();
    reveal();
    expect(screen.getByAltText(graph.alt)).toBeInTheDocument();
  });

  it.each(['work-holding-methods', 'cad-cam-advantages'])('awards either first correct %s answer 3, then 5 for both', row => {
    const c = card('eng-2017-ol-q6-c-ii');
    expect(claimableTotal(c)).toBe(5);
    expect(marksClaimed(c, {}, { [row]: [0] })).toBe(3);
    expect(marksClaimed(c, {}, { [row]: [1] })).toBe(3);
    expect(marksClaimed(c, {}, { [row]: [0, 1] })).toBe(5);
    expect(marksClaimed(c, {}, { [row]: [1, 0, 1, 999] })).toBe(5);
  });

  it('keeps the lathe alternatives exclusive and ignores retired fixed-price claims', () => {
    const c = card('eng-2017-ol-q6-c-ii');
    expect(c.questionText).toContain('\n\nOR\n\n');
    expect(marksClaimed(c, {}, { 'work-holding-methods': [0, 1], 'cad-cam-advantages': [0, 1] })).toBe(5);
    expect(marksClaimed(c, { 'r-1': 'yes', 'r-2': 'yes', 'r-3': 'yes', 'r-4': 'yes' })).toBe(0);
    show(c.id); reveal();
    expect(screen.queryByText(/this card holds this part of both branches/i)).not.toBeInTheDocument();
    expect(screen.getByText(/The scheme awards 3 \+ 2 marks/)).toBeInTheDocument();
  });

  it.each(['compression-moulding', 'vacuum-forming', 'injection-moulding'])('pairs the %s description with its own component', process => {
    const c = card('eng-2014-ol-q5-a-ii');
    expect(claimableTotal(c)).toBe(12);
    expect(marksClaimed(c, { [process + '-process']: 'yes' })).toBe(9);
    expect(marksClaimed(c, { [process + '-component']: 'yes' })).toBe(3);
    expect(marksClaimed(c, { [process + '-process']: 'yes', [process + '-component']: 'yes' })).toBe(12);
    const other = process === 'injection-moulding' ? 'compression-moulding' : 'injection-moulding';
    expect(marksClaimed(c, { [process + '-process']: 'yes', [other + '-component']: 'yes' })).toBeLessThan(12);
    expect(marksClaimed(c, {}, { 'r-1': [0], 'r-2': [2] })).toBe(0);
    const description = c.rows.find(r => r.id === process + '-process')!;
    expect(description.verbatim).toContain('\n');
  });

  it('shows each photovoltaic heading once while retaining 8 versus 4+4 scoring', () => {
    const c = card('eng-2020-hl-q8-c-ii');
    expect(c.questionText).toContain('\n\nOR\n\n');
    expect(marksClaimed(c, { 'r-1': 'yes' })).toBe(8);
    expect(marksClaimed(c, {}, { 'r-2': [0] })).toBe(4);
    expect(marksClaimed(c, {}, { 'r-2': [0], 'r-3': [0] })).toBe(8);
    expect(marksClaimed(c, { 'r-1': 'yes' }, { 'r-2': [0], 'r-3': [0] })).toBe(8);
    show(c.id); reveal();
    expect(screen.getAllByText('Advantages of photovoltaic (PV) panels')).toHaveLength(1);
    expect(screen.getAllByText('Disadvantages of photovoltaic panels')).toHaveLength(1);
  });

  it.each([
    ['eng-2014-ol-q5-a-ii', 2014, 'LC027GLP000EV', 4],
    ['eng-2017-ol-q6-c-ii', 2017, 'LC027GLP000EV', 7],
    ['eng-2020-hl-q8-c-ii', 2020, 'LC027ALP000EV', 11],
  ] as const)('opens the exact original question for %s', async (id, year, file, page) => {
    vi.mocked(vaultPdf).mockClear();
    show(id);
    fireEvent.click(screen.getByRole('button', { name: /Read Original question/i }));
    const region = JSON.parse((await screen.findByTestId('original-region')).textContent!);
    expect(region[0].p).toBe(page);
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`papers/lc/engineering/${year}/paper/${file}.pdf`))).toBe(true);
  });
});
