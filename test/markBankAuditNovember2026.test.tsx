import React, { useState } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import LanguageRubricPanel from '../components/MarkBank/LanguageRubricPanel';
import { languageGroupId, languageRowId, type LanguageScores } from '../components/MarkBank/languageScoring';
import { REVIEWED_CARDS as japanese } from '../components/MarkBank/cards/japanese/reviewed';
import SessionScreen, { marksClaimed } from '../components/MarkBank/SessionScreen';
import { CARDS as maths } from '../components/MarkBank/cards/maths/higher';
import { CARDS as mathsOL } from '../components/MarkBank/cards/maths/ordinary';
import { CARDS as agriculture } from '../components/MarkBank/cards/agricultural-science/higher';
import { CARDS as chemistry } from '../components/MarkBank/cards/chemistry/higher';
import { CARDS as biology } from '../components/MarkBank/cards/biology/higher';
import { CARDS as biologyOL } from '../components/MarkBank/cards/biology/ordinary';
import { CARDS as dcg } from '../components/MarkBank/cards/dcg/ordinary';
import { CARDS as lithuanian } from '../components/MarkBank/cards/lithuanian/higher';
import { CARDS as physicsOL } from '../components/MarkBank/cards/physics/ordinary';
import accounting from '../components/MarkBank/cards/accounting/rows.json';
import { accountingCardsForLevel } from '../components/MarkBank/cards/accounting/factory';
import { vaultPdf } from '../components/PaperTrail/vaultDocs';
import { isPointCard, tariffReconciles, unpricedSectionLine, type SecCard } from '../types/markBank';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({
  getPage: async () => ({ getTextContent: async () => ({ items: [{ str: 'Exact PDF text', hasEOL: true }] }) }),
}) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: { p: number }[] }) =>
  <div data-testid="official-pdf">{region.map(r => r.p).join(',')}</div> }));
afterEach(cleanup);

const find = (deck: SecCard[], id: string) => {
  const card = deck.find(card => card.id === id);
  if (!card || !isPointCard(card)) throw new Error(`Missing ${id}`);
  return card;
};
const show = (card: SecCard) => render(<SessionScreen cards={[card]} subjectLabel="Mark Bank"
  onGrade={vi.fn()} onFinish={vi.fn()} onExit={vi.fn()} />);

