import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import SessionScreen, { marksClaimed, suggestGrade } from '../components/MarkBank/SessionScreen';
import { CARDS as higher } from '../components/MarkBank/cards/history/higher';
import { CARDS as ordinary } from '../components/MarkBank/cards/history/ordinary';
import { isPointCard } from '../types/markBank';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import evidence from '../scripts/markbank/audit-20261130/history-original-issues.json';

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
const show = (id: string, onGrade = vi.fn()) => render(<SessionScreen cards={[card(id)]} subjectLabel="History" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
const reveal = () => fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
const references = evidence.cards.filter(c => 'answerPresentation' in c.after);

describe('History original-source audit', () => {
  it.each(evidence.cards)('$cardId preserves its identity, question, complete stem and whole-task marks', item => {
    const c = card(item.cardId);
    expect(c.questionRef).toBe(item.before.questionRef);
    expect(c.questionText).toBe(item.before.questionText);
    expect(c.stem).toBe(item.before.stem);
    expect(c.totalMarks).toBe(item.before.totalMarks);
    expect(c.tariffModel).toEqual(item.before.tariffModel);
  });

  it('opens both complete Calvin documents from the Early Modern archive', async () => {
    show('hist-2016-hl-em-s1-q3a');
    fireEvent.click(screen.getByRole('button', { name: /Read OFFICIAL DOCUMENTS/i }));
    expect(await screen.findByTestId('original-region')).toHaveTextContent('[{"p":3}]');
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('papers/lc/history-early-modern/2016/paper/LC096ALP000EV.pdf'))).toBe(true);
    expect(vi.mocked(vaultPdf).mock.calls.every(([url]) => !decodeURIComponent(String(url)).includes('/scheme/'))).toBe(true);
  });

  it('shows and enlarges Picture Y alone, with the question still visible', async () => {
    const c = card('hist-2013-ol-lm-s3t6a-q4');
    const crop = evidence.cards.find(x => x.cardId === c.id)!.crops[0];
    show(c.id);
    expect(screen.getByTestId('mark-bank-question-text')).toHaveTextContent(c.questionText);
    const area = screen.getByRole('region', { name: 'Picture Y · Life magazine — original print' });
    expect(await within(area).findByTestId('original-region')).toHaveTextContent(JSON.stringify([{ p: 15, r: crop.region }]));
    fireEvent.click(screen.getByRole('button', { name: 'Enlarge printed pages' }));
    const dialog = screen.getByRole('dialog');
    expect(within(dialog).getByTestId('original-region')).toHaveTextContent('"p":15');
    expect(within(dialog).queryByRole('button', { name: 'Next page' })).not.toBeInTheDocument();
    expect(c.rows[0].verbatim).toContain('\n\nNegative:');
  });

  it.each([[], [0], [0, 3], [0, 3, 5]].map(picks => ({ picks })))('awards two marks per distinct novelty for $picks', ({ picks }) => {
    const c = card('hist-2010-ol-em-s3t2a-q2');
    expect(marksClaimed(c, {}, { novelties: picks })).toBe(picks.length * 2);
  });

  it('keeps paintings and engravings together, caps three choices and ignores the retired whole-answer claim', () => {
    const c = card('hist-2010-ol-em-s3t2a-q2');
    expect(c.rows[0].group?.options).toEqual(['Venetian prisms', 'European books', 'Paintings and engravings', 'Sundials', 'Clocks', 'Maps']);
    expect(marksClaimed(c, {}, { novelties: [0, 0, 2, 4, 5, 999, -1] })).toBe(6);
    expect(marksClaimed(c, { 'r-1': 'yes' })).toBe(0);
    show(c.id); reveal();
    for (const name of ['Venetian prisms', 'Paintings and engravings', 'Maps']) fireEvent.click(screen.getByRole('button', { name }));
    expect(screen.getByRole('button', { name: 'Clocks' })).toBeDisabled();
  });

  it.each(references)('$cardId keeps all model paragraphs as reading material, with no answer checkboxes', item => {
    const c = card(item.cardId);
    const grade = vi.fn();
    show(c.id, grade);
    expect(screen.queryByLabelText('Published answer guidance')).not.toBeInTheDocument();
    reveal();
    const guidance = screen.getByLabelText('Published answer guidance');
    expect(within(guidance).queryAllByRole('button')).toHaveLength(0);
    expect(within(guidance).queryAllByRole('checkbox')).toHaveLength(0);
    for (const row of item.before.rows) expect(within(guidance).getByText(row.verbatim)).toBeInTheDocument();
    expect(screen.queryByText(/Tick each part you completed/)).not.toBeInTheDocument();
    expect(screen.queryByText(/No points selected yet/)).not.toBeInTheDocument();
    expect(marksClaimed(c, Object.fromEntries(c.rows.map(r => [r.id, 'yes'])))).toBe(0);
    expect(suggestGrade(c, Object.fromEntries(c.rows.map(r => [r.id, 'yes'])))).toBe('shaky');
    expect(c.rows.map(r => [r.id, r.verbatim, r.marks])).toEqual(item.before.rows.map(r => [r.id, r.verbatim, r.marks]));
    expect(screen.getByRole('button', { name: 'Got it' })).not.toHaveAttribute('data-suggested');
    fireEvent.click(screen.getByRole('button', { name: 'Got it' }));
    expect(grade).toHaveBeenCalledWith(expect.objectContaining({ cardId: c.id, grade: 'got', marksClaimed: 0, marksAvailable: 0 }));
  });

  it.each(references)('$cardId reveals only its exact published scale and uses the scheme archive', async item => {
    const c = card(item.cardId), source = c.additionalSourceMaterials![0], crop = item.crops[0];
    show(c.id);
    expect(screen.queryByRole('region', { name: `${source.title} — original print` })).not.toBeInTheDocument();
    reveal();
    const area = screen.getByRole('region', { name: `${source.title} — original print` });
    expect(await within(area).findByTestId('original-region')).toHaveTextContent(JSON.stringify([{ p: crop.pdfPage, r: crop.region }]));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`papers/lc/history/${c.year}/scheme/${source.sourceFileid}.pdf`))).toBe(true);
    const printed = crop.sourceText.replace(/\s+/g, ' ');
    for (const label of ['Excellent', 'Very good', 'Good', 'Fair', 'Weak']) expect(printed).toContain(label);
    if (c.year === 2016) expect(printed).toContain('Answer referring to one document only = 5M max');
  });
});
