import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { marksClaimed, partClaimId } from '../components/MarkBank/SessionScreen';
import { CARDS as higher } from '../components/MarkBank/cards/home-economics/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/home-economics/ordinary';
import { isPointCard, type CardSourceMaterial } from '../types/markBank';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import evidence from '../scripts/markbank/audit-20261130/home-economics-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: { p: number; r?: number[] }[] }) =>
  <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(() => { cleanup(); vi.mocked(vaultPdf).mockClear(); });
const card = (id: string) => {
  const found = [...higher, ...ordinary].find(c => c.id === id);
  if (!found || !isPointCard(found)) throw new Error(`Missing point card ${id}`);
  return found;
};
const show = (c: ReturnType<typeof card>) => render(<SessionScreen cards={[c]} subjectLabel="Home Economics" onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);
const reveal = () => fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
const sourceCases = evidence.cards.filter(c => c.crops.length);

describe('Home Economics original answer tables', () => {
  it.each(sourceCases)('$cardId shows the complete, scoped original once and only after reveal', async item => {
    const c = card(item.cardId);
    const source = c.additionalSourceMaterials![0];
    show(c);
    expect(screen.queryByRole('region', { name: `${source.title} — original print` })).not.toBeInTheDocument();
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('/scheme/'))).toBe(false);
    reveal();
    const area = screen.getByRole('region', { name: `${source.title} — original print` });
    const regions = await within(area).findAllByTestId('original-region');
    expect(regions.map(el => JSON.parse(el.textContent!))).toEqual(item.crops.map(crop => [{ p: crop.pdfPage, r: crop.region }]));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`papers/lc/home-economics-s-and-s/${c.year}/scheme/${source.sourceFileid}.pdf`))).toBe(true);
    expect(screen.getAllByRole('region', { name: `${source.title} — original print` })).toHaveLength(1);
    expect(c.rows.every(r => !/Complete (?:printed table|original paired)|no .*invented|no separate name tariff/i.test(r.contextNote ?? ''))).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Enlarge printed pages' }));
    const dialog = screen.getByRole('dialog');
    fireEvent.click(within(dialog).getByRole('button', { name: 'Zoom in' }));
    expect(within(dialog).getByRole('button', { name: 'Zoom in' })).toBeEnabled();
    expect(within(dialog).getByRole('link', { name: 'Open the original marking scheme' }).getAttribute('href')).toContain('%2Fscheme%2F');
  });

  it('retains the complete original model pools within the verified source regions', () => {
    const text = (id: string) => evidence.cards.find(c => c.cardId === id)!.crops.map(c => c.sourceText).join(' ').replace(/\s+/g, ' ');
    for (const word of ['wholemeal', 'wheat meal', 'gluten', 'free flour', 'high ratio flour', 'corn flour', 'coeliac products']) expect(text('he-2010-ol-sa-q7')).toContain(word);
    for (const word of ['Ceramic tiles', 'Flagstone', 'Slate', 'Marble/travertine', 'Stone carpeting', 'Mosaics', 'Wood:', 'Block Parquet', 'Vinyl:', 'Carpet:', 'Tufted', 'carpet tiles', 'cork; linoleum; concrete']) expect(text('he-2018-hl-sc-q1bii')).toContain(word);
    for (const word of ['Architect:', 'Surveyor:', 'Engineer:', 'Solicitor:', 'Builder:', 'Electrician; Plummer; Plasterer; Interior Designer']) expect(text('he-2020-ol-sc-q1aiii')).toContain(word);
  });

  it.each(evidence.cards)('$cardId preserves every existing saved marking key and allocation', item => {
    const c = card(item.cardId);
    expect(c.totalMarks).toBe(item.before.totalMarks);
    expect(c.tariffModel).toEqual(item.before.tariffModel);
    expect(c.rows.map(r => r.id)).toEqual(item.before.rows.map(r => r.id));
    item.before.rows.forEach((row, i) => {
      const { contextNote: _note, ...marking } = row;
      expect(c.rows[i]).toMatchObject(marking);
    });
    expect(c.taskGroups).toEqual('taskGroups' in item.before ? item.before.taskGroups : undefined);
  });

  it('preserves the paired flour, flooring and service marks, including only the printed partial choices', () => {
    const flour = card('he-2010-ol-sa-q7');
    expect(marksClaimed(flour, Object.fromEntries(flour.rows.map(r => [r.id, 1])))).toBe(6);
    const floor = card('he-2018-hl-sc-q1bii');
    expect(marksClaimed(floor, { 'description-1': 4, [partClaimId('properties-1', 'point-1')]: 1 })).toBe(5);
    expect(marksClaimed(floor, Object.fromEntries(floor.rows.flatMap(r => r.parts ? r.parts.map(p => [partClaimId(r.id!, p.id), p.marks]) : [[r.id, r.marks!]])))).toBe(18);
    const service = card('he-2020-ol-sc-q1aiii');
    expect(marksClaimed(service, { 'name-1': 3, 'details-1': 1 })).toBe(4);
    expect(marksClaimed(service, { 'name-1': 3, 'details-1': 2, 'name-2': 3, 'details-2': 2 })).toBe(10);
    expect(service.rows.map(r => r.permittedMarks)).toEqual([[0, 3], [0, 1, 2], [0, 3], [0, 1, 2]]);
  });

  it('opens the 2018 question from the working archive alias before revealing any answers', async () => {
    show(card('he-2018-hl-sc-q1bii'));
    fireEvent.click(screen.getByRole('button', { name: /Read OFFICIAL QUESTION/i }));
    expect(await screen.findByTestId('original-region')).toHaveTextContent('[{"p":9}]');
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('papers/lc/home-economics-s-and-s/2018/paper/LC098ALP000EV.pdf'))).toBe(true);
  });

  it('enlarges the original flour question table with no flattened duplicate prompt', () => {
    const c = card('he-2010-ol-sa-q7');
    if (c.kind !== 'question' || !c.questionFigure) throw new Error('Missing question figure');
    show(c);
    expect(screen.queryByTestId('mark-bank-question-text')).not.toBeInTheDocument();
    const table = screen.getByAltText(c.questionFigure.alt).closest('figure')!;
    fireEvent.click(within(table).getByRole('button', { name: 'Enlarge: Printed question' }));
    expect(screen.getByRole('dialog', { name: 'Printed question, enlarged' })).toBeInTheDocument();
  });

  it('keeps vitamins as one six-mark assessment with plain student instructions', () => {
    const c = card('he-2014-ol-sa-q2');
    expect(c.tariffModel.kind).toBe('questionTotal');
    expect(c.rows.every(r => r.marks === null && !r.permittedMarks && !r.parts)).toBe(true);
    expect(c.rows[0].contextNote).toBe('6 marks for the complete question. Give both classes and one example of each.');
    show(c); reveal();
    expect(screen.getByText(c.rows[0].contextNote!)).toBeInTheDocument();
    expect(screen.queryByText(/no per-answer allocation/i)).not.toBeInTheDocument();
    expect(marksClaimed(c, { 'class-1': 'yes', 'class-2': 'yes' })).toBe(0);
  });

  it.each([
    { kind: 'marking-scheme' },
    { kind: 'source-scheme' },
    { kind: 'source-question', documentKind: 'scheme' },
  ] as const)('also guards primary $kind sources against an early answer reveal', async tags => {
    const c = card('he-2018-hl-sc-q1bii');
    const source: CardSourceMaterial = { ...c.additionalSourceMaterials![0], documentKind: undefined, ...tags };
    show({ ...c, sourceMaterial: source, additionalSourceMaterials: [] });
    expect(screen.queryByRole('region', { name: `${source.title} — original print` })).not.toBeInTheDocument();
    expect(vi.mocked(vaultPdf)).not.toHaveBeenCalled();
    reveal();
    expect(await within(screen.getByRole('region', { name: `${source.title} — original print` })).findAllByTestId('original-region')).toHaveLength(2);
  });
});