describe('source-confirmed audit repairs', () => {
  it('keeps the original Accounting example answerable and prints a real apostrophe in scheme copy', async () => {
    vi.mocked(vaultPdf).mockClear();
    const card = accountingCardsForLevel('ordinary').find(card => card.id === 'acc-2015-ol-q6(a)')!;
    expect(card.sourceMaterial?.pages).toEqual([7]);
    show(card);
    fireEvent.click(screen.getByRole('button', { name: /Open accounting data/i }));
    expect(await screen.findByTestId('official-pdf')).toHaveTextContent(/^7$/);
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('papers/lc/accounting/2015/paper/LC032GLP000EV.pdf'))).toBe(true);
    fireEvent.click(screen.getByRole('button', { name: 'Close accounting data' }));
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(screen.getByText('The scheme’s own lines with their marks, as printed; 0 of 30 marks claimed.')).toBeInTheDocument();
    expect(document.body.textContent).not.toContain('\\u2019');
    for (const text of ['Operating Profit 83,000', 'Add Depreciation 7,000', 'Increase in Stock (5,000)',
      'Increase in Debtors (4,000)', 'Decrease in Creditors (1,000)', 'Net Cash inflow from Operating Activities 80,000']) {
      expect(screen.getByRole('button', { name: new RegExp(text.replace(/[()]/g, '\\$&')) })).toBeInTheDocument();
    }
  });

  it('shows Maths original print before answering, without a second retold question', async () => {
    const card = find(maths, 'maths-2026-hl-p2-q1-a');
    show(card);
    expect(await screen.findByTestId('official-pdf')).toHaveTextContent('4');
    expect(screen.queryByTestId('mark-bank-question-text')).toBeNull();
    expect(screen.getByRole('button', { name: /Enlarge printed pages/ })).toBeInTheDocument();
    expect(screen.queryByRole('dialog')).toBeNull();
  });

  it('preserves the existing complete C1 crop instead of replacing it with its final sentence', () => {
    const card = find(mathsOL, 'maths-2012-ol-p2-q4-a');
    if (card.kind !== 'question') throw new Error('Expected printed question');
    expect(card.questionFigure).toBeDefined();
    show(card);
    expect(screen.getByAltText(card.questionFigure!.alt)).toBeInTheDocument();
    expect(screen.queryByTestId('mark-bank-question-text')).toBeNull();
  });

  it('lets the original 2017 small-print example open and zoom without changing its printed question', () => {
    const card = find(mathsOL, 'maths-2017-ol-p1-q1-a');
    show(card);
    fireEvent.click(screen.getByRole('button', { name: 'Enlarge: Printed question' }));
    expect(screen.getByRole('dialog', { name: 'Printed question, enlarged' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Zoom in' }));
    expect(screen.getByRole('button', { name: 'Zoomed to 150%. Fit to screen' })).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Close enlarged figure' }));
    expect(screen.queryByRole('dialog')).toBeNull();
  });

  it('reveals the 2019 helicopter solution from its correct marking-scheme file and page', async () => {
    vi.mocked(vaultPdf).mockClear();
    const card = find(maths, 'maths-2019-hl-p2-q9-a');
    show(card);
    expect(screen.queryByRole('region', { name: 'Worked solution and task marking notes — original print' })).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    expect(await screen.findByTestId('official-pdf')).toHaveTextContent(/^47$/);
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes('papers/lc/mathematics/2019/scheme/LC003ALP000EV.pdf'))).toBe(true);
    expect(screen.getByRole('button', { name: /Enlarge printed pages/ })).toBeInTheDocument();
  });

  it.each([
    ['maths-2011-hl-p2-q6-a', maths, 2011, 'LC003ALP200EV.pdf', 4],
    ['maths-2012-ol-p2-q4-a', mathsOL, 2012, 'LC003GLP200EV.pdf', 6],
  ] as const)('opens the original task source for the historical wrong-page example %s', async (id, deck, year, fileid, page) => {
    vi.mocked(vaultPdf).mockClear();
    show(find(deck, id));
    fireEvent.click(screen.getByRole('button', { name: /Open question pages/i }));
    expect(await screen.findByTestId('official-pdf')).toHaveTextContent(new RegExp(`^${page}$`));
    expect(vi.mocked(vaultPdf).mock.calls.some(([url]) => decodeURIComponent(String(url)).includes(`papers/lc/mathematics/${year}/paper/${fileid}`))).toBe(true);
  });

  it('shows the preceding chemical tests while assessing only part (iii) for six marks', async () => {
    const card = find(chemistry, 'chem-2023-hl-q2-b-iii');
    show(card);
    expect(await screen.findByTestId('official-pdf')).toHaveTextContent('3');
    expect(screen.getByText(/Q2\(b\)\(iii\) only — 6 marks/)).toBeInTheDocument();
    expect(card.totalMarks).toBe(6);
  });

  it('uses the printed source’s own file even when no parent paper is bound', async () => {
    const card = find(chemistry, 'chem-2023-hl-q2-b-iii');
    show({ ...card, paperFileid: null });
    expect(await screen.findByTestId('official-pdf')).toHaveTextContent('3');
    expect(screen.queryByTestId('mark-bank-question-text')).toBeNull();
  });

  it('cannot award six marks for two reasons without a position', () => {
    const card = find(agriculture, 'agsci-2026-hl-q16av');
    for (const variant of card.answerVariants!) {
      const active = { ...card, rows: variant.rows };
      expect(tariffReconciles(active)).toBe(true);
      expect(marksClaimed(active, {}, { reason: [0, 1] })).toBe(3);
      expect(marksClaimed(active, { 'r-1': 'yes' }, { reason: [0] })).toBe(6);
      expect(marksClaimed(active, { 'r-1': 'yes' })).toBe(3);
    }
  });

  it('awards the published full four marks for the correct final amount alone', () => {
    const card = find(agriculture, 'agsci-2021-hl-q8b');
    expect(tariffReconciles(card)).toBe(true);
    expect(marksClaimed(card, { 'final-answer': 'yes' })).toBe(4);
    expect(marksClaimed(card, { 'r-1': 'yes' })).toBe(2);
    expect(marksClaimed(card, { 'r-1': 'yes', 'r-2': 'yes', 'final-answer': 'yes' })).toBe(4);
  });

  it('keeps all sixteen pooled Biology parts without inventing fixed standalone marks', () => {
    const cards = [...biology, ...biologyOL].filter(card => /^bio-(?:2017-hl-q12-b-|2020-ol-q5-|2021-hl-q3-)/.test(card.id));
    expect(cards).toHaveLength(16);
    for (const card of cards) {
      if (!isPointCard(card)) throw new Error(card.id);
      expect(tariffReconciles(card), card.id).toBe(true);
      expect(card.totalMarks).toBe(0);
      expect(marksClaimed(card, Object.fromEntries(card.rows.map(row => [row.id, 'yes'])))).toBe(0);
      expect(unpricedSectionLine(card.unpricedSection!)).toContain('The marking scheme allocates');
    }
  });

  it('keeps whole-question presentation outside the fifteen-mark DCG part', () => {
    const card = find(dcg, 'dcg-2018-ol-a4a');
    expect(card.totalMarks).toBe(15);
    expect(card.rows.some(row => row.verbatim === 'Presentation')).toBe(false);
    expect(tariffReconciles(card)).toBe(true);
  });

  it('offers the published Physics partial answer without adding alternative methods', () => {
    // SEC 2013 Ordinary scheme, PDF p6: angles / height (6); a complete
    // angle/depth pair or critical angle (12). The partial was only a note.
    const card = find(physicsOL, 'phys-2013-ol-q3-ii');
    expect(tariffReconciles(card)).toBe(true);
    expect(card.totalMarks).toBe(12);
    expect(card.rows.find(row => row.id === 'r6')).toMatchObject({
      verbatim: 'partial answer e.g. angles / height', marks: 6, route: 'partial', alone: true,
    });
    expect(marksClaimed(card, {})).toBe(0);
    expect(marksClaimed(card, { r6: 'yes' })).toBe(6);
    expect(marksClaimed(card, { r1: 'yes', r2: 'yes' })).toBe(12);
    expect(marksClaimed(card, { r3: 'yes', r4: 'yes' })).toBe(12);
    expect(marksClaimed(card, { r5: 'yes' })).toBe(12);
    expect(marksClaimed(card, { r1: 'yes', r6: 'yes' })).toBe(6);
    expect(marksClaimed(card, Object.fromEntries(card.rows.map(row => [row.id, 'yes'])))).toBe(12);
  });

  it('lets the student select and clear the six-mark Physics partial response', () => {
    show(find(physicsOL, 'phys-2013-ol-q3-ii'));
    fireEvent.click(screen.getByRole('button', { name: /Reveal the marking scheme/i }));
    const partial = screen.getByRole('button', { name: /partial answer e.g. angles \/ height/ });
    fireEvent.click(partial);
    expect(partial).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByText(/You claimed 6 of 12 marks/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /^critical angle / })).toBeDisabled();
    fireEvent.click(partial);
    expect(screen.getByRole('button', { name: /^critical angle / })).toBeEnabled();
    fireEvent.click(screen.getByRole('button', { name: /^critical angle / }));
    expect(screen.getByText(/You claimed 12 of 12 marks/)).toBeInTheDocument();
    expect(partial).toBeDisabled();
  });

  it('does not price each Lithuanian profession at an invented two marks', () => {
    const card = find(lithuanian, 'lt-2024-hl-a-1-c');
    expect(card.totalMarks).toBe(4);
    expect(card.tariffModel.kind).toBe('questionTotal');
    expect(card.rows.every(row => row.marks === null && !row.group)).toBe(true);
    expect(card.rows[0].contextNote).toContain('Excess material -1 mark.');
  });

  it('restores the missing Accounting explanations without changing their whole allocations', () => {
    const rows = accounting.cards;
    expect(rows['acc-2011-hl-q2(c)'].rows[0].text).toContain('simply balancing the control accounts');
    expect(rows['acc-2019-hl-q2(c)'].rows[0].text).toContain('A contra entry can arise');
    expect(rows['acc-2010-hl-q6(e)'].rows[0].text).toContain('competition');
    expect(rows['acc-2010-hl-q6(e)'].rows[0].marks).toBe(6);
  });
});


