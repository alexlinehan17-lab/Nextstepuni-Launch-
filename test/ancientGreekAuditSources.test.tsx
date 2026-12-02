import React from 'react';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import SessionScreen, { marksClaimed, reportableTotal } from '../components/MarkBank/SessionScreen';
import { CARDS as HIGHER } from '../components/MarkBank/cards/ancient-greek/higher';
import { CARDS as ORDINARY } from '../components/MarkBank/cards/ancient-greek/ordinary';
import { tariffReconciles, type SecQuestionCard, type SecRubricCard, type LanguagePointsRubric } from '../types/markBank';
import { languageMarks, type LanguageScores } from '../components/MarkBank/languageScoring';
import { ancientGreekPhotoChoiceFault } from '../scripts/markbank/ancientGreekPhotoChoice.mjs';
import { comparableScheme } from '../scripts/markbank/schemeText.mjs';
import evidence from '../scripts/markbank/audit-20261130/ancient-greek-original-issues.json';

vi.mock('../components/PaperTrail/vaultDocs', () => ({ vaultPdf: vi.fn().mockResolvedValue({ getPage: async () => ({ getTextContent: async () => ({ items: [] }) }) }) }));
vi.mock('../components/PaperTrail/CropView', () => ({ default: ({ region }: { region: unknown }) => <div data-testid="original-region">{JSON.stringify(region)}</div> }));
afterEach(cleanup);
const find = (id: string) => HIGHER.find(card => card.id === id) as SecQuestionCard;

