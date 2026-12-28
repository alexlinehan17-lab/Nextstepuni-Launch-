import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as HIGHER } from '../components/MarkBank/cards/physics/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/physics/ordinary';
import type { SecQuestionCard } from '../types/markBank';
import evidence from '../scripts/markbank/audit-20261130/physics-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const find = (id: string) => [...HIGHER, ...ORDINARY].find(card => card.id === id) as SecQuestionCard;

describe('Physics original-task boundaries, necessary context and published marks', () => {
  it.each(evidence.cards)('$cardId preserves its identity, question and tariff with only its own original regions', async item => {
    const card = find(item.cardId);
    expect(card.questionText).toBe(item.authoredBefore.questionText);
    const paper = item.publishedSources.find(source => source.path.includes('/paper/'))!;
    expect(paper.matchesInspectedOriginal).toBe(true);
    expect(card.sourceMaterial?.sourceFileid).toBe(card.paperFileid);
    expect(paper.path).toBe(`papers/lc/physics/${card.year}/paper/${card.sourceMaterial!.sourceFileid}.pdf`);
    expect(paper.sha256).toBe(item.regions.find(region => region.kind === 'paper')!.sha256);
    expect(card.totalMarks).toBe(item.authoredBefore.totalMarks);
    expect(card.tariffModel).toEqual(item.authoredBefore.tariffModel);
    expect(card.sourceMaterial?.regions).toEqual(item.regions.filter(r => r.kind === 'paper').map(r => r.region));
    expect(card.additionalSourceMaterials?.[0].regions).toEqual(item.regions.filter(r => r.kind === 'scheme').map(r => r.region));
    expect(marksClaimed(card, {})).toBe(0);
    render(<SessionScreen cards={[card]} subjectLabel="Physics" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => expect(screen.getAllByTestId('original-region').at(-1)?.textContent).toBe(JSON.stringify(card.additionalSourceMaterials![0].regions)));
  });

  it('keeps the original data and graph setup without the neighbouring questions or answers', () => {
    const boyle = find('phys-2026-hl-q1-iv');
    const text = boyle.sourceMaterial!.transcripts![2];
    expect(text).toContain('(iii) Draw a suitable graph to show the relationship between the pressure and the volume of the gas.');
    expect(text).toContain('(iv) Explain how your graph verifies Boyle’s law.');
    expect(text).not.toContain('(v)');
    expect(text).toContain('100   120   140   160   180   220');
    const gravity = find('phys-2026-ol-q1-vi');
    expect(gravity.figure).toBeUndefined();
    expect(gravity.sourceMaterial!.regions).toHaveLength(3);
    expect(gravity.sourceMaterial!.transcripts![2]).toContain('0.36   0.38   0.39   0.40   0.41   0.43');
    expect(gravity.rows.map(row => [row.verbatim, row.marks])).toEqual([['labelled axis', 3], ['points plotted', 6], ['line of best fit', 3]]);
    const steam = find('phys-2026-hl-q4-vi-b');
    expect(steam.sourceMaterial!.transcripts![5]).toContain('final mass of calorimeter + water + condensed steam (g)  145.8');
    expect(steam.sourceMaterial!.transcripts![5]).not.toMatch(/\([ac]\)/);
  });

  it('retains the two published passage headings, every word and the explicit four-mark partial answer', () => {
    const card = find('phys-2017-ol-q11-h');
    const before = evidence.cards.find(item => item.cardId === card.id)!.authoredBefore;
    expect(card.stem?.split(/\s+/)).toEqual(before.stem.split(/\s+/));
    expect(card.stem).toContain('Home\n\nThe electricity');
    expect(card.stem).toContain('\n\nMaking the Connection – Plugs and Cable Colours\n\n');
    expect(card.stem).toContain('\n\n(Adapted from');
    expect([...HIGHER, ...ORDINARY].filter(item => item.stem?.includes('\n')).map(item => item.id)).toEqual([card.id]);
    for (const mark of [0, 4, 7]) expect(marksClaimed(card, { r1: mark })).toBe(mark);
    for (const mark of [1, 2, 3, 5, 6, 8]) expect(marksClaimed(card, { r1: mark })).toBe(0);
    expect(marksClaimed(card, { r1: 'yes' })).toBe(7);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Physics" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    const passage = screen.getByText((_, element) => element?.tagName === 'P' && element.textContent === card.stem);
    expect(passage).toHaveStyle({ whiteSpace: 'pre-line' });
    expect(passage.textContent?.split('\n\n')).toHaveLength(5);
    fireEvent.click(screen.getByRole('button', { name: /Award 4 marks for/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 4, marksAvailable: 7 });
  });

  it('permits only totals produced by the printed 6+3+3 award and minus-one label rule', () => {
    const card = find('phys-2023-ol-q2-i');
    expect(card.rows[0].contextNote).toContain('[–1 if no label present on diagram]');
    for (const mark of [0, 5, 6, 8, 9, 11, 12]) expect(marksClaimed(card, { 'apparatus-diagram': mark })).toBe(mark);
    for (const mark of [1, 2, 3, 4, 7, 10, 13]) expect(marksClaimed(card, { 'apparatus-diagram': mark })).toBe(0);
    expect(marksClaimed(card, { r1: 'yes' }, { r1: [0, 1, 2] })).toBe(0);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Physics" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /Award 11 marks for/ }));
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(onGrade).toHaveBeenCalledExactlyOnceWith({ cardId: card.id, grade: 'got', marksClaimed: 11, marksAvailable: 12 });
  });
});

describe('Physics awards shared across steps', () => {
  it('keeps the printed explanation, example and diagram award for interference', () => {
    const card = find('phys-2013-ol-q7-a-iii');
    expect(card.rows[0].verbatim).toContain('two waves (crests/troughs/curves) meet and add');
    expect(card.rows[0].verbatim).toContain('example of interference');
    expect(card.rows[0].contextNote).toContain('full marks may be obtained from a diagram');
    expect(card.rows[0].permittedMarks).toEqual([0, 3, 6, 9]);
    expect(marksClaimed(card, { r1: 6 })).toBe(6);
    expect(marksClaimed(card, { r1: 8 })).toBe(0);
  });

  it('prices one Doppler diagram and one direction, with the printed deduction for missing labels', () => {
    const card = find('phys-2017-ol-q8-iv');
    expect(card.rows.map(r => r.route)).toEqual(['approaching', 'receding']);
    for (const row of card.rows) {
      expect(row.permittedMarks).toEqual([0, 1, 3, 4, 6, 7, 9, 10, 12]);
      expect(row.verbatim).toContain('moving wave source');
      expect(row.contextNote).toContain('no labels deduct 2');
    }
    expect(marksClaimed(card, { r3: 7, r5: 10 })).toBe(7);
    expect(marksClaimed(card, { r3: 0, r5: 10 })).toBe(10);
  });

  it('limits the apparatus deduction to the first six marks of the vibrating string method', () => {
    const card = find('phys-2012-hl-q3-method');
    expect(card.rows.map(r => r.marks)).toEqual([6, 3, 3, 3]);
    expect(marksClaimed(card, { r1: 4, r3: 'yes', r4: 'yes', r5: 'yes' })).toBe(13);
    expect(marksClaimed(card, { r1: 7 })).toBe(0);
  });

  it('keeps the two wave definitions and the single reversed-explanations allowance', () => {
    const card = find('phys-2018-ol-q8-i');
    expect(card.rows.map(r => r.contextNote)).toEqual([
      'partial answer e.g. light spreads out, bending (3)',
      'partial answer (3)\nreversed explanations (6)',
    ]);
    expect(marksClaimed(card, { r1: 3, r2: 3 })).toBe(6);
  });
});