describe('direct language claims preserve scoring', () => {
  const card = japanese.find(c => c.id === 'ja-2026-hl-lb-1-a')!;
  if (card.kind !== 'rubric' || card.rubric.system !== 'language-points') throw new Error('Expected reviewed language points');
  const reviewed = { ...card, rubric: card.rubric };
  const group = reviewed.rubric.groups[0];
  function Harness({ initial = {} }: { initial?: LanguageScores }) {
    const [scores, setScores] = useState(initial);
    return <LanguageRubricPanel card={reviewed} scores={scores}
      onScore={(id, marks) => setScores(old => ({ ...old, [id]: marks }))} />;
  }
  it('claims the answer directly while retaining the one-answer cap', () => {
    render(<Harness />);
    expect(screen.queryByRole('button', { name: group.label })).toBeNull();
    const full = screen.getByRole('button', { name: `${group.rows[0].text} · 2m` });
    const partial = screen.getByRole('button', { name: `${group.rows[1].text} · 1m` });
    fireEvent.click(full);
    expect(screen.getByText('2 / 2')).toBeInTheDocument();
    expect(partial).toBeDisabled();
    fireEvent.click(full);
    expect(screen.getByText('0 / 2')).toBeInTheDocument();
    fireEvent.click(partial);
    expect(screen.getByText('1 / 2')).toBeInTheDocument();
    expect(full).toBeDisabled();
  });
  it('does not reactivate dormant saved alternatives with a new claim', () => {
    render(<Harness initial={{ [languageGroupId(group.id)]: 0, [languageRowId(group.id, group.rows[0].id)]: 1 }} />);
    expect(screen.getByText('0 / 2')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: `${group.rows[1].text} · 1m` }));
    expect(screen.getByText('1 / 2')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: `${group.rows[0].text} · 2m` })).toHaveAttribute('aria-pressed', 'false');
  });
});