describe('Ancient Greek own questions and separately priced answers', () => {
  it('retains the old scansion identity and all original deck identities while adding only the separately priced metre task', () => {
    expect(HIGHER).toHaveLength(370);
    expect(ORDINARY).toHaveLength(35);
    const scan = find(evidence.split.originalId);
    const metre = find(evidence.split.addedId);
    expect(scan.questionText).toBe('Scan the first line in the passage above. Mark the quantities');
    expect(metre.questionText).toBe('and name the metre.');
    expect(scan.questionText + ' ' + metre.questionText).toBe(evidence.cards[0].authoredBefore!.questionText);
    expect([scan.totalMarks, metre.totalMarks]).toEqual([6, 4]);
    expect(scan.rows.map(row => [row.id, row.verbatim, row.marks])).toEqual([['scansion', '– – u – | u – u – | – – u –', 6]]);
    expect(metre.rows.map(row => [row.id, row.verbatim, row.marks])).toEqual([['metre', 'Iambic Trimeter', 4]]);
    expect(scan.questionFigure).toEqual(metre.questionFigure);
    expect(scan.questionFigure?.includesPrompt).toBe(false);
    expect(scan.questionFigure?.src).toBe(evidence.figure.record.src);
    expect(marksClaimed(scan, { 'r-1': 'yes' })).toBe(0);
    expect(marksClaimed(scan, { scansion: 'yes' })).toBe(6);
    expect(marksClaimed(metre, { metre: 'yes' })).toBe(4);
    expect(reportableTotal(scan) + reportableTotal(metre)).toBe(10);
  });

  it.each(evidence.cards)('$cardId opens only its original regions and keeps its answer reader behind reveal', async item => {
    const card = find(item.cardId);
    expect(card.sourceMaterial?.regions).toEqual(item.binding.regions);
    expect(card.sourceMaterial?.sourceFileid).toBe('LC007ALP000EV');
    expect(card.additionalSourceMaterials?.[0].regions).toEqual(item.correction.set.additionalSourceMaterials[0].regions);
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Ancient Greek" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: /Open ORIGINAL MARKING GUIDANCE/ }));
    await waitFor(() => {
      const shown = screen.getAllByTestId('original-region').flatMap(node => JSON.parse(node.textContent!));
      for (const region of card.additionalSourceMaterials![0].regions!) expect(shown).toContainEqual(region);
    });
    expect(onGrade).not.toHaveBeenCalled();
  });

  it('keeps the complete any-two task and all three photographs with the printed 5+(5+5) allocations', () => {
    const card = HIGHER.find(card => card.id === 'agr-2023-hl-q4-viii') as SecRubricCard & { rubric: LanguagePointsRubric };
    const before = evidence.cards.find(item => item.cardId === card.id)!.authoredBefore!;
    expect(card.stem).toBe(before.stem);
    expect(card.questionText).toBe(before.questionText);
    const regions = card.sourceMaterial!.regions!;
    expect(regions.map(region => !Array.isArray(region) && region.p)).toEqual([9, 10, 11]);
    const first = regions[0];
    if (Array.isArray(first)) throw new Error('The task must use an explicit PDF-page region');
    expect(first.r[1]).toBeGreaterThan(0.44);
    expect(card.sourceMaterial?.transcripts?.[9]).not.toMatch(/\(vii\)/);
    expect(card.sourceMaterial?.transcripts?.[9]).not.toMatch(/\bA\s+A$/);
    const allocation = evidence.cards.find(item => item.cardId === card.id)!.regions.find(region => region.page === 5)!;
    expect(allocation.text.trimStart()).toMatch(/^\(viii\)/);
    expect(allocation.rect[1]).toBeGreaterThan(493.38); // Bottom edge of the preceding (vii) glyphs.
    expect('rows' in card).toBe(false);
    expect(card.totalMarks).toBe(30);
    expect(card.rubric.count).toBe(2);
    expect(tariffReconciles(card)).toBe(true);
    expect(languageMarks(card, {})).toBe(0);
    const scores: LanguageScores = {};
    for (const group of card.rubric.groups) {
      expect(group.rows).toEqual([]);
      expect(group.criteria!.map(c => [c.maxMarks, c.permittedMarks])).toEqual([[5, [0, 5]], [10, [0, 5, 10]]]);
      scores[`language:group:${group.id}`] = 1;
      scores[`language:${group.id}-identification`] = 5;
      scores[`language:${group.id}-response`] = 10;
    }
    // A forged third selection still cannot award 45 marks.
    expect(languageMarks(card, scores)).toBe(30);
    for (const pair of [['a', 'b'], ['a', 'c'], ['b', 'c']]) {
      const selected = { ...scores };
      for (const id of ['a', 'b', 'c']) selected[`language:group:${id}`] = Number(pair.includes(id));
      expect(languageMarks(card, selected)).toBe(30);
      selected[`language:${pair[0]}-response`] = 5;
      expect(languageMarks(card, selected)).toBe(25);
      selected[`language:${pair[0]}-response`] = 0;
      expect(languageMarks(card, selected)).toBe(20);
    }
  });

  it('allows two selected photographs and holds all marking controls and guidance until reveal', () => {
    const card = HIGHER.find(card => card.id === 'agr-2023-hl-q4-viii')!;
    const onGrade = vi.fn();
    render(<SessionScreen cards={[card]} subjectLabel="Ancient Greek" onGrade={onGrade} onFinish={vi.fn()} onExit={vi.fn()} />);
    expect(screen.queryByRole('button', { name: 'Photograph A' })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Reveal the marking scheme' }));
    fireEvent.click(screen.getByRole('button', { name: 'Photograph A' }));
    fireEvent.click(screen.getByRole('button', { name: 'Photograph C' }));
    expect(screen.getByRole('button', { name: 'Photograph B' })).toBeDisabled();
    fireEvent.click(screen.getByRole('button', { name: 'Set Type of building to 5 marks' }));
    fireEvent.click(screen.getByRole('button', { name: 'Set Features and their functions to 5 marks' }));
    expect(screen.getByText('10 / 30')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Photograph A' }));
    expect(screen.getByRole('button', { name: 'Photograph B' })).toBeEnabled();
    expect(screen.getByText('0 / 30')).toBeInTheDocument();
    expect(onGrade).not.toHaveBeenCalled();
  });

  it('refuses unreviewed choice counts, example prices, component ladders and missing source allocation', () => {
    const item = evidence.cards.find(item => item.cardId === 'agr-2023-hl-q4-viii')!;
    const card = { ...item.authoredBefore, ...item.correction.set } as Record<string, unknown>;
    delete card.rows; delete card.tariffModel;
    const scheme = comparableScheme(item.regions.filter(r => r.source.includes('markingschemes')).map(r => r.text).join('\n'));
    expect(ancientGreekPhotoChoiceFault(card, scheme)).toBeNull();
    expect(ancientGreekPhotoChoiceFault(card, comparableScheme('Photo A Theatre'))).toMatch(/allocation/);
    for (const mutate of [
      (c: typeof card) => { (c.rubric as LanguagePointsRubric).count = 3; },
      (c: typeof card) => { (c.rubric as LanguagePointsRubric).groups[0].rows.push({ id: 'example', text: 'Skene', marks: 5 }); },
      (c: typeof card) => { (c.rubric as LanguagePointsRubric).groups[0].criteria![1].permittedMarks = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]; },
      (c: typeof card) => { (c.rubric as LanguagePointsRubric).groups[0].criteria![1].guidance = ['Invented answer']; },
    ]) {
      const changed = structuredClone(card); mutate(changed);
      expect(ancientGreekPhotoChoiceFault(changed, scheme)).not.toBeNull();
    }
  });
});
